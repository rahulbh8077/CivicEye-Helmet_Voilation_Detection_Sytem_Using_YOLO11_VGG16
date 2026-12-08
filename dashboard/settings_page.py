from dataclasses import replace

import streamlit as st

from config.settings import ROOT


def render(settings, device, model_page, busy):
    hardware = st.columns(3)
    hardware[0].metric("Inference device", device.selected.upper())
    hardware[1].metric("CUDA", "Available" if device.cuda_available else "Unavailable")
    hardware[2].metric("GPU", device.gpu_name or "None")
    st.caption(f"PyTorch {device.torch_version} · Changes apply to this browser session")
    if model_page:
        st.subheader("Model availability")
        for label, filename in (("Vehicle", settings.vehicle_model),
                                ("Helmet", settings.helmet_model), ("Optional head", settings.head_model)):
            path = ROOT / filename
            status = "Local file available" if path.is_file() else "Local file unavailable"
            st.caption(f"{label}: {filename} · {status}")
        st.info("Evaluation metrics are shown only after a labeled evaluation run; no live accuracy estimate is available here.")
    st.subheader("Model configuration" if model_page else "Processing and retention")
    with st.form("settings"):
        if model_page:
            values = {field: st.text_input(label, getattr(settings, field))
                      for field, label in (("vehicle_model", "Vehicle weights"),
                                           ("helmet_model", "Helmet weights"),
                                           ("head_model", "Optional head weights"))}
            values["helmet_image_size"] = st.number_input(
                "Helmet inference size", 32, 1920, settings.helmet_image_size, 32)
            for field in ("vehicle_confidence", "iou", "helmet_confidence",
                          "no_helmet_confidence", "unknown_threshold"):
                values[field] = st.slider(field.replace("_", " ").capitalize(), .05, 1.,
                                          getattr(settings, field), .05)
        else:
            values = {"device": st.selectbox("Device", ["auto", "cpu", "cuda"],
                                            index=["auto", "cpu", "cuda"].index(settings.device)),
                      "image_size": st.number_input("Image size", 128, 1920, settings.image_size, 32),
                      "frame_skip": st.number_input("Inference interval (frames)", 1, 12, settings.frame_skip),
                      "evidence_enabled": st.checkbox("Save evidence", settings.evidence_enabled),
                      "evidence_retention_days": st.number_input("Evidence retention (days)", 1, 3650,
                                                                  settings.evidence_retention_days)}
        if st.form_submit_button("Apply for this browser session", disabled=busy):
            st.session_state.settings = replace(settings, **values)
            st.rerun()
