import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle

def draw_header(c, school):
    # Logo path
    logo_path = school.get("logo_path") or os.path.join("assets", "logos", "logo.png")
    if logo_path and os.path.exists(logo_path):
        c.drawImage(logo_path, 30, 770, width=90, height=90,
                    mask='auto', preserveAspectRatio=True)

    # School info
    school_name = school.get("name", "Unnamed School").upper()
    address = school.get("address", "")
    phone = school.get("phone", "")
    email = school.get("email", "")

    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(300, 800, school_name)
    c.setFont("Helvetica", 10)
    c.drawCentredString(300, 785, f"Address: {address} | Phone: {phone}")
    c.drawCentredString(300, 770, f"Email: {email}")

    # Underline header
    c.setStrokeColor(colors.black)
    c.setLineWidth(1)
    c.line(30, 760, 560, 760)


def fees_statement_pdf(school, student, term_fees, payments):
    # Ensure statements folder exists
    output_dir = "statements"
    os.makedirs(output_dir, exist_ok=True)

    path = os.path.join(output_dir, f"{student['admission_no']}_fees_statement.pdf")
    c = canvas.Canvas(path, pagesize=A4)

    # -----------------------------
    # HEADER
    # -----------------------------
    draw_header(c, school)

    # -----------------------------
    # WATERMARK IMAGE
    # -----------------------------
    wm_path = os.path.join("assets", "watermarks", "watermark.png")
    if os.path.exists(wm_path):
        c.saveState()
        c.setFillAlpha(0.1)
        page_width, page_height = A4
        c.drawImage(
            wm_path,
            page_width/2 - 120, page_height/2 - 120,
            width=240, height=240,
            mask='auto', preserveAspectRatio=True
        )
        c.restoreState()

    # -----------------------------
    # REPEATED SCHOOL NAME WATERMARK TEXT (diagonal)
    # -----------------------------
    school_name = school.get("name", "Unnamed School").upper()
    c.saveState()
    c.setFont("Helvetica-Bold", 9)
    c.setFillGray(0.9)

    page_width, page_height = A4
    for x in range(0, int(page_width), 150):
        for y in range(0, int(page_height), 150):
            c.saveState()
            c.translate(x, y)
            c.rotate(45)  # diagonal text
            c.drawString(0, 0, school_name)
            c.restoreState()
    c.restoreState()

    # -----------------------------
    # TITLE
    # -----------------------------
    c.setFont("Helvetica-Bold", 14)
    c.drawString(30, 740, f"{school_name} Fees Statement")

    # -----------------------------
    # STUDENT DETAILS
    # -----------------------------
    student_name = student.get("name", "Unknown")
    adm_no = student.get("admission_no", "-")
    student_class = student.get("class_name", "-")
    student_type = student.get("student_type", "-")  # ✅ added

    c.setFont("Helvetica", 11)
    c.drawString(30, 720, f"Student: {student_name}")
    c.drawString(30, 705, f"Adm No: {adm_no} | Class: {student_class} | Student Type: {student_type}")

    # -----------------------------
    # TERM FEES
    # -----------------------------
    y = 680
    c.setFont("Helvetica-Bold", 12)
    c.drawString(30, y, "Term-wise Fees")
    y -= 18
    c.setFont("Helvetica", 10)
    for tf in term_fees or []:
        c.drawString(
            30, y,
            f"Year {tf.get('year','?')} Term {tf.get('term','?')}: "
            f"Due {tf.get('amount_due',0):.2f}, Paid {tf.get('amount_paid',0):.2f}, Balance {tf.get('balance',0):.2f}"
        )
        y -= 16

    # -----------------------------
    # PAYMENTS TABLE
    # -----------------------------
    y -= 30
    c.setFont("Helvetica-Bold", 12)
    c.drawString(30, y, "Payment History")
    y -= 25

    data = [["Date", "Method", "Reference", "Amount"]]
    for p in payments or []:
        data.append([
            p.get("date",""),
            p.get("method",""),
            p.get("reference","-"),
            f"{p.get('amount',0):.2f}"
        ])

    payment_table = Table(data, colWidths=[100, 80, 150, 80])
    payment_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightblue),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("GRID", (0,0), (-1,-1), 0.5, colors.black),
        ("ALIGN", (3,1), (-1,-1), "RIGHT"),
    ]))

    # Wrap and draw table at current y position
    table_width, table_height = payment_table.wrapOn(c, 500, 400)
    payment_table.drawOn(c, 30, y - table_height)

    # -----------------------------
    # FOOTER
    # -----------------------------
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(30, 30, f"{school_name} | Generated automatically")
    c.drawString(300, 30, "Powered by SmartFees System | 0700269517")

    c.showPage()
    c.save()
    return path
