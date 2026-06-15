from db.connection import get_conn
from datetime import datetime

# =================================================
# TERM SPLIT (SINGLE SOURCE OF TRUTH)
# =================================================
def TERM_SPLIT():
    return {1: 0.5, 2: 0.3, 3: 0.2}

# =================================================
# TERM BREAKDOWN (FOR UI DISPLAY)
# =================================================
def term_breakdown(amount):
    return {term: round(amount * pct, 2) for term, pct in TERM_SPLIT().items()}

# =================================================
# FEES STRUCTURE (COMPONENTS)
# =================================================
def add_fee_component(school_id, student_type, component, amount, year):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT id FROM FeesStructure
            WHERE school_id=? AND student_type=? AND component=? AND year=?
        """, (school_id, student_type, component, year))
        existing = cur.fetchone()

        if existing:
            cur.execute("""
                UPDATE FeesStructure
                SET amount=?
                WHERE id=?
            """, (amount, existing[0]))
            status = "updated"
        else:
            cur.execute("""
                INSERT INTO FeesStructure (school_id, student_type, component, amount, year)
                VALUES (?, ?, ?, ?, ?)
            """, (school_id, student_type, component, amount, year))
            status = "inserted"

        conn.commit()
        return status
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def update_fee_component(fee_id, component, amount, student_type):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            UPDATE FeesStructure
            SET component=?, amount=?
            WHERE id=? AND student_type=?
        """, (component, amount, fee_id, student_type))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def delete_fee_component(fee_id):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM FeesStructure WHERE id=?", (fee_id,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def list_fee_components(school_id, student_type, year):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT id, component, amount
            FROM FeesStructure
            WHERE school_id=? AND student_type=? AND year=?
            ORDER BY id
        """, (school_id, student_type, year))
        rows = cur.fetchall()
        return [{"id": r[0], "component": r[1], "amount": r[2]} for r in rows]
    finally:
        conn.close()

def total_fees(school_id, student_type, year):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM FeesStructure
            WHERE school_id=? AND student_type=? AND year=?
        """, (school_id, student_type, year))
        total = cur.fetchone()[0]
        return total
    finally:
        conn.close()


def effective_total_fees(school_id, student_type, year):
    """Return fees total for the requested year, or fallback to the most recent defined year."""
    total = total_fees(school_id, student_type, year)
    if total > 0:
        return total

    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT year, COALESCE(SUM(amount), 0) AS total
            FROM FeesStructure
            WHERE school_id=? AND student_type=? AND year < ?
            GROUP BY year
            ORDER BY year DESC
            LIMIT 1
        """, (school_id, student_type, year))
        row = cur.fetchone()
        return row[1] if row and row[1] > 0 else 0
    finally:
        conn.close()

# =================================================
# TERM FEE CREATION HELPERS
# =================================================

def initialize_term_fees_for_student_record(cur, school_id, admission_no, student_type, year, term):
    total = effective_total_fees(school_id, student_type, year)
    if total <= 0:
        raise ValueError(f"Fees structure not defined for year {year} or any prior year.")

    amount = round(total * TERM_SPLIT()[term], 2)
    cur.execute("""
        INSERT INTO TermFees
        (admission_no, school_id, year, term,
         amount_due, amount_paid, balance)
        VALUES (?, ?, ?, ?, ?, 0, ?)
    """, (admission_no, school_id, year, term, amount, amount))


def initialize_next_term_fees_for_school(school_id, year, term):
    next_year = year if term < 3 else year + 1
    next_term = term + 1 if term < 3 else 1

    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT admission_no, student_type
            FROM Students
            WHERE school_id=? AND status NOT IN ('Completed','Graduated','Inactive')
        """, (school_id,))

        students = cur.fetchall()
        for admission_no, student_type in students:
            cur.execute("""
                SELECT COUNT(*)
                FROM TermFees
                WHERE admission_no=? AND school_id=? AND year=? AND term=?
            """, (admission_no, school_id, next_year, next_term))
            if cur.fetchone()[0] > 0:
                continue

            total = effective_total_fees(school_id, student_type, next_year)
            if total <= 0:
                continue

            initialize_term_fees_for_student_record(cur, school_id, admission_no, student_type, next_year, next_term)

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

# =================================================
# APPLY TO OTHER TYPE
# =================================================
def apply_to_other_type(school_id, component, year, source_type):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT amount FROM FeesStructure
            WHERE school_id=? AND student_type=? AND component=? AND year=?
        """, (school_id, source_type, component, year))
        amt = cur.fetchone()
        if not amt:
            return None
        amt = amt[0]

        target_type = "Day" if source_type == "Boarding" else "Boarding"

        cur.execute("""
            SELECT id FROM FeesStructure
            WHERE school_id=? AND student_type=? AND component=? AND year=?
        """, (school_id, target_type, component, year))
        existing = cur.fetchone()

        if existing:
            cur.execute("UPDATE FeesStructure SET amount=? WHERE id=?", (amt, existing[0]))
            status = "updated"
        else:
            cur.execute("""
                INSERT INTO FeesStructure (school_id, student_type, component, amount, year)
                VALUES (?, ?, ?, ?, ?)
            """, (school_id, target_type, component, amt, year))
            status = "inserted"

        conn.commit()
        return status
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# =================================================
# TERM FEES INITIALIZATION
# =================================================
def initialize_term_fees_for_student(school_id, admission_no, year, student_type):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT COUNT(*)
            FROM TermFees
            WHERE admission_no=? AND school_id=? AND year=?
        """, (admission_no, school_id, year))
        if cur.fetchone()[0] > 0:
            return

        total = effective_total_fees(school_id, student_type, year)
        if total <= 0:
            raise ValueError("Fees structure not defined for this year or any prior year.")

        for term, pct in TERM_SPLIT().items():
            amount = round(total * pct, 2)
            cur.execute("""
                INSERT INTO TermFees
                (admission_no, school_id, year, term,
                 amount_due, amount_paid, balance)
                VALUES (?, ?, ?, ?, ?, 0, ?)
            """, (admission_no, school_id, year, term, amount, amount))

        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# =================================================
# TERM FEES QUERIES
# =================================================
def get_term_fees(school_id, admission_no, year, term):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT amount_due, amount_paid, balance
            FROM TermFees
            WHERE admission_no=? AND school_id=? AND year=? AND term=?
        """, (admission_no, school_id, year, term))
        row = cur.fetchone()
        if not row:
            raise ValueError("Term fees not found.")
        return {"amount_due": row[0], "amount_paid": row[1], "balance": row[2]}
    finally:
        conn.close()

def get_student_balance(school_id, admission_no, year):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT COALESCE(SUM(balance), 0)
            FROM TermFees
            WHERE admission_no=? AND school_id=? AND year=?
        """, (admission_no, school_id, year))
        balance = cur.fetchone()[0]
        return balance
    finally:
        conn.close()

# =================================================
# PAYMENTS
# =================================================
def record_payment(school_id, admission_no, year, term, method, amount, reference=None):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT admission_no, student_type
            FROM Students
            WHERE admission_no=? AND school_id=? AND status='Active'
        """, (admission_no, school_id))
        student = cur.fetchone()
        if not student:
            raise ValueError("Student not found or inactive.")

        student_type = student[1]

        tf = get_term_fees(school_id, admission_no, year, term)
        if amount <= 0:
            raise ValueError("Payment amount must be greater than zero.")
        if amount > tf["balance"]:
            raise ValueError("Payment exceeds outstanding balance.")

        cur.execute("""
            INSERT INTO Payments
            (admission_no, school_id, method, reference,
             amount, year, term)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (admission_no, school_id, method, reference, amount, year, term))

        new_paid = round(tf["amount_paid"] + amount, 2)
        new_balance = round(tf["amount_due"] - new_paid, 2)

        cur.execute("""
            UPDATE TermFees
            SET amount_paid=?, balance=?
            WHERE admission_no=? AND school_id=? AND year=? AND term=?
        """, (new_paid, new_balance, admission_no, school_id, year, term))

        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()
