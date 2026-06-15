from db.connection import get_conn
from utils.auth import hash_password, verify_password

def create_user(school_id, username, password, role="Admin", status="Active"):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO Users (school_id, username, password_hash, role, status)
        VALUES (?, ?, ?, ?, ?)
    """, (school_id, username, hash_password(password), role, status))
    conn.commit()
    conn.close()

def authenticate(username, password):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM Users WHERE username=? AND status='Active'", (username,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    if verify_password(password, row["password_hash"]):
        return {
            "id": row["id"],
            "school_id": row["school_id"],
            "username": row["username"],
            "role": row["role"],
            "status": row["status"]
        }
    return None

def update_user(user_id, **fields):
    if not fields:
        return
    conn = get_conn()
    cur = conn.cursor()
    cols = ", ".join([f"{k}=?" for k in fields.keys()])
    cur.execute(f"UPDATE Users SET {cols} WHERE id=?", (*fields.values(), user_id))
    conn.commit()
    conn.close()

def delete_user(user_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM Users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()

def list_users(school_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, username, role, status FROM Users WHERE school_id=?", (school_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def set_password(user_id, new_password):
    """Update a user's password with bcrypt hashing."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE Users SET password_hash=? WHERE id=?", (hash_password(new_password), user_id))
    conn.commit()
    conn.close()
def get_user(user_id):   
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM Users WHERE id=?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None