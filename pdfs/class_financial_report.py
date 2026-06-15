# pdfs/class_financial_report.py
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from models.school import get_school
import os

PAGE_WIDTH, PAGE_HEIGHT = A4

# Try to register a robust font; fall back to Helvetica if not available
try:
    pdfmetrics.registerFont(TTFont('DejaVuSans', 'DejaVuSans.ttf'))
    DEFAULT_FONT = 'DejaVuSans'
except Exception:
    DEFAULT_FONT = 'Helvetica'


def draw_header(canvas, doc, school, underline_school_name=False):
    """
    Draw a compact header at the very top of each page using the canvas.
    Drawing on the canvas keeps the flowable area higher so tables start closer to the top.
    """
    left_margin = doc.leftMargin
    right_margin = doc.rightMargin
    usable_width = PAGE_WIDTH - left_margin - right_margin

    # Baseline for header text area
    y_top = PAGE_HEIGHT - 40

    # Draw logo if available
    logo_path = school.get("logo_path") if isinstance(school, dict) else None
    if not logo_path:
        logo_path = os.path.join("assets", "logos", "logo.png")

    logo_w = 30 * mm
    logo_h = 30 * mm
    x_logo = left_margin
    try:
        if logo_path and os.path.exists(logo_path):
            canvas.drawImage(logo_path, x_logo, y_top - logo_h + 5, width=logo_w, height=logo_h, preserveAspectRatio=True, mask='auto')
    except Exception:
        # ignore image drawing errors so PDF still generates
        pass

    # School name (centered, uppercase)
    school_name = ""
    if isinstance(school, dict):
        school_name = (school.get("name") or "").upper()
    canvas.setFont(DEFAULT_FONT, 18)
    canvas.setFillColor(colors.HexColor("#003366"))
    canvas.drawCentredString(left_margin + usable_width / 2, y_top, school_name)

    # Underline the school name if requested
    if underline_school_name and school_name:
        text_width = canvas.stringWidth(school_name, DEFAULT_FONT, 16)
        x1 = left_margin + (usable_width - text_width) / 2
        x2 = x1 + text_width
        canvas.setLineWidth(1)
        canvas.setStrokeColor(colors.HexColor("#003366"))
       

    # Optional tagline
    tagline = ""
    if isinstance(school, dict):
        tagline = school.get("tagline") or ""
    if tagline:
        canvas.setFont(DEFAULT_FONT, 12)
        canvas.setFillColor(colors.HexColor("#666666"))
        canvas.drawCentredString(left_margin + usable_width / 2, y_top - 14, tagline)

    # Address and contact lines (smaller)
    addr = "Address: N/A"
    email = "Email: N/A"
    phone = ""
    if isinstance(school, dict):
        addr = f"Address: {school.get('address','N/A')}"
        phone = school.get('phone', '')
        if phone:
            addr = f"{addr} | Phone: {phone}"
        email = f"Email: {school.get('email','N/A')}"
    canvas.setFont(DEFAULT_FONT, 12)
    canvas.setFillColor(colors.black)
    canvas.drawCentredString(left_margin + usable_width / 2, y_top - 26, addr)
    canvas.drawCentredString(left_margin + usable_width / 2, y_top - 38, email)

    # Divider line under header
    canvas.setStrokeColor(colors.black)
    canvas.setLineWidth(0.5)
    canvas.line(left_margin, y_top - 70, left_margin + usable_width, y_top - 70)


def draw_footer(canvas, doc):
    """
    Simple footer with page number on the right.
    """
    left_margin = doc.leftMargin
    right_margin = doc.rightMargin
    usable_width = PAGE_WIDTH - left_margin - right_margin
    page_num = canvas.getPageNumber()
    footer_text = f"Page {page_num}"
    canvas.setFont(DEFAULT_FONT, 12)
    canvas.setFillColor(colors.grey)
    canvas.drawRightString(left_margin + usable_width, 12, footer_text)


def class_financial_report_pdf(path, school_id, report_data, year,
                               header_logo=True, underline_school_name=True):

    school = get_school(school_id) or {}

    # Margins: top margin is small because header is drawn on canvas
    left_margin = 25
    right_margin = 25
    top_margin = 95
    bottom_margin = 25

    doc = SimpleDocTemplate(
        path,
        pagesize=A4,
        rightMargin=right_margin,
        leftMargin=left_margin,
        topMargin=top_margin,
        bottomMargin=bottom_margin
    )

    styles = getSampleStyleSheet()
    class_line_style = ParagraphStyle("ClassLine", fontName=DEFAULT_FONT, fontSize=12, leading=14, alignment=1)
    small_center = ParagraphStyle("SmallCenter", fontName=DEFAULT_FONT, fontSize=9, alignment=1)

    elements = []
    # Small spacer to leave room below the header drawn on canvas
    elements.append(Spacer(1, 15))

    # Title / class line
    class_name = report_data.get('class', {}).get('name', 'N/A')
    elements.append(Paragraph(f"<b>CLASS:</b> {class_name} &nbsp;&nbsp; <b>FINANCIAL REPORT</b> {year}", class_line_style))
    elements.append(Spacer(1, 8))

    # -------------------------
    # Student fees table
    # -------------------------
    students = report_data.get('students', [])
    usable_width = PAGE_WIDTH - left_margin - right_margin

    # Column widths (proportional)
    col_widths = [
        usable_width * 0.12,  # Adm No
        usable_width * 0.40,  # Student Name
        usable_width * 0.12,  # Type
        usable_width * 0.12,  # Total Fees
        usable_width * 0.12,  # Paid
        usable_width * 0.12   # Balance
    ]

    # Header row + data rows
    data = [["Adm No", "Student Name", "Type", "Total Fees", "Paid", "Balance"]]
    for s in students:
        data.append([
            s.get('admission_no', ''),
            s.get('name', ''),
            s.get('student_type', ''),
            f"{s.get('total_due', 0):,.2f}",
            f"{s.get('total_paid', 0):,.2f}",
            f"{s.get('balance', 0):,.2f}"
        ])

    table = Table(data, colWidths=col_widths, repeatRows=1)
    table_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#003366")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), DEFAULT_FONT),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.grey),
        ('ALIGN', (3, 1), (-1, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 6),
    ])

    # Highlight rows with outstanding balance and emphasize balance value
    for idx, s in enumerate(students, start=1):
        try:
            balance = float(s.get('balance', 0) or 0)
        except Exception:
            balance = 0
        if balance > 0:
            table_style.add('BACKGROUND', (0, idx), (-1, idx), colors.HexColor("#FFF6F6"))
            table_style.add('TEXTCOLOR', (5, idx), (5, idx), colors.HexColor("#990000"))
            table_style.add('FONTNAME', (5, idx), (5, idx), DEFAULT_FONT)

    table.setStyle(table_style)
    elements.append(table)
    elements.append(Spacer(1, 12))

    # -------------------------
    # Horizontal Fees Analysis table (metrics as columns)
    # -------------------------
    summary = report_data.get('summary', {})
    metrics = [
        "Total Students",
        "Total Expected",
        "Total Paid",
        "Total Balance",
        "Class Progress (%)"
    ]
    values = [
        str(summary.get('total_students', 0)),
        f"{summary.get('total_due', 0):,.2f}",
        f"{summary.get('total_paid', 0):,.2f}",
        f"{summary.get('total_balance', 0):,.2f}",
        f"{summary.get('progress', 0)}%"
    ]

    # Weights for column widths (slightly favor numeric columns)
    weights = [1.0, 1.0, 1.0, 1.0, 0.9]
    total_weight = sum(weights)
    analysis_col_widths = [usable_width * (w / total_weight) for w in weights]

    analysis_data = [metrics, values]
    analysis_table = Table(analysis_data, colWidths=analysis_col_widths)
    analysis_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#006699")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), DEFAULT_FONT),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.grey),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('ALIGN', (0, 1), (-1, 1), 'RIGHT'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 6),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor("#F7FBFF")),
    ]))

    # Make first column center-aligned (label) and numeric columns right-aligned
    analysis_table.setStyle(TableStyle([
        ('ALIGN', (0, 1), (0, 1), 'CENTER'),
        ('ALIGN', (1, 1), (-1, 1), 'RIGHT'),
    ]))

    elements.append(Paragraph("<b>Fees Analysis</b>", small_center))
    elements.append(Spacer(1, 6))
    elements.append(analysis_table)
    elements.append(Spacer(1, 10))

    # -------------------------
    # Build document with header/footer
    # -------------------------
    def on_page(canvas, doc_obj):
        # Always draw header so it appears even if caller forgets to pass header_logo flag
        draw_header(canvas, doc_obj, school, underline_school_name=underline_school_name)
        draw_footer(canvas, doc_obj)

    doc.build(elements, onFirstPage=on_page, onLaterPages=on_page)
