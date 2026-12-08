from dataclasses import replace
from pathlib import Path

import cv2
import streamlit as st

from core.counting_engine import CountingEngine
from core.video_processor import VideoJob
from utils.validators import validate_rtsp


def coordinates():
    mode = st.selectbox("Vehicle counting", ["Unique tracks", "Counting line", "Zone entry"])
    if mode == "Unique tracks":
        return CountingEngine()
    default = "0.1,0.6; 0.9,0.6" if mode == "Counting line" else "0.2,0.2; 0.8,0.2; 0.8,0.8; 0.2,0.8"
    raw = st.text_input("Normalized x,y points, separated by semicolons", default, key=mode)
    direction = st.selectbox("Line direction", ["both", "positive", "negative"]) if mode == "Counting line" else "both"
    try:
        points = [tuple(map(float, pair.split(","))) for pair in raw.split(";")]
        if any(len(p) != 2 or any(not 0 <= v <= 1 for v in p) for p in points):
            raise ValueError
        if mode == "Counting line" and len(points) == 2 and len(set(points)) == 2:
            return CountingEngine(line=points, direction=direction)
        if mode == "Zone entry" and len(points) >= 3 and len(set(points)) == len(points):
            return CountingEngine(zone=points)
    except ValueError:
        pass
    st.warning("Enter valid, distinct points for the selected counting method.")
    return None


def start(database, settings, factory, source, kind, name, counter, export=False,
          temporary=None, limit=None, frame_interval=None, crop=None,
          vehicle_confidence=None):
    session = None
    try:
        pipeline = factory()
        if vehicle_confidence is not None:
            pipeline.settings = replace(settings, vehicle_confidence=vehicle_confidence)
        session = database.start(kind, name, name if kind != "Video" else None, pipeline.device)
        pipeline.session, pipeline.database, pipeline.counting = session, database, counter
        from models.tracker import Tracker

        pipeline.tracker = Tracker(settings.track_timeout, settings.tracker,
                                   min_confidence=vehicle_confidence)
        job = VideoJob(source, kind, pipeline, limit or settings.image_size,
                       export, temporary, frame_interval, crop)
        job.start()
        st.session_state.job = job
    except Exception:
        if session:
            database.finish(session, "Failed", settings.device)
        if temporary:
            Path(temporary).unlink(missing_ok=True)
        raise


def show_job(job, expected):
    if not job or job.kind not in expected:
        return
    view = job.snapshot()
    st.subheader("Current session")
    st.caption(f"{view['status']} · {job.kind} · Session {job.pipeline.session} · {job.pipeline.device}")
    if view.get("error"):
        st.error(view["error"])
    if view.get("progress") is not None:
        st.progress(view["progress"])
    if result := view.get("result"):
        preview_width = min(640, result.image.shape[1])
        preview_height = round(result.image.shape[0] * preview_width / result.image.shape[1])
        preview = cv2.resize(result.image, (preview_width, preview_height))
        encoded_ok, encoded = cv2.imencode(".jpg", preview,
                                          [cv2.IMWRITE_JPEG_QUALITY, 72])
        if encoded_ok:
            st.image(encoded.tobytes(), width="stretch")
        st.caption(f"Frame {view['frame']} · {view['fps']:.1f} processing FPS")
        counts = st.columns(3)
        counts[0].metric("Vehicles", sum(result.vehicles.values()))
        counts[1].metric("Riders", sum(result.rider_totals.values()))
        counts[2].metric("Potential violations", result.violations)
        helmets = result.rider_totals
        classified = helmets["HELMET"] + helmets["NO_HELMET"]
        compliance = f"{100 * helmets['HELMET'] / classified:.1f}%" if classified else "N/A"
        st.caption(f"{helmets['HELMET']} helmet · {helmets['NO_HELMET']} no helmet · "
                   f"{helmets['UNKNOWN']} unknown · {compliance} compliance · {job.pipeline.device}")
        if result.vehicles:
            st.write(dict(result.vehicles))
        if result.riders:
            st.dataframe(result.riders, hide_index=True)
    if output := view.get("output"):
        st.video(output, format="video/mp4")
        st.download_button("Download annotated video", output.read_bytes, output.name, "video/mp4")
    if view["status"] in {"Completed", "Stopped", "Failed"}:
        from utils.export_utils import export_report

        summaries = [row for row in job.pipeline.database.summaries() if row["id"] == job.pipeline.session]
        st.download_button("Download session report", export_report(summaries, "CSV"),
                           "session.csv", "text/csv")


def render(database, settings, factory, busy):
    st.caption("Choose a local webcam or connect an RTSP source you are authorized to monitor.")
    kind = st.radio("Source", ["Webcam", "RTSP"], horizontal=True)
    if kind == "Webcam":
        source = int(st.number_input("Camera index", min_value=0, value=0, step=1))
        name = f"Webcam {source}"
    else:
        source = st.text_input("RTSP URL", type="password")
        name = st.text_input("Camera label", "IP camera")
    speed = st.selectbox("Live processing", ["Balanced", "Faster", "More detail", "Custom"],
                         help="Faster reduces inference work. Larger frame gaps may miss brief helmet observations.")
    resolution, interval = {"Balanced": (480, 2), "Faster": (320, 3),
                            "More detail": (640, 1), "Custom": (settings.image_size, settings.frame_skip)}[speed]
    if speed == "Custom":
        resolution = st.select_slider("Processing resolution", options=[320, 480, 640, 960],
                                      value=min([320, 480, 640, 960], key=lambda value: abs(value - resolution)))
        interval = st.slider("Analyze every Nth frame", 1, 6, min(interval, 6))
    st.caption(f"Analyze every {interval} frame{'s' if interval != 1 else ''} at {resolution}px maximum dimension. "
               "Live processing FPS is shown during the session.")
    counter = coordinates()
    if st.button("Start surveillance", type="primary", disabled=busy or counter is None):
        if kind == "RTSP":
            source = validate_rtsp(source)
        start(database, settings, factory, source, kind, name, counter,
              limit=resolution, frame_interval=interval)
