from db.connection import get_conn
from datetime import datetime
from models.fees import initialize_next_term_fees_for_school

def get_current_term(school_id, today=None):
    if not today:
        today = datetime.now().date()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT * FROM Terms
        WHERE school_id=? AND ? BETWEEN open_date AND close_date
    """, (school_id, today))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def get_term(school_id, year, term):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT * FROM Terms
        WHERE school_id=? AND year=? AND term=?
    """, (school_id, year, term))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def close_term(school_id, year, term, closing_date, next_open_date, next_close_date):
    conn = get_conn()
    cur = conn.cursor()

    # Prevent reversal
    cur.execute("SELECT last_closed_year, last_closed_term FROM SchoolStatus WHERE school_id=?", (school_id,))
    row = cur.fetchone()
    if row:
        last_year, last_term = row
        if (year < last_year) or (year == last_year and term < last_term):
            raise ValueError("Cannot close a past term again.")

    # Record closing date
    cur.execute("UPDATE Terms SET close_date=? WHERE school_id=? AND year=? AND term=?",
                (closing_date, school_id, year, term))

    # Insert next term dates
    cur.execute("INSERT INTO Terms (school_id, year, term, open_date, close_date) VALUES (?,?,?,?,?)",
                (school_id, year if term < 3 else year+1, term+1 if term < 3 else 1, next_open_date, next_close_date))

    # Create fee records for the next term for active students
    initialize_next_term_fees_for_school(school_id, year, term)

    # Update SchoolStatus
    cur.execute("""
        INSERT INTO SchoolStatus (school_id, last_closed_year, last_closed_term)
        VALUES (?, ?, ?)
        ON CONFLICT(school_id) DO UPDATE SET
            last_closed_year=excluded.last_closed_year,
            last_closed_term=excluded.last_closed_term,
            updated_at=datetime('now','localtime')
    """, (school_id, year, term))

    conn.commit()
    conn.close()

def update_term(school_id, year, term, new_open_date=None, new_close_date=None):
    conn = get_conn()
    cur = conn.cursor()

    if new_open_date:
        cur.execute("UPDATE Terms SET open_date=? WHERE school_id=? AND year=? AND term=?",
                    (new_open_date, school_id, year, term))
    if new_close_date:
        cur.execute("UPDATE Terms SET close_date=? WHERE school_id=? AND year=? AND term=?",
                    (new_close_date, school_id, year, term))

    conn.commit()
    conn.close()
