from io import BytesIO

import pandas as pd


def report_data(rows):
    records = pd.DataFrame(rows)
    if records.empty:
        return records
    classified = records["helmet"] + records["no_helmet"]
    records["compliance_percent"] = (records["helmet"] * 100 / classified.where(classified > 0)).round(2)
    return records


def export_report(rows, format_name):
    records = report_data(rows)
    if format_name in {"CSV", "Excel"}:
        for field in ("source_name", "camera_name"):
            if field in records:
                records[field] = records[field].map(
                    lambda value: "'" + value if isinstance(value, str)
                    and value.lstrip().startswith(("=", "+", "-", "@")) else value)
    if format_name == "CSV":
        return records.to_csv(index=False, na_rep="N/A").encode("utf-8-sig")
    buffer = BytesIO()
    if format_name == "Excel":
        records.to_excel(buffer, index=False, na_rep="N/A")
    elif format_name == "PDF":
        from reportlab.graphics.charts.barcharts import VerticalBarChart
        from reportlab.graphics.shapes import Drawing
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
        from xml.sax.saxutils import escape

        styles = getSampleStyleSheet()
        content = [Paragraph("CIVIC EYE", styles["Title"]),
                   Paragraph("INTELLIGENT TRAFFIC SURVEILLANCE", styles["Normal"])]
        if not records.empty:
            labels = ["helmet", "no_helmet", "unknown", "violations"]
            chart = VerticalBarChart()
            chart.x, chart.y, chart.width, chart.height = 50, 25, 350, 100
            chart.data = [records[labels].sum().tolist()]
            chart.categoryAxis.categoryNames = ["Helmet", "No helmet", "Unknown", "Violations"]
            chart.valueAxis.valueMin = 0
            chart.bars[0].fillColor = colors.HexColor("#71767C")
            drawing = Drawing(450, 150)
            drawing.add(chart)
            content.append(drawing)
        for row in records.astype(object).where(records.notna(), "N/A").to_dict("records"):
            content.append(Paragraph(f"Session {escape(str(row['session_uuid']))}", styles["Heading2"]))
            content.append(Table([
                (key.replace("_", " ").title(), Paragraph(escape(str(value)), styles["BodyText"]))
                for key, value in row.items() if key != "session_uuid"
            ], colWidths=[155, 335], hAlign="LEFT"))
            content.append(Spacer(1, 10))
        SimpleDocTemplate(buffer).build(content)
    else:
        raise ValueError("Unsupported report format.")
    return buffer.getvalue()
