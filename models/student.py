# models/student.py
import sqlite3
from tkinter import messagebox
from db.connection import get_conn
from datetime import datetime
from models.classes import get_next_class


# -------------------------------------------------
# REGISTER STUDENT
# -------------------------------------------------
def register_student(
    school_id,
    admission_no,
    name,
    gender,
    class_id,
    student_type
):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO Students (
            admission_no,
            school_id,
            name,
            gender,
            class_id,
            student_type
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        admission_no,
        school_id,
        name,
        gender,          # 'M' or 'F'
        class_id,        # INTEGER
        student_type     # 'Day' or 'Boarding'
    ))

    conn.commit()
    conn.close()


# -------------------------------------------------
# GET SINGLE STUDENT
# -------------------------------------------------
def get_student(adm_no, school_id):
    conn = get_conn()
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    cur = conn.cursor()

    cur.execute("""
        SELECT s.admission_no, s.name, s.class_id, s.student_type, c.name AS class_name
        FROM Students s
        JOIN Classes c ON s.class_id = c.id
        WHERE s.admission_no=? AND s.school_id=? AND s.status='Active'
    """, (adm_no, school_id))

    student = cur.fetchone()
    conn.close()
    return student
# -------------------------------------------------
# LIST STUDENTS (BY SCHOOL)
# -------------------------------------------------
def list_students(school_id):
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("""
        SELECT s.*, c.name AS class_name
        FROM Students s
        JOIN Classes c ON s.class_id = c.id
        WHERE s.school_id=?
        ORDER BY c.level, s.admission_no
    """, (school_id,))

    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# -------------------------------------------------
# LIST STUDENTS BY CLASS
# -------------------------------------------------
def list_students_by_class(school_id, class_id):
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("""
        SELECT *
        FROM Students
        WHERE school_id=? AND class_id=? AND status='Active'
        ORDER BY admission_no
    """, (school_id, class_id))

    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# -------------------------------------------------
# UPDATE STUDENT
# -------------------------------------------------
def update_student(admission_no, school_id, **fields):
    if not fields:
        return

    conn = get_conn()
    cur = conn.cursor()

    cols = ", ".join([f"{k}=?" for k in fields.keys()])
    values = list(fields.values())

    cur.execute(f"""
        UPDATE Students
        SET {cols}
        WHERE admission_no=? AND school_id=?
    """, (*values, admission_no, school_id))

    conn.commit()
    conn.close()


# -------------------------------------------------
# DELETE STUDENT
# -------------------------------------------------
def delete_student(admission_no, school_id):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        DELETE FROM Students
        WHERE admission_no=? AND school_id=?
    """, (admission_no, school_id))

    conn.commit()
    conn.close()


# -------------------------------------------------
# YEARLY PROMOTION (DB-DRIVEN)
# -------------------------------------------------
def yearly_update(school_id):
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        SELECT admission_no, class_id
        FROM Students
        WHERE school_id=? AND status='Active'
    """, (school_id,))

    students = cur.fetchall()

    for adm_no, class_id in students:
        next_class_id = get_next_class(class_id)

        if next_class_id:
            cur.execute("""
                UPDATE Students
                SET class_id=?
                WHERE admission_no=? AND school_id=?
            """, (next_class_id, adm_no, school_id))
        else:
            # No next class → completed
            cur.execute("""
                UPDATE Students
                SET status='Completed', exit_date=?
                WHERE admission_no=? AND school_id=?
            """, (today, adm_no, school_id))

    conn.commit()
    conn.close()


# -------------------------------------------------
# NEXT ADMISSION NUMBER
# -------------------------------------------------
def get_next_admission_no(school_id):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        SELECT MAX(admission_no)
        FROM Students
        WHERE school_id=?
    """, (school_id,))

    max_adm = cur.fetchone()[0]
    conn.close()

    if max_adm and max_adm.isdigit():
        return str(int(max_adm) + 1).zfill(3)

    return "001"
from db.connection import get_conn

def yearly_update(school_id):
    conn = get_conn()
    cur = conn.cursor()

    # Get max level offered by the school
    cur.execute("SELECT MAX(level) FROM Classes WHERE school_id=?", (school_id,))
    max_level = cur.fetchone()[0]

    # Promote each student
    cur.execute("SELECT id, class_level FROM Students WHERE school_id=?", (school_id,))
    students = cur.fetchall()

    for sid, level in students:
        if level < max_level:
            next_level = level + 1

            # Ensure next class exists
            cur.execute("SELECT id FROM Classes WHERE school_id=? AND level=?", (school_id, next_level))
            row = cur.fetchone()
            if not row:
                # Create next class automatically
                cur.execute("INSERT INTO Classes (school_id, name, level, active) VALUES (?, ?, ?, 1)",
                            (school_id, f"Grade {next_level}", next_level))
                next_class_id = cur.lastrowid
            else:
                next_class_id = row[0]

            # Update student to next level/class
            cur.execute("UPDATE Students SET class_level=?, class_id=? WHERE id=?",
                        (next_level, next_class_id, sid))
        else:
            # Last class reached → mark completed
            cur.execute("UPDATE Students SET status='Completed' WHERE id=?", (sid,))

    conn.commit()
    conn.close()



def get_promotion_logs(school_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, action, timestamp
        FROM promotion_log
        WHERE school_id=?
        ORDER BY timestamp DESC
    """, (school_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def revoke_last_promotion(school_id):
    conn = get_conn()
    cur = conn.cursor()

    # Find last promotion
    cur.execute("""
        SELECT id FROM promotion_log
        WHERE school_id=?
        ORDER BY timestamp DESC LIMIT 1
    """, (school_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        raise ValueError("No promotion found to revoke.")

    # Roll back students one class level
    cur.execute("""
        UPDATE Students
        SET class_level = class_level - 1
        WHERE school_id=? AND status!='Graduated'
    """, (school_id,))

    # Delete the log entry
    cur.execute("DELETE FROM promotion_log WHERE id=?", (row[0],))

    conn.commit()
    conn.close()
def deactivate_student(admission_no, school_id):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        UPDATE Students
        SET status='Inactive'
        WHERE admission_no=? AND school_id=?
    """, (admission_no, school_id))

    conn.commit()
    conn.close()  
    
def revoke_promotions(self):
    try:
        revoke_last_promotion(self.school_id)
        messagebox.showinfo("Success", "✅ Last promotion revoked successfully.")
    except Exception as e:
        messagebox.showerror("Error", str(e))
        
def revoke_yearly_update(self):
    try:
        revoke_last_promotion(self.school_id)
        messagebox.showinfo("Success", "✅ Last yearly promotion revoked successfully.")
    except Exception as e:
        messagebox.showerror("Error", str(e))        
      
