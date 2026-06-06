from reportlab.platypus import *
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from datetime import datetime
import tempfile
from flask_login import current_user

def generate_pdf(data):

    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")

    doc = SimpleDocTemplate(
        temp_file.name,
        pagesize=A4,
        leftMargin=30,
        rightMargin=30,
        topMargin=30,
        bottomMargin=20
    )

    styles = getSampleStyleSheet()

    # 🎨 Styles
    title = ParagraphStyle(name="title", fontSize=18, textColor=colors.black)
    subtitle = ParagraphStyle(name="sub", fontSize=10, textColor=colors.grey)
    section = ParagraphStyle(name="section", fontSize=12, textColor=colors.HexColor("#4F93E8"))
    normal = styles["Normal"]

    elements = []

    page_width = A4[0]
    usable_width = page_width - 60

    # 🔷 HEADER (like flex layout)
    header_table = Table([
        [
            Paragraph("<b>AI Diagnosis Report</b><br/><font size=9>Smart Healthcare, better tomorrow</font>", title),
            Paragraph(
                f"<b>Report ID:</b> 001<br/>"
                f"<b>Date:</b> {datetime.now().strftime('%Y-%m-%d')}<br/>"
                f"<b>Time:</b> {datetime.now().strftime('%H:%M')}",
                normal
            )
        ]
    ], colWidths=[usable_width * 0.6, usable_width * 0.4])

    header_table.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, 0), 2, colors.HexColor("#4F93E8")),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
    ]))

    elements.append(header_table)
    elements.append(Spacer(1, 15))

    # 🔷 PATIENT DETAILS (3 columns like your HTML)
    elements.append(Paragraph("<b>Patient Details</b>", section))
    elements.append(Spacer(1, 8))   # 👈 ADD THIS

    patient_table = Table([
        ["Name", "Age", "Gender"],
        [current_user.username, data["Age"], data["Gender"]]
    ], colWidths=[usable_width/3]*3)

    patient_table.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 1, colors.grey),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke),
    ]))

    elements.append(patient_table)
    elements.append(Spacer(1, 15))

    # 🔷 INPUT PARAMETERS TABLE
    elements.append(Paragraph("<b>Input Parameters</b>", section))
    elements.append(Spacer(1, 8))

    input_data = [
        ["Parameter", "Value", "Normal"],
        ["Heart Rate", data["Heart_Rate_bpm"], "60-100"],
        ["Oxygen", data["Oxygen_Saturation_%"], "95-100"],
        ["Temperature", data["Body_Temperature_C"], "36-37.5"],
        ["BP Systole", data["bp_systole"], "90-120"],
        ["BP Diastole", data["bp_diastole"], "60-80"],
    ]

    table = Table(input_data, colWidths=[usable_width/3]*3)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAF3FF")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#4F93E8")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 15))

    # 🔷 RESULT BOX
    elements.append(Paragraph("<b>Prediction Result</b>", section))
    elements.append(Spacer(1, 8))

    result_table = Table([
        [Paragraph(f"<font size=14 color='#4F93E8'><b>{data['Diagnosis']}</b></font>", normal)],
        [Paragraph(f"Severity: <b>{data['Severity']}</b>", normal)],
    ], colWidths=[usable_width])

    result_table.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 1, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))

    elements.append(result_table)
    elements.append(Spacer(1, 10))

    # 🔷 CONFIDENCE (clean version)
    elements.append(Spacer(1, 10))

    confidence_data = [
        ["Metric", "Confidence"],
        ["Diagnosis", f"{data['Diagnosis_confidence']}%"],
        ["Severity", f"{data['Severity_confidence']}%"],
        ["Treatment", f"{data['Treatment_confidence']}%"],
    ]

    conf_table = Table(
        confidence_data,
        colWidths=[usable_width * 0.4, usable_width * 0.2]  # 👈 tighter width
    )

    conf_table.setStyle(TableStyle([
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("TEXTCOLOR", (1, 0), (-1, -1), colors.HexColor("#5CC588")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#EAF3FF")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.HexColor("#4F93E8")),
    ]))

    elements.append(conf_table)
    elements.append(Spacer(1, 12))

    # 🔷 RECOMMENDATION BOX
    rec_table = Table([
        [Paragraph("<b>Recommendation Action Plan</b><br/>" + data["Treatment"], normal)]
    ], colWidths=[usable_width])

    rec_table.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#4F93E8")),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EAF3FF")),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))

    elements.append(rec_table)
    elements.append(Spacer(1, 15))

    # 🔷 DISCLAIMER
    elements.append(Paragraph(
        "<b>Disclaimer:</b> This is AI-generated and not a medical diagnosis.",
        ParagraphStyle(name="disc", fontSize=9, textColor=colors.grey)
    ))

    doc.build(elements)

    return temp_file.name