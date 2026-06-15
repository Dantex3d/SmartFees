# db/init_db.py
import os
from db.connection import get_conn
from config import DB_PATH

def init_db():
    if not os.path.exists(DB_PATH):
        open(DB_PATH, "w").close()
    conn = get_conn()
    cur = conn.cursor()
    with open(os.path.join(os.path.dirname(__file__), "schema.sql"), "r") as f:
        cur.executescript(f.read())
    conn.commit()
    conn.close()
    print("Database initialized.")

if __name__ == "__main__":
    init_db()
