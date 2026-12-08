from datetime import time

import pandas as pd
import plotly.express as px
import streamlit as st

from config.settings import ROOT
from core.event_manager import EVIDENCE
from dashboard.overview import metrics
from dashboard.theme import style_chart


def render(database, evidence=False):
    rows = database.rows("""SELECT v.*, s.session_uuid, s.camera_name, s.source_name FROM violations v
        JOIN sessions s ON s.id=v.session_id ORDER BY v.violation_timestamp DESC""")
    if not evidence:
        summaries = database.summaries()
        metrics(summaries)
        total = sum(row["riders"] for row in summaries)
        unknown = sum(row["unknown"] for row in summaries)
        st.caption(f"Unknown classification rate {100 * unknown / total:.1f}%" if total else
                   "Unknown classification rate N/A")
        statuses = {name: sum(row[name] for row in summaries) for name in ("helmet", "no_helmet", "unknown")}
        if total:
            st.plotly_chart(style_chart(px.pie(names=list(statuses), values=list(statuses.values()), title="Rider helmet status")), use_container_width=True)
    if not rows:
        st.info("No confirmed rider-level violations have been recorded.")
        return
    frame = pd.DataFrame(rows)
    timestamp = pd.to_datetime(frame["violation_timestamp"], utc=True, format="mixed")
    frame["date"], frame["time"] = timestamp.dt.date, timestamp.dt.time
    dates = st.date_input("Date range (UTC)", (frame["date"].min(), frame["date"].max()))
    if len(dates) == 2:
        frame = frame[frame["date"].between(*dates)]
    left, right = st.columns(2)
    start = left.time_input("From (UTC)", time.min)
    end = right.time_input("To (UTC)", time(23, 59, 59), step=60)
    frame = frame[frame["time"].map(lambda value: start <= value.replace(microsecond=0) <= end)]
    for field, label in (("camera_name", "Camera"), ("session_uuid", "Session"),
                         ("vehicle_tracking_id", "Vehicle ID"), ("rider_tracking_id", "Rider ID")):
        values = st.multiselect(label, frame[field].dropna().unique().tolist())
        if values:
            frame = frame[frame[field].isin(values)]
    if frame.empty:
        st.info("No evidence matches these filters.")
        return
    if evidence:
        for row in frame.head(50).to_dict("records"):
            if row["evidence_path"]:
                path = (ROOT / row["evidence_path"]).resolve()
                if path.is_relative_to(EVIDENCE.resolve()) and path.is_file():
                    with st.expander(f"{row['date']} · Rider {row['rider_tracking_id']} · Vehicle {row['vehicle_tracking_id']}"):
                        st.caption(f"{row['violation_timestamp']} · {row['source_name']} · "
                                   f"{row['session_uuid']} · Confidence {row['confidence']:.2f}")
                        st.image(path, width=420)
                        st.download_button("Download evidence", path.read_bytes(), path.name, "image/jpeg", key=row["id"])
        st.caption("Showing up to 50 matching records. Evidence requires human review.")
    else:
        daily = frame.groupby("date").size().reset_index(name="violations")
        st.plotly_chart(style_chart(px.bar(daily, x="date", y="violations", title="Daily violations")), use_container_width=True)
        hourly = frame["time"].map(lambda value: value.hour).value_counts().sort_index()
        st.plotly_chart(style_chart(px.bar(x=hourly.index, y=hourly.values, labels={"x": "Hour (UTC)", "y": "Violations"})), use_container_width=True)
        st.dataframe(frame.drop(columns=["evidence_path", "time", "date"]), hide_index=True)
