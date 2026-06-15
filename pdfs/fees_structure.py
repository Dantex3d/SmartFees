from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
import os

from models.school import get_school
from models.fees import list_fee_components, total_fees, term_breakdown
from models.accounts import list_accounts

def fees_structure_pdf(path, school_id, year):
    school = get_school(school_id) or {}

    # Fetch fees
    boarding_fees = list_fee_components(school_id, "Boarding", year)
    total_board = total_fees(school_id, "Boarding", year)
    total_day = total_fees(school_id, "Day", year)

    styles = getSampleStyleSheet()

    # Styles
    name_style = ParagraphStyle("NameStyle", fontSize=14, alignment=1, fontName="Helvetica-Bold")
    info_style = ParagraphStyle("InfoStyle", fontSize=9, alignment=1)
    title_style = ParagraphStyle("TitleUnderline", fontSize=12, alignment=1,
                                 fontName="Helvetica-Bold", underline=True, spaceAfter=10)
    accounts_title = ParagraphStyle("AccountsTitle", fontSize=11, alignment=1,
                                    fontName="Helvetica-Bold", underline=True, spaceAfter=6)
    account_style = ParagraphStyle("AccountStyle", fontSize=9, alignment=1, spaceAfter=3)

    elements = []

    # -----------------------------
    # HEADER WITH LOGO + SCHOOL INFO
    # -----------------------------
    logo_path = os.path.join("assets", "logos", "logo.png")
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=30*mm, height=30*mm)
    else:
        logo = Paragraph("", styles["Normal"])

    addr_phone = f"Address: {school.get('address','')} | Phone: {school.get('contact','')}"
    school_info = [
        Paragraph(school.get("name","").upper(), name_style),
        Spacer(1, 6),
        Paragraph(addr_phone, info_style),
        Spacer(1, 6),
        Paragraph(f"Email: {school.get('email','')}", info_style)
    ]

    header_table = Table([[logo, school_info]], colWidths=[45*mm, 135*mm])
    header_table.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LINEBELOW", (0,0), (-1,0), 1, colors.black),
    ]))

    elements.append(header_table)
    elements.append(Spacer(1, 15))

    # -----------------------------
    # TITLE
    # -----------------------------
    elements.append(Paragraph(f"OFFICIAL FEES STRUCTURE – {year}", title_style))
    elements.append(Spacer(1, 15))

    # -----------------------------
    # TERM-BASED FEES STRUCTURE
    # -----------------------------
    data = [["Component", "Term 1", "Term 2", "Term 3"]]

    # Boarder components with term breakdown
    board_terms_total = [0, 0, 0]
    for fee in boarding_fees:
        amt = fee["amount"]
        terms = term_breakdown(amt)
        data.append([
            fee["component"],
            f"{terms[1]:.2f}", f"{terms[2]:.2f}", f"{terms[3]:.2f}"
        ])
        board_terms_total[0] += terms[1]
        board_terms_total[1] += terms[2]
        board_terms_total[2] += terms[3]

    # Boarder TOTAL row
    data.append([
        "Boarder TOTAL",
        f"{board_terms_total[0]:.2f}", f"{board_terms_total[1]:.2f}", f"{board_terms_total[2]:.2f}"
    ])

    # Day Scholar TOTAL row (only totals, no components)
    day_terms = term_breakdown(total_day)
    data.append([
        "Day Scholar TOTAL",
        f"{day_terms[1]:.2f}", f"{day_terms[2]:.2f}", f"{day_terms[3]:.2f}"
    ])

    table = Table(data, repeatRows=1, colWidths=[150, 100, 100, 100])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightblue),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("GRID", (0,0), (-1,-1), 0.5, colors.black),
        ("ALIGN", (1,1), (-1,-1), "CENTER"),
        ("BACKGROUND", (0,-2), (-1,-1), colors.lightgrey),
        ("FONTNAME", (0,-2), (-1,-1), "Helvetica-Bold"),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 20))

    # -----------------------------
    # OFFICIAL SCHOOL ACCOUNTS
    # -----------------------------
    elements.append(Paragraph("Make payment only to the following official school accounts:", accounts_title))

    accounts = list_accounts(school_id)
    if accounts:
        for acc in accounts:
            line = f"Bank: {acc['bank']} | Account Name: {acc['account_name']} | Account No: {acc['account_number']}"
            elements.append(Paragraph(line, account_style))
    else:
        elements.append(Paragraph("No official accounts found.", account_style))

    elements.append(Spacer(1, 15))
    elements.append(Paragraph("Pay on time to avoid inconvenience.", styles["Normal"]))

    # -----------------------------
    # BUILD PDF
    # -----------------------------
    doc = SimpleDocTemplate(path, pagesize=A4)
    doc.build(elements)
    return path
