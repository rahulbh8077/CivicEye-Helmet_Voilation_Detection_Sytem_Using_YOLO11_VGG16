import streamlit as st

from utils.export_utils import export_report, report_data


def render(database):
    rows = database.summaries()
    if not rows:
        st.info("Reports appear once a video or live session has been recorded.")
        return
    choices = {row["id"]: f"{row['source_name']} · {row['start_time']}" for row in rows}
    ids = st.multiselect("Sessions", list(choices), format_func=choices.get)
    selected = [row for row in rows if not ids or row["id"] in ids]
    st.subheader("Report preview")
    st.caption(f"{len(selected)} selected session{'s' if len(selected) != 1 else ''} · Exported values come from recorded sessions")
    st.dataframe(report_data(selected), hide_index=True)
    st.subheader("Download")
    columns = st.columns(3)
    for column, (name, suffix, mime) in zip(columns, (("CSV", "csv", "text/csv"),
                               ("Excel", "xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
                               ("PDF", "pdf", "application/pdf"))):
        column.download_button(f"Download {name}", lambda fmt=name: export_report(selected, fmt),
                               f"traffic-report.{suffix}", mime, use_container_width=True)
