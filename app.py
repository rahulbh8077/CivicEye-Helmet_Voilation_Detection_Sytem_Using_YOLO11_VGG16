from hmac import compare_digest
import os

# Native FFmpeg diagnostics can include credential-bearing RTSP URLs.
os.environ["OPENCV_FFMPEG_LOGLEVEL"] = "-8"
os.environ["OPENCV_LOG_LEVEL"] = "SILENT"

import streamlit as st
from dotenv import load_dotenv

from config.settings import ROOT, Settings
from core.detection_pipeline import Pipeline
from core.device_manager import select_device
from core.event_manager import prune_evidence
from dashboard import analytics, live_monitor, overview, reports, settings_page, theme, video_analysis, violation_records
from database.db_manager import Database
from models.vehicle_detector import Detector
from utils.logger import log_failure

PAGES = ("Dashboard Overview", "Live Surveillance", "Video Analysis", "Image Analysis",
         "Vehicle Analytics", "Helmet Violations", "Evidence Records", "Reports & Exports",
         "Model Configuration", "System Settings")

DESCRIPTIONS = {
    PAGES[0]: "A live view of recorded traffic activity and rider safety.",
    PAGES[1]: "Connect a camera and follow detections as they happen.",
    PAGES[2]: "Analyze footage and review annotated results.",
    PAGES[3]: "Inspect a single traffic image with the active models.",
    PAGES[4]: "Explore vehicle counts and traffic patterns from recorded sessions.",
    PAGES[5]: "Review potential helmet violations before taking action.",
    PAGES[6]: "Inspect and download captured evidence.",
    PAGES[7]: "Preview and export reports from actual sessions.",
    PAGES[8]: "Inspect model files and tune detection thresholds.",
    PAGES[9]: "Configure processing, device selection, and evidence retention.",
}


@st.cache_resource
def model(path, purpose, revision):
    classes = {"helmet": {"helmet", "no_helmet"}, "head": {"head"}, "vehicle": {"person"}}
    return Detector(path, classes.get(purpose))


def configured_model(path, purpose):
    local_path = ROOT / path
    if not local_path.is_file() and (ROOT / "weights" / path).is_file():
        path = str(ROOT / "weights" / path)
        local_path = ROOT / path
    revision = local_path.stat().st_mtime_ns if local_path.is_file() else None
    return model(path, purpose, revision)


@st.cache_resource
def database_resource(path):
    return Database(ROOT / path)


def show_job(job):
    live_monitor.show_job(job, {"Video", "Webcam", "RTSP"})


@st.fragment(run_every=1)
def monitor_job():
    job = st.session_state.get("job")
    if not job:
        return
    if job.thread.is_alive() and st.button("Stop processing"):
        job.stop.set()
    if not job.thread.is_alive():
        st.rerun()
    show_job(job)


def evidence_allowed():
    secret = os.getenv("TRAFFIC_EVIDENCE_PASSWORD", "")
    if not secret:
        st.info("Set TRAFFIC_EVIDENCE_PASSWORD in .env to enable evidence review.")
        return False
    password = st.text_input("Evidence access password", type="password")
    return bool(password and compare_digest(password.encode(), secret.encode()))


def main():
    st.set_page_config(
        page_title="CIVIC EYE | Helmet Violation Detection System",
        page_icon="🛡️",
        layout="wide",
        initial_sidebar_state="expanded",
        menu_items={
            "About": (
                "CIVIC EYE — Real-time Helmet Violation Detection & Traffic Flow Analytics "
                "powered by YOLO11, ByteTrack, PyTorch, OpenCV, and Streamlit."
            )
        },
    )
    load_dotenv(ROOT / ".env")
    theme.apply()
    theme.intro()
    theme.brand()
    page = st.sidebar.radio("Navigation", PAGES, key="nav_page", label_visibility="collapsed")
    theme.sidebar_footer()
    theme.page_header(page, DESCRIPTIONS[page])
    try:
        if "settings" not in st.session_state:
            st.session_state.settings = Settings.load()
        settings = st.session_state.settings
        device = select_device(settings.device)
        database = database_resource(settings.database_path)
        job = st.session_state.get("job")
        busy = bool(job and job.thread.is_alive())
        if not (ROOT / settings.helmet_model).is_file():
            st.warning("Helmet detection model not configured. Please provide trained helmet model weights.")
        if settings.device == "cuda" and not device.cuda_available:
            st.warning("CUDA is unavailable. Inference will use CPU.")

        def factory():
            helmet = configured_model(settings.helmet_model, "helmet") if (ROOT / settings.helmet_model).is_file() else None
            head = configured_model(settings.head_model, "head") if helmet and (ROOT / settings.head_model).is_file() else None
            return Pipeline(settings, device.selected, configured_model(settings.vehicle_model, "vehicle"), helmet, head)

        if page == PAGES[0]:
            overview.render(database, device, job)
        elif page in PAGES[1:3]:
            if not busy:
                prune_evidence(database, settings.evidence_retention_days)
            renderer = live_monitor.render if page == PAGES[1] else video_analysis.render
            renderer(database, settings, factory, busy)
        elif page == PAGES[3]:
            video_analysis.image_analysis(factory)
        elif page == PAGES[4]:
            analytics.render(database)
        elif page == PAGES[5]:
            violation_records.render(database)
        elif page == PAGES[6] and evidence_allowed():
            prune_evidence(database, settings.evidence_retention_days)
            violation_records.render(database, evidence=True)
        elif page == PAGES[7]:
            reports.render(database)
        elif page in PAGES[8:]:
            settings_page.render(settings, device, page == PAGES[8], busy)
    except (ValueError, FileNotFoundError) as error:
        st.error(str(error))
    except Exception as error:
        log_failure("Dashboard", error)
        st.error(f"The operation failed ({type(error).__name__}). Check the model, input and database configuration.")
    job = st.session_state.get("job")
    if job:
        if job.thread.is_alive():
            monitor_job()
        else:
            show_job(job)
    theme.ready()


if __name__ == "__main__":
    main()
