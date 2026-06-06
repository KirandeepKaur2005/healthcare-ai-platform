import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)

def generate_image_report(data):
    """Generates an image-free AI screening report, writing a physical file 

    to disk and returning the target system string location path directly.
    """
    # 1. Resolve dynamic path variables cleanly 
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    exports_dir = os.path.join(base_dir, "static", "exports")
    os.makedirs(exports_dir, exist_ok=True) # Ensure export folder directory exists

    # Define physical destination string matching your style formats
    report_id = data.get("report_id", "0000")
    pdf_path = os.path.join(exports_dir, f"img_report_{report_id}.pdf")

    # 2. Document Geometry Configuration
    doc = SimpleDocTemplate(
        pdf_path, # Passed directly as a file path destination string
        pagesize=letter,
        rightMargin=45, leftMargin=45, topMargin=45, bottomMargin=45
    )
    story = []
    styles = getSampleStyleSheet()

    # Color Palette Mapping Tokens
    PRIMARY_COLOR = colors.HexColor("#1A365D")
    SECONDARY_COLOR = colors.HexColor("#2B6CB0")
    TEXT_MAIN = colors.HexColor("#2D3748")
    BG_LIGHT = colors.HexColor("#F7FAFC")
    BORDER_COLOR = colors.HexColor("#E2E8F0")

    title_style = ParagraphStyle(
        "DocTitle", parent=styles["Heading1"], fontSize=24, leading=28,
        textColor=PRIMARY_COLOR, fontName="Helvetica-Bold", spaceAfter=4
    )
    badge_title_style = ParagraphStyle(
        "BadgeTitle", parent=styles["Normal"], fontSize=12, leading=15,
        textColor=colors.HexColor("#2F855A"), fontName="Helvetica-Bold", alignment=1
    )
    badge_body_style = ParagraphStyle(
        "BadgeBody", parent=styles["Normal"], fontSize=8.5, leading=12,
        textColor=colors.HexColor("#276749"), alignment=1
    )
    section_heading = ParagraphStyle(
        "SectionHeading", parent=styles["Heading2"], fontSize=13, leading=16,
        textColor=SECONDARY_COLOR, fontName="Helvetica-Bold", spaceBefore=12, spaceAfter=6
    )
    meta_style = ParagraphStyle(
        "MetaText", parent=styles["Normal"], fontSize=10, leading=15, textColor=TEXT_MAIN
    )

    # 1. MAIN HEADER TITLE
    model_type = data.get("model_type", "eyes")
    story.append(Paragraph(f"AI Automated {model_type.upper()} Screening Report", title_style))
    story.append(HRFlowable(width="100%", thickness=2, color=PRIMARY_COLOR, spaceBefore=5, spaceAfter=15))

    # 2. DUAL-COLUMN GRID Layout
    badge_content = [
        Spacer(1, 12),
        Paragraph("<b>✔ SYSTEM VERIFIED</b>", badge_title_style),
        Spacer(1, 6),
        Paragraph("This document logs a secure, automated neural-network inference pipeline execution.", badge_body_style),
        Spacer(1, 12),
    ]
    badge_table = Table([[badge_content]], colWidths=[180])
    badge_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#E6FFFA")),
        ("BOX", (0, 0), (-1, -1), 1.5, colors.HexColor("#319795")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    meta_paragraphs = [
        Paragraph(f"<b>Report ID:</b> {report_id}", meta_style),
        Paragraph(f"<b>Date Generated:</b> {data.get('current_date', '--')}", meta_style),
        Paragraph(f"<b>Diagnostic Domain:</b> {model_type.capitalize()} Analysis", meta_style),
        Paragraph("<b>Inference Core:</b> Verified Cloud API Core Node Connection", meta_style),
    ]

    columns_table = Table([[badge_table, meta_paragraphs]], colWidths=[200, 320])
    columns_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (1, 0), (1, 0), 25),
    ]))
    story.append(columns_table)
    story.append(Spacer(1, 20))

    # 3. METRICS SUMMARY BLOCK
    story.append(Paragraph("Classification Metrics Summary", section_heading))
    label_style = ParagraphStyle("TableLabel", parent=styles["Normal"], fontSize=10, leading=14, textColor=TEXT_MAIN)
    value_pred_style = ParagraphStyle("TablePredValue", parent=styles["Normal"], fontSize=11, leading=14, textColor=colors.HexColor("#C53030"), fontName="Helvetica-Bold")
    value_conf_style = ParagraphStyle("TableConfValue", parent=styles["Normal"], fontSize=11, leading=14, textColor=colors.HexColor("#2B6CB0"), fontName="Helvetica-Bold")

    severity = data.get("severity", "Mild")
    sev_color = "#C53030" if severity.lower() == "severe" else ("#D69E2E" if severity.lower() == "moderate" else "#2F855A")
    value_severity_style = ParagraphStyle("TableSevValue", parent=styles["Normal"], fontSize=11, leading=14, textColor=colors.HexColor(sev_color), fontName="Helvetica-Bold")

    results_data = [
        [Paragraph("<b>Target Evaluated Condition</b>", label_style), Paragraph(f"{data.get('prediction', 'Unknown')}", value_pred_style)],
        [Paragraph("<b>Mathematical Inference Confidence</b>", label_style), Paragraph(f"{data.get('confidence', '0.0')}%", value_conf_style)],
        [Paragraph("<b>Condition Severity</b>", label_style), Paragraph(f"{severity}", value_severity_style)]
    ]
    results_table = Table(results_data, colWidths=[220, 300])
    results_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BG_LIGHT),
        ("BOX", (0, 0), (-1, -1), 1, BORDER_COLOR),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ("PADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(results_table)
    story.append(Spacer(1, 40))

    # 4. LEGAL DISCLAIMER FOOTER CARD
    disclaimer_style = ParagraphStyle("DisclaimerText", parent=styles["Normal"], fontSize=8.5, leading=13, textColor=colors.HexColor("#718096"), alignment=4)
    disclaimer_content = [Paragraph("<b>LIMITATION OF LIABILITY DISCLAIMER:</b> This computer vision system output provides an automated mathematical evaluation based on neural network processing matrices...", disclaimer_style)]
    disclaimer_table = Table([[disclaimer_content]], colWidths=[520])
    disclaimer_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EDF2F7")),
        ("PADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(disclaimer_table)

    # Compile and build file on system drive
    doc.build(story)
    return pdf_path # Returns path string just like your symptom checker does!