from db.connection import get_conn

def add_account(school_id, bank, account_name, account_number):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO SchoolAccounts (school_id, bank, account_name, account_number)
        VALUES (?, ?, ?, ?)
    """, (school_id, bank, account_name, account_number))
    conn.commit()
    conn.close()

def list_accounts(school_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM SchoolAccounts WHERE school_id=?", (school_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def update_account(account_id, **fields):
    if not fields:
        return
    conn = get_conn()
    cur = conn.cursor()
    cols = ", ".join([f"{k}=?" for k in fields.keys()])
    cur.execute(f"UPDATE SchoolAccounts SET {cols} WHERE id=?", (*fields.values(), account_id))
    conn.commit()
    conn.close()

def delete_account(account_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM SchoolAccounts WHERE id=?", (account_id,))
    conn.commit()
    conn.close()
def get_account_details(account_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM SchoolAccounts WHERE id=?", (account_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None