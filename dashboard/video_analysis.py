import cv2
import numpy as np
import pandas as pd
import streamlit as st

from dashboard.live_monitor import coordinates, start
from utils.image_utils import decode
from utils.video_utils import stage


def render(database, settings, factory, busy):
    st.caption("Upload traffic footage, choose a processing speed, and review the annotated result below.")
    preview, setup = st.columns([3, 2], gap="large")
    with preview:
        upload = st.file_uploader("Traffic video", type=["mp4", "avi", "mov", "mkv"])
        if upload:
            st.video(upload, format=f"video/{upload.name.rsplit('.', 1)[-1].lower()}")
            st.caption(f"Selected: {upload.name} · {upload.size / (1024 * 1024):.1f} MB")
        else:
            st.info("Choose an MP4, AVI, MOV, or MKV file to preview it here.")
    with setup:
        st.subheader("Analysis setup")
        preset = st.selectbox("Video analysis mode", ["Accurate (small riders)", "Balanced", "Faster", "Custom"],
                              help="Small motorcycles and helmets need more pixels. Faster modes may miss them.")
        limit, interval, confidence = {"Accurate (small riders)": (1280, 1, .20),
                                       "Balanced": (960, 1, .20),
                                       "Faster": (640, 2, .25),
                                       "Custom": (960, 1, .20)}[preset]
        if preset == "Custom":
            limit = st.select_slider("Processing resolution", options=[320, 480, 640, 960, 1280, 1600, 1920], value=960)
            interval = st.select_slider("Process every Nth frame", options=[1, 2, 3], value=1)
            confidence = st.slider("Vehicle confidence", .10, .50, .20, .01)
        cadence = "every frame" if interval == 1 else f"every {interval} frames"
        st.caption(f"{limit}px maximum dimension · analyze {cadence} · vehicle confidence {confidence:.2f}")
        export = st.checkbox("Save annotated video", value=True)
        with st.expander("Counting and road crop"):
            counter = coordinates()
            crop = None
            if st.checkbox("Crop to road area (for screen recordings)"):
                left = st.slider("Road left", 0.0, 0.9, 0.0, 0.01)
                top = st.slider("Road top", 0.0, 0.9, 0.0, 0.01)
                right = st.slider("Road right", left + 0.05, 1.0, max(0.53, left + 0.05), 0.01)
                bottom = st.slider("Road bottom", top + 0.05, 1.0, max(0.61, top + 0.05), 0.01)
                crop = (left, top, right, bottom)
        st.caption("Accurate mode keeps small riders visible but takes longer on CPU. Helmet results still need human review.")
        process = st.button("Process video", type="primary", use_container_width=True,
                            disabled=busy or upload is None or counter is None)
        if busy:
            st.info("A session is already processing. Its progress appears below.")
    if process:
        path = stage(upload)
        start(database, settings, factory, str(path), "Video", upload.name, counter,
              export, path, limit, interval, crop, confidence)


def comparison_preview(image, width=640, height=360):
    """Fit either image into the same dark canvas for a fair comparison."""
    source_height, source_width = image.shape[:2]
    scale = min(width / source_width, height / source_height)
    size = (max(1, round(source_width * scale)), max(1, round(source_height * scale)))
    resized = cv2.resize(image, size, interpolation=cv2.INTER_AREA)
    canvas = np.full((height, width, 3), (22, 14, 30), dtype=np.uint8)
    x, y = (width - size[0]) // 2, (height - size[1]) // 2
    canvas[y:y + size[1], x:x + size[0]] = resized
    return canvas


def prediction_rows(name, result):
    rows = [{"Image": name, "Record": "Vehicle", "Prediction": category,
             "Count": count, "Rider ID": None, "Motorcycle ID": None,
             "Association confidence": None, "Helmet confidence": None,
             "Review": "Detected category"}
            for category, count in sorted(result.vehicles.items())]
    for rider in result.riders:
        status = rider["helmet"]
        rows.append({"Image": name, "Record": "Rider", "Prediction": status,
                     "Count": 1, "Rider ID": rider["rider"],
                     "Motorcycle ID": rider["motorcycle"],
                     "Association confidence": rider["association"],
                     "Helmet confidence": rider["confidence"],
                     "Review": "Potential no-helmet case; human review required" if status == "NO_HELMET"
                     else "Uncertain classification; review required" if status == "UNKNOWN"
                     else "Helmet detected"})
    return rows or [{"Image": name, "Record": "Summary", "Prediction": "No detections",
                     "Count": 0, "Rider ID": None, "Motorcycle ID": None,
                     "Association confidence": None, "Helmet confidence": None,
                     "Review": "No objects detected in this image"}]


def image_analysis(factory):
    upload = st.file_uploader("Traffic image", type=["jpg", "jpeg", "png", "webp"])
    if not upload:
        st.info("Upload a JPEG, PNG, or WebP image to inspect traffic and rider helmet status.")
        return
    original = decode(upload.getvalue())
    st.caption(f"{upload.name} · {original.shape[1]} × {original.shape[0]} px · "
               f"{upload.size / (1024 * 1024):.1f} MB")
    if st.button("Analyze image", type="primary"):
        st.session_state.image_result = (upload.file_id, factory().process(original), original)
    saved = st.session_state.get("image_result")
    result = saved[1] if saved and saved[0] == upload.file_id else None
    left, right = st.columns(2, gap="medium")
    with left, st.container(border=True):
        st.subheader("Original image")
        st.image(comparison_preview(original), channels="BGR", width="stretch")
        st.download_button("Download original", upload.getvalue(), upload.name,
                           upload.type or "application/octet-stream", use_container_width=True)
    with right, st.container(border=True):
        st.subheader("Analysis result")
        if result is None:
            st.image(comparison_preview(original), channels="BGR", width="stretch")
            st.caption("Run analysis to show detections here.")
        else:
            st.image(comparison_preview(result.image), channels="BGR", width="stretch")
            success, encoded = cv2.imencode(".jpg", result.image)
            if success:
                st.download_button("Download annotated image", encoded.tobytes(),
                                   f"{upload.name.rsplit('.', 1)[0]}-annotated.jpg", "image/jpeg",
                                   use_container_width=True)
    if result is not None:
        st.subheader("Analysis Result Prediction")
        st.caption("Single-image predictions. Potential no-helmet cases require human review.")
        table = pd.DataFrame(prediction_rows(upload.name, result))
        st.dataframe(table, hide_index=True, width="stretch")
        st.download_button("Download prediction record (CSV)", table.to_csv(index=False).encode("utf-8-sig"),
                           f"{upload.name.rsplit('.', 1)[0]}-predictions.csv", "text/csv")
