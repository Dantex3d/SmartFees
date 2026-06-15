
from db.connection import get_conn


# =====================================================
# CLASS FINANCIAL REPORT
# =====================================================
def get_class_financial_report(school_id, class_id, year):
    conn = get_conn()
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    cur = conn.cursor()

    # -------------------------------------------------
    # CLASS INFO
    # -------------------------------------------------
    cur.execute("""
        SELECT id, name
        FROM Classes
        WHERE id=? AND school_id=?
    """, (class_id, school_id))

    class_info = cur.fetchone()

    if not class_info:
        conn.close()
        raise ValueError("Class not found.")

    # -------------------------------------------------
    # STUDENTS
    # -------------------------------------------------
    cur.execute("""
        SELECT
            s.admission_no,
            s.name,
            s.student_type,
            COALESCE(SUM(tf.amount_due), 0) AS total_due,
            COALESCE(SUM(tf.amount_paid), 0) AS total_paid,
            COALESCE(SUM(tf.balance), 0) AS balance
        FROM Students s
        LEFT JOIN TermFees tf
            ON s.admission_no = tf.admission_no
            AND tf.year=?
        WHERE s.school_id=?
            AND s.class_id=?
        GROUP BY s.admission_no
        ORDER BY s.name
    """, (year, school_id, class_id))

    students = cur.fetchall()

    # -------------------------------------------------
    # TOTALS
    # -------------------------------------------------
    total_students = len(students)
    total_due = sum(float(s["total_due"] or 0) for s in students)
    total_paid = sum(float(s["total_paid"] or 0) for s in students)
    total_balance = sum(float(s["balance"] or 0) for s in students)

    progress = 0
    if total_due > 0:
        progress = round((total_paid / total_due) * 100, 2)

    conn.close()

    return {
        "class": class_info,
        "students": students,
        "summary": {
            "total_students": total_students,
            "total_due": total_due,
            "total_paid": total_paid,
            "total_balance": total_balance,
            "progress": progress
        }
    }


