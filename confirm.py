import sqlite3

def confirm_school_details(db_path="smartfees.db", school_id=None):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if school_id:
        cur.execute("SELECT * FROM Schools WHERE id=?", (school_id,))
    else:
        cur.execute("SELECT * FROM Schools")

    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("❌ No school details found in the system.")
    else:
        print("✅ School details saved successfully:")
        for row in rows:
            print(f"ID: {row['id']}, Name: {row['name']}, Phone: {row['phone']}, "
                  f"Address: {row['address']}, Email: {row['email']}, Header: {row['header_text']}")

# This makes the script run when you type `python confirm.py`
if __name__ == "__main__":
    confirm_school_details()
