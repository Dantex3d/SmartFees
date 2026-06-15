from db.connection import get_conn


# -------------------------------------------------
# ADD NEW CLASS
# -------------------------------------------------
def add_class(school_id, name, level):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO Classes (school_id, name, level)
        VALUES (?, ?, ?)
    """, (school_id, name, level))

    conn.commit()
    conn.close()


# -------------------------------------------------
# LIST CLASSES (FULL DETAILS)
# Used for tables / management screens
# -------------------------------------------------
def list_classes(school_id):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, name, level
        FROM Classes
        WHERE school_id=?
        ORDER BY level
    """, (school_id,))

    rows = cur.fetchall()
    conn.close()

    return [
        {
            "id": r[0],
            "name": r[1],
            "level": r[2]
        }
        for r in rows
    ]


# -------------------------------------------------
# GET CLASSES FOR DROPDOWN
# Used in Student Registration
# -------------------------------------------------
def get_classes_for_dropdown(school_id):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, name
        FROM Classes
        WHERE school_id=?
        ORDER BY level
    """, (school_id,))

    rows = cur.fetchall()
    conn.close()

    return rows   # [(1, "Grade 1"), (2, "Grade 2")]


# -------------------------------------------------
# GET CLASS BY ID
# -------------------------------------------------
def get_class(class_id):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, school_id, name, level
        FROM Classes
        WHERE id=?
    """, (class_id,))

    row = cur.fetchone()
    conn.close()

    if not row:
        return None

    return {
        "id": row[0],
        "school_id": row[1],
        "name": row[2],
        "level": row[3]
    }


# -------------------------------------------------
# SAFE DELETE CLASS
# Prevents deleting class with students
# -------------------------------------------------
def delete_class(class_id):
    conn = get_conn()
    cur = conn.cursor()

    # check if class is in use
    cur.execute("""
        SELECT COUNT(*)
        FROM Students
        WHERE class_id=?
    """, (class_id,))

    count = cur.fetchone()[0]

    if count > 0:
        conn.close()
        return False  # cannot delete

    cur.execute("DELETE FROM Classes WHERE id=?", (class_id,))
    conn.commit()
    conn.close()
    return True


# -------------------------------------------------
# GET NEXT CLASS (PROMOTION READY)
# -------------------------------------------------
def get_next_class(class_id):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        SELECT school_id, level
        FROM Classes
        WHERE id=?
    """, (class_id,))

    row = cur.fetchone()
    if not row:
        conn.close()
        return None

    school_id, level = row

    cur.execute("""
        SELECT id
        FROM Classes
        WHERE school_id=? AND level=?
    """, (school_id, level + 1))

    next_row = cur.fetchone()
    conn.close()

    return next_row[0] if next_row else None
