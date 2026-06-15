# models/payment.py
import os
import random
import string
import logging
from datetime import datetime

from db.connection import get_conn
from pdfs.receipt import payment_receipt_pdf
from models.fees import initialize_term_fees_for_student
from models.school import get_school
import inflect

# Setup basic logging to file
logging.basicConfig(filename="error.log", level=logging.ERROR,
                    format="%(asctime)s %(levelname)s %(message)s")

p = inflect.engine()

def amount_in_words(amount: float) -> str:
    words = p.number_to_words(int(amount))
    return f"{words.capitalize()} shillings only"

def _generate_random_part(length=6):
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def _school_prefix(school_id):
    # Create a short prefix from school_id (keeps letters if provided)
    return f"S{int(school_id) % 100:02d}"

def generate_receipt_no_unique(cur, school_id, attempts=10):
    """
    Generate an MPesa-style receipt code that is unique in Payments for the given school.
    Format: <prefix><RANDOM6><suffix2>  e.g. S01BCE19A47
    Will try `attempts` times before raising an exception.
    """
    prefix = _school_prefix(school_id)
    for _ in range(attempts):
        random_part = _generate_random_part(6)
        suffix = f"{random.randint(10,99)}"
        candidate = f"{prefix}{random_part}{suffix}"
        cur.execute("SELECT 1 FROM Payments WHERE school_id=? AND receipt_no=? LIMIT 1", (school_id, candidate))
        if not cur.fetchone():
            return candidate
    raise RuntimeError("Unable to generate unique receipt number after several attempts.")

def record_payment(
    school_id,
    adm_no,
    year,
    term,
    method,
    amount,
    reference=None,
    served_by=None
):
    conn = get_conn()
    # Return rows as dicts
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    cur = conn.cursor()

    try:
        # -----------------------------
        # FETCH STUDENT
        # -----------------------------
        cur.execute("""
            SELECT s.admission_no, s.name, s.class_id, s.student_type, c.name AS class_name
            FROM Students s
            JOIN Classes c ON s.class_id = c.id
            WHERE s.admission_no=? AND s.school_id=? AND s.status='Active'
        """, (adm_no, school_id))

        student = cur.fetchone()
        if not student:
            raise ValueError("Student not found or inactive.")

        # -----------------------------
        # Ensure term fees exist (pass student_type)
        # -----------------------------
        initialize_term_fees_for_student(school_id, adm_no, year, student.get("student_type"))

        # -----------------------------
        # DUPLICATE REFERENCE CHECK
        # -----------------------------
        if reference and method in ("Bank", "MPesa"):
            cur.execute("""
                SELECT COUNT(*) AS c
                FROM Payments
                WHERE school_id=? AND reference=?
            """, (school_id, reference))
            if cur.fetchone()["c"] > 0:
                raise ValueError("Duplicate payment reference detected.")

        # -----------------------------
        # GET TERM FEES
        # -----------------------------
        cur.execute("""
            SELECT id, amount_due, amount_paid, balance
            FROM TermFees
            WHERE admission_no=? AND school_id=? AND year=? AND term=?
        """, (adm_no, school_id, year, term))
        tf = cur.fetchone()
        if not tf:
            raise ValueError("Term fees not initialized.")

        if float(amount) <= 0:
            raise ValueError("Payment amount must be greater than zero.")
        if float(amount) > float(tf["balance"]):
            raise ValueError("Payment exceeds outstanding balance.")

        # -----------------------------
        # GENERATE MPesa-style RECEIPT NUMBER (unique)
        # -----------------------------
        next_receipt = generate_receipt_no_unique(cur, school_id)

        # -----------------------------
        # Ensure served_by is a string
        # -----------------------------
        served_by_val = served_by["username"] if isinstance(served_by, dict) else (served_by or "")

        # -----------------------------
        # INSERT PAYMENT
        # -----------------------------
        cur.execute("""
            INSERT INTO Payments
            (admission_no, school_id, method, reference, amount, year, term, served_by, receipt_no)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            student["admission_no"],
            school_id,
            method,
            reference,
            float(amount),
            int(year),
            int(term),
            served_by_val,
            next_receipt
        ))

        payment_id = cur.lastrowid

        # -----------------------------
        # UPDATE BALANCE
        # -----------------------------
        new_paid = round(float(tf["amount_paid"]) + float(amount), 2)
        new_bal = round(float(tf["amount_due"]) - new_paid, 2)

        cur.execute("""
            UPDATE TermFees
            SET amount_paid=?, balance=?
            WHERE id=?
        """, (new_paid, new_bal, tf["id"]))

        conn.commit()

    except Exception:
        conn.rollback()
        logging.exception("Error recording payment")
        raise
    finally:
        # Keep connection open for PDF generation? close here and reopen later for safety.
        conn.close()

    # -----------------------------
    # GET SCHOOL (for PDF)
    # -----------------------------
    school = get_school(school_id)
    if not school:
        # Payment already saved; return with pdf error flag
        return {
            "payment_id": payment_id,
            "receipt_no": next_receipt,
            "receipt_path": None,
            "new_balance": new_bal,
            "student": student,
            "payment": None,
            "pdf_generated": False,
            "pdf_error": "School not found for receipt generation."
        }

    # -----------------------------
    # PREPARE PAYMENT DICT FOR PDF AND UI
    # -----------------------------
    payment = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "method": method,
        "reference": reference or "",
        "amount": float(amount),
        "amount_words": amount_in_words(amount),
        "year": int(year),
        "term": int(term),
        "served_by": served_by_val,
        "class_name": student.get("class_name"),
        "receipt_no": next_receipt
    }

    # -----------------------------
    # GENERATE RECEIPT PDF (safe)
    # -----------------------------
    receipt_dir = "receipts"
    os.makedirs(receipt_dir, exist_ok=True)
    safe_name = student["name"].replace(" ", "_")
    receipt_path = f"{receipt_dir}/receipt_{safe_name}_{payment_id}.pdf"

    pdf_generated = False
    pdf_error = None
    try:
        # payment_receipt_pdf expects (path, school_id, student, payment_info, balance)
        payment_receipt_pdf(receipt_path, school_id, student, payment, new_bal)
        pdf_generated = True
    except Exception as e:
        logging.exception("Receipt PDF generation failed")
        pdf_error = str(e)
        # Do not raise — payment is already saved. Return info so UI can show message.

    return {
        "payment_id": payment_id,
        "receipt_no": next_receipt,
        "receipt_path": receipt_path if pdf_generated else None,
        "new_balance": new_bal,
        "student": student,
        "payment": payment,
        "pdf_generated": pdf_generated,
        "pdf_error": pdf_error
    }
