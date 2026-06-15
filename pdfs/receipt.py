# pdfs/receipt.py
import os
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

from models.school import get_school

def payment_receipt_pdf(path, school_id, student, payment_info, balance):
    """
    Build a receipt PDF using the provided school_id, student dict, payment_info dict and balance.
    Expects:
      - path: full path to write PDF
      - school_id: integer id used to fetch school details
      - student: dict with keys name, admission_no, class_name, student_type
      - payment_info: dict with keys date, method, reference, amount, amount_words, served_by, receipt_no, term, year
      - balance: numeric new balance
    """
    # Ensure receipts folder exists
    os.makedirs(os.path.dirname(path), exist_ok=True)

    school = get_school(school_id) or {}
    styles = getSampleStyleSheet()

    # Styles
    title_style = ParagraphStyle("TitleStyle", fontSize=18, alignment=1, fontName="Helvetica-Bold")
    name_style = ParagraphStyle("NameStyle", fontSize=14, alignment=1, fontName="Helvetica-Bold")
    info_style = ParagraphStyle("InfoStyle", fontSize=10, alignment=1)
    student_style = ParagraphStyle("StudentStyle", fontSize=11, alignment=0)
    small_style = ParagraphStyle("SmallStyle", fontSize=9, alignment=0)

    elements = []

    # -----------------------------
    # HEADER WITH LOGO + BRAND + SCHOOL INFO
    # -----------------------------
    logo_path = school.get("logo_path") or os.path.join("assets", "logos", "logo.png")
    if logo_path and os.path.exists(logo_path):
        logo = Image(logo_path, width=30*mm, height=30*mm)
    else:
        logo = Paragraph("", styles["Normal"])

    brand_name = "SmartFees System"  # Your system brand
    school_name = school.get("name", "").upper() or brand_name

    addr_phone = f"Address: {school.get('address','N/A')} | Phone: {school.get('phone','N/A')}"
    school_info = [
        Paragraph(school_name, name_style),
        Spacer(1, 2),
        Paragraph(addr_phone, info_style),
        Spacer(1, 2),
        Paragraph(f"Email: {school.get('email','') or 'N/A'}", info_style)
    ]

    header_table = Table([[logo, school_info, Paragraph(brand_name, title_style)]],
                         colWidths=[35*mm, 100*mm, 45*mm])
    header_table.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LINEBELOW", (0,0), (-1,0), 1, colors.black),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 8))

    # -----------------------------
    # STUDENT INFO
    # -----------------------------
    elements.append(Paragraph(f"<b>Student:</b> {student.get('name','')}", student_style))
    elements.append(Paragraph(f"<b>Admission No:</b> {student.get('admission_no','')}", student_style))
    elements.append(Paragraph(f"<b>Class:</b> {student.get('class_name','')}", student_style))
    elements.append(Paragraph(f"<b>Student Type:</b> {student.get('student_type','')}", student_style))
    elements.append(Paragraph(f"<b>Served By:</b> {payment_info.get('served_by','')}", student_style))
    elements.append(Spacer(1, 6))

    # -----------------------------
    # RECEIPT NUMBER (from DB)
    # -----------------------------
    receipt_number = str(payment_info.get("receipt_no", "N/A"))
    elements.append(Paragraph(f"<b>Receipt No:</b> {receipt_number}", student_style))
    elements.append(Spacer(1, 6))

    # -----------------------------
    # PAYMENT TABLE (Vertical Layout)
    # -----------------------------
    table_data = [
        ["Date", str(payment_info.get("date",""))],
        ["Term", str(payment_info.get("term",""))],
        ["Year", str(payment_info.get("year",""))],
        ["Method", str(payment_info.get("method",""))],
        ["Reference", str(payment_info.get("reference",""))],
        ["Amount Paid", f"{float(payment_info.get('amount',0)):.2f}"],
        ["Amount in Words", payment_info.get("amount_words","")],
        ["New Balance", f"{float(balance):.2f}"]
    ]

    table = Table(table_data, hAlign="LEFT", colWidths=[120, 250])
    table.setStyle(TableStyle([
        ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"),
        ("ALIGN", (0,0), (-1,-1), "LEFT"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("GRID", (0,0), (-1,-1), 0.5, colors.black),
        ("BACKGROUND", (0,0), (-1,0), colors.whitesmoke)
    ]))
    elements.append(table)
    elements.append(Spacer(1, 12))

    # -----------------------------
    # FOOTER / BRANDING
    # -----------------------------
    elements.append(Paragraph("Thank you for your payment!", info_style))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph(f"{brand_name} - Secure school fee management", small_style))
    elements.append(Paragraph("This is a computer-generated receipt and does not require a signature.", small_style))

    # -----------------------------
    # WATERMARK FUNCTION
    # -----------------------------
    def draw_watermark(c: canvas.Canvas, doc_obj):
        page_width, page_height = doc_obj.pagesize

        # Big logo watermark in center (if exists)
        wm_path = os.path.join("assets", "watermarks", "watermark.png")
        if os.path.exists(wm_path):
            try:
                c.saveState()
                c.setFillAlpha(0.08)
                c.drawImage(
                    wm_path,
                    page_width/2 - 150, page_height/2 - 150,
                    width=300, height=300,
                    mask='auto', preserveAspectRatio=True
                )
                c.restoreState()
            except Exception:
                # don't fail PDF build because watermark failed
                pass

        # Repeated brand name diagonally
        brand_text = (school.get("name") or brand_name).upper()
        c.saveState()
        c.setFont("Helvetica-Bold", 10)
        c.setFillGray(0.92)
        try:
            for x in range(0, int(page_width), 120):
                for y in range(0, int(page_height), 120):
                    c.saveState()
                    c.translate(x, y)
                    c.rotate(45)
                    c.drawString(0, 0, brand_text)
                    c.restoreState()
        finally:
            c.restoreState()

    # -----------------------------
    # BUILD PDF
    # -----------------------------
    doc = SimpleDocTemplate(path, pagesize=A4, topMargin=20*mm, bottomMargin=20*mm)
    doc.build(elements, onFirstPage=draw_watermark, onLaterPages=draw_watermark)

    return path
