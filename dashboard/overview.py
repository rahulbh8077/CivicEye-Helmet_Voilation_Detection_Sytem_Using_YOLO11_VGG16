"""Recorded traffic intelligence and live source state."""

from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.theme import COLORS, style_chart


def metrics(rows, job=None):
    """Shared metrics used by violation review."""
    totals = {name: sum(row[name] for row in rows) for name in
              ("total_vehicles", "motorcycles", "riders", "helmet", "no_helmet", "unknown", "violations")}
    classified = totals["helmet"] + totals["no_helmet"]
    compliance = f"{100 * totals['helmet'] / classified:.1f}%" if classified else "N/A"
    active = int(bool(job and job.thread.is_alive()))
    snapshot = job.snapshot() if job else {}
    fps = f"{snapshot['fps']:.1f}" if active and snapshot.get("fps") is not None else "—"
    values = (("Vehicles detected", totals["total_vehicles"]),
              ("Active source", active), ("Riders tracked", totals["riders"]),
              ("Potential violations", totals["violations"]),
              ("Processing FPS", fps), ("Helmet compliance", compliance))
    columns = st.columns(3)
    for index, (label, value) in enumerate(values):
        columns[index % 3].metric(label, value)


def _section(title, subtitle=None):
    st.markdown(f'<div class="ti-section-title">{escape(title)}</div>'
                + (f'<div class="ti-section-sub">{escape(subtitle)}</div>' if subtitle else ""),
                unsafe_allow_html=True)


def _panel(title, details):
    body = "".join(
        f'<div class="ti-detail"><span>{escape(str(label))}</span><strong>{escape(str(value))}</strong></div>'
        for label, value in details
    )
    st.markdown(f'<div class="ti-panel"><div class="ti-panel-title">{escape(title)}</div>{body}</div>',
                unsafe_allow_html=True)


def render(database, device, job):
    _, refresh = st.columns([8, 1])
    with refresh:
        if st.button("↻ Refresh", key="overview_refresh",
                     help="Reload recorded sessions and active source status"):
            st.rerun()
    rows = database.summaries()
    active = bool(job and job.thread.is_alive())
    snapshot = job.snapshot() if job else {}
    status = snapshot.get("status", "Idle") if active else "No active source"
    st.markdown("""<div class="ti-hero"><div class="ti-hero-kicker">CIVIC EYE</div>
        <h2>Traffic Intelligence Command Center</h2>
        <p>Monitor vehicles, analyze traffic patterns, and review potential safety violations.</p></div>""",
        unsafe_allow_html=True)

    totals = {name: sum(row[name] for row in rows) for name in
              ("total_vehicles", "riders", "helmet", "no_helmet", "unknown", "violations")}
    classified = totals["helmet"] + totals["no_helmet"]
    compliance = 100 * totals["helmet"] / classified if classified else None
    cards = st.columns(4, gap="small")
    for column, label, value in zip(cards,
                                    ("Vehicles Detected", "Riders Tracked", "Potential Violations", "Helmet Compliance"),
                                    (totals["total_vehicles"], totals["riders"], totals["violations"],
                                     f"{compliance:.1f}%" if compliance is not None else "N/A")):
        column.metric(label, value)

    _section("Operational overview", "Metrics and charts are calculated from recorded sessions.")
    if not rows:
        st.info("No recorded sessions yet. Analyze footage or connect a camera to populate the overview.")
        _panel("Source status", (("State", status), ("Inference device", device.selected.upper()),
                                 ("Active sources", 1 if active else 0)))
        return

    sessions = pd.DataFrame(rows)
    sessions["started"] = pd.to_datetime(sessions["start_time"], utc=True, errors="coerce")
    daily = sessions.dropna(subset=["started"]).assign(day=lambda frame: frame["started"].dt.date)
    daily = daily.groupby("day", as_index=False)["total_vehicles"].sum()
    categories = database.rows("""SELECT v.vehicle_type AS category, COUNT(*) AS count
        FROM detection_events e JOIN vehicles v
          ON v.session_id=e.session_id AND v.tracking_id=e.tracking_id
        GROUP BY v.vehicle_type ORDER BY count DESC""")

    left, right = st.columns([1.55, 1], gap="medium")
    with left:
        if not daily.empty:
            trend = go.Figure(go.Scatter(
                x=daily["day"], y=daily["total_vehicles"], mode="lines+markers",
                line=dict(color=COLORS["platinum"], width=2),
                marker=dict(color=COLORS["text"], size=6),
                fill="tozeroy", fillcolor="rgba(213,212,206,0.07)",
                hovertemplate="%{x}<br>%{y} vehicles<extra></extra>",
            ))
            trend.update_layout(title="TRAFFIC ACTIVITY TREND", height=300,
                                xaxis_title=None, yaxis_title="Vehicles", showlegend=False)
            st.plotly_chart(style_chart(trend), width="stretch")
        else:
            _panel("Traffic activity trend", (("Status", "No timestamped sessions"),))
    with right:
        if categories:
            bars = go.Figure(go.Bar(
                x=[item["count"] for item in categories],
                y=[item["category"].title() for item in categories],
                orientation="h", marker_color=COLORS["platinum"],
                hovertemplate="%{y}: %{x}<extra></extra>",
            ))
            bars.update_layout(title="VEHICLE CATEGORY DISTRIBUTION", height=300,
                               xaxis_title="Detections", yaxis_title=None, showlegend=False)
            st.plotly_chart(style_chart(bars), width="stretch")
        else:
            _panel("Vehicle category distribution", (("Status", "No vehicle detections"),))

    lower_left, lower_right = st.columns([1, 1.55], gap="medium")
    with lower_left:
        if classified:
            donut = go.Figure(go.Pie(
                labels=["Helmet", "No helmet"], values=[totals["helmet"], totals["no_helmet"]],
                hole=.72, marker=dict(colors=[COLORS["platinum"], COLORS["slate"]],
                                  line=dict(color=COLORS["surface"], width=2)),
                textinfo="none", hovertemplate="%{label}: %{value}<extra></extra>",
            ))
            donut.update_layout(title="HELMET COMPLIANCE", height=280,
                                annotations=[dict(text=f"{compliance:.1f}%", x=.5, y=.5,
                                                  font=dict(size=24, color=COLORS["text"]), showarrow=False)],
                                legend=dict(orientation="h", y=-.12, x=.5, xanchor="center"))
            st.plotly_chart(style_chart(donut), width="stretch")
        else:
            _panel("Helmet compliance", (("Status", "No classified riders"),))
    with lower_right:
        events = database.rows("""SELECT e.created_at AS Time, v.vehicle_type AS Vehicle,
            s.source_name AS Source, e.confidence AS Confidence
            FROM detection_events e JOIN vehicles v
              ON v.session_id=e.session_id AND v.tracking_id=e.tracking_id
            JOIN sessions s ON s.id=e.session_id ORDER BY e.id DESC LIMIT 6""")
        _section("Recent detection events")
        if events:
            frame = pd.DataFrame(events)
            frame["Confidence"] = frame["Confidence"].map(lambda value: f"{value:.0%}")
            st.dataframe(frame, hide_index=True, width="stretch")
        else:
            st.caption("No detection events have been recorded.")

    _section("Source and camera status")
    current = rows[0]
    source_name = snapshot.get("source_name") if active else None
    device_name = job.pipeline.device if active else device.selected
    source, latest = st.columns(2, gap="medium")
    with source:
        _panel("Current source", (("State", status),
                                  ("Source", source_name or ("Connected" if active else "None connected")),
                                  ("Inference device", str(device_name).upper()),
                                  ("Processing FPS", f"{snapshot['fps']:.1f}" if active and snapshot.get("fps") is not None else "—")))
    with latest:
        _panel("Latest recorded session", (("Source", current["source_name"]),
                                           ("Camera", current["camera_name"] or "Not specified"),
                                           ("Type", current["source_type"]),
                                           ("Status", current["processing_status"])))
