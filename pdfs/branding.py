import os
from reportlab.lib import colors

def draw_header(c, school):
    """
    Draws a professional school header with:
    - Logo (left)
    - School name + details (center)
    - Double underline (top thick, bottom thin)
    """

    # ---- PAGE SETUP ----
    width, height = c._pagesize
    top_y = height - 40

    # ---- SCHOOL DATA ----
    name = school.get("name", "Unnamed School")
    phone = school.get("phone", "")
    email = school.get("email", "")
    address = school.get("address", "")
    logo_path = school.get("logo_path")

    # ---- LOGO (RELATIVE PATH SAFE) ----
    if logo_path:
        abs_logo = os.path.join(os.getcwd(), logo_path)
        if os.path.exists(abs_logo):
            c.drawImage(
                abs_logo,
                40,
                top_y - 35,
                width=50,
                height=50,
                preserveAspectRatio=True,
                mask="auto"
            )

    # ---- SCHOOL NAME ----
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width / 2, top_y, name)

    # ---- OTHER DETAILS ----
    c.setFont("Helvetica", 9)
    details = " | ".join(filter(None, [address, phone, email]))
    if details:
        c.drawCentredString(width / 2, top_y - 15, details)

    # ---- DOUBLE UNDERLINE ----
    line_y = top_y - 25

    # Upper thick line
    c.setStrokeColor(colors.black)
    c.setLineWidth(2.2)
    c.line(30, line_y, width - 30, line_y)

    # Lower thin line
    c.setLineWidth(0.6)
    c.line(30, line_y - 4, width - 30, line_y - 4)

    # Reset stroke
    c.setLineWidth(1)
