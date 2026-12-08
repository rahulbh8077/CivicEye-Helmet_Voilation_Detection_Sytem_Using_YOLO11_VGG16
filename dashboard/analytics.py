import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.theme import style_chart


def render(database):
    events = pd.DataFrame(database.rows("""SELECT e.*, v.vehicle_type FROM detection_events e
       JOIN vehicles v ON v.session_id=e.session_id AND v.tracking_id=e.tracking_id"""))
    if events.empty:
        st.info("Vehicle charts appear after the first counting event.")
        return
    category = events.groupby("vehicle_type").size().reset_index(name="count")
    st.plotly_chart(style_chart(px.bar(category, x="vehicle_type", y="count", title="Vehicle category distribution")), use_container_width=True)
    events["interval"] = pd.to_datetime(events["created_at"], utc=True, format="mixed").dt.floor("15min")
    flow = events.groupby(["interval", "vehicle_type"]).size().reset_index(name="count")
    st.plotly_chart(style_chart(px.line(flow, x="interval", y="count", color="vehicle_type", title="Traffic flow by 15-minute interval")), use_container_width=True)
    events["group"] = events["vehicle_type"].where(events["vehicle_type"] == "motorcycle", "other")
    mix = events.groupby("group").size().reset_index(name="count")
    st.plotly_chart(style_chart(px.pie(mix, names="group", values="count", title="Motorcycles vs other vehicles")), use_container_width=True)
    crossings = events[events["event_type"].isin(("positive", "negative"))]
    if not crossings.empty:
        st.plotly_chart(style_chart(px.histogram(crossings, x="event_type", color="vehicle_type", title="Counting-line directions")), use_container_width=True)
    st.dataframe(pd.DataFrame(database.summaries()), hide_index=True)
