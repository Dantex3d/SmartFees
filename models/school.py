import os
import shutil
from db.connection import get_conn

# -----------------------------
# ASSETS PATHS (CENTRALIZED)
# -----------------------------
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
LOGO_DIR = os.path.join(ASSETS_DIR, "logos")

os.makedirs(LOGO_DIR, exist_ok=True)  # auto-create folders


# -----------------------------
# INTERNAL HELPER
# -----------------------------
def _save_logo(source_path):
    if not source_path:
        return None

    target_dir = LOGO_DIR
    os.makedirs(target_dir, exist_ok=True)

    filename = os.path.basename(source_path)
    target_path = os.path.join(target_dir, filename)

    try:
        # If same file → just return it
        if os.path.abspath(source_path) == os.path.abspath(target_path):
            return target_path

        # If file exists → replace it
        if os.path.exists(target_path):
            os.remove(target_path)

        shutil.copy2(source_path, target_path)

    except Exception as e:
        print("Logo save error:", e)
        raise

    return target_path


# -----------------------------
# SCHOOL CRUD
# -----------------------------
def create_school(name, phone, address, email, logo_path=None):
    """
    Create a new school record.
    Logo is copied into assets/logos and renamed.
    """
    saved_logo = _save_logo(logo_path)

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO Schools (name, phone, address, email, logo_path)
        VALUES (?, ?, ?, ?, ?)
    """, (
        name,
        phone,
        address,
        email,
        saved_logo
    ))
    conn.commit()
    sid = cur.lastrowid
    conn.close()
    return sid


def get_school(school_id):
    """
    Fetch a single school.
    Always returns logo path if exists.
    """
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM Schools WHERE id=?", (school_id,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return None

    school = dict(row)

    # Validate logo path
    logo = school.get("logo_path")
    if logo and not os.path.exists(logo):
        school["logo_path"] = None

    return school


def update_school(school_id, **fields):
    """
    Update school details dynamically.
    Handles logo replacement safely.
    """
    if not fields:
        return

    if "logo_path" in fields:
        fields["logo_path"] = _save_logo(fields["logo_path"])

    conn = get_conn()
    cur = conn.cursor()
    cols = ", ".join([f"{k}=?" for k in fields.keys()])
    cur.execute(
        f"UPDATE Schools SET {cols} WHERE id=?",
        (*fields.values(), school_id)
    )
    conn.commit()
    conn.close()


def delete_school(school_id):
    """
    Delete school record.
    (Logo file intentionally retained for safety)
    """
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM Schools WHERE id=?", (school_id,))
    conn.commit()
    conn.close()


def list_schools():
    """
    List all schools.
    """
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM Schools ORDER BY created_at DESC")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]
