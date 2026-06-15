PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Schools (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT,
    address TEXT,
    email TEXT,
    logo_path TEXT,
    background_path TEXT,
    header_text TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS Users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_id INTEGER NOT NULL,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT CHECK(role IN ('Admin','Bursar')) NOT NULL,
    status TEXT DEFAULT 'Active',
    created_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY(school_id) REFERENCES Schools(id)
);
CREATE TABLE IF NOT EXISTS Students (
    admission_no TEXT PRIMARY KEY,
    school_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    class_id INTEGER NOT NULL,
    gender TEXT CHECK(gender IN ('M','F')) NOT NULL,
    status TEXT DEFAULT 'Active',
    exit_date TEXT,
    student_type TEXT CHECK(student_type IN ('Day','Boarding')) NOT NULL,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY(school_id) REFERENCES Schools(id),
    FOREIGN KEY(class_id) REFERENCES Classes(id)
);


CREATE TABLE IF NOT EXISTS FeesStructure (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_id INTEGER NOT NULL,
    component TEXT NOT NULL,
    amount REAL NOT NULL,
    year INTEGER NOT NULL,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY(school_id) REFERENCES Schools(id)
);

CREATE TABLE IF NOT EXISTS TermFees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    admission_no TEXT NOT NULL,
    school_id INTEGER NOT NULL,
    year INTEGER NOT NULL,
    term INTEGER CHECK(term IN (1,2,3)) NOT NULL,
    amount_due REAL NOT NULL,
    amount_paid REAL DEFAULT 0,
    balance REAL NOT NULL,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY(admission_no) REFERENCES Students(admission_no),
    FOREIGN KEY(school_id) REFERENCES Schools(id)
);

CREATE TABLE IF NOT EXISTS Payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    admission_no TEXT NOT NULL,
    school_id INTEGER NOT NULL,
    method TEXT CHECK(method IN ('Cash','Bank','MPesa')) NOT NULL,
    reference TEXT,
    amount REAL NOT NULL,
    served_by TEXT,
    receipt_no TEXT UNIQUE NOT NULL,
    date TEXT DEFAULT (datetime('now','localtime')),
    year INTEGER NOT NULL,
    term INTEGER CHECK(term IN (1,2,3)) NOT NULL,
    FOREIGN KEY(admission_no) REFERENCES Students(admission_no),
    FOREIGN KEY(school_id) REFERENCES Schools(id)
);

CREATE TABLE IF NOT EXISTS SchoolAccounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_id INTEGER NOT NULL,
    bank TEXT NOT NULL,
    account_name TEXT NOT NULL,
    account_number TEXT NOT NULL,
    FOREIGN KEY(school_id) REFERENCES Schools(id)
);

-- NEW: Academic Term Calendar
CREATE TABLE IF NOT EXISTS Terms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_id INTEGER NOT NULL,
    year INTEGER NOT NULL,
    term INTEGER CHECK(term IN (1,2,3)) NOT NULL,
    open_date TEXT NOT NULL,
    close_date TEXT NOT NULL,
    FOREIGN KEY(school_id) REFERENCES Schools(id)
);

-- NEW: School Status (tracks last closed term/year to prevent reversal)
CREATE TABLE IF NOT EXISTS SchoolStatus (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_id INTEGER NOT NULL UNIQUE,
    last_closed_year INTEGER NOT NULL,
    last_closed_term INTEGER CHECK(last_closed_term IN (1,2,3)) NOT NULL,
    updated_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY(school_id) REFERENCES Schools(id)
);
CREATE TABLE IF NOT EXISTS Classes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_id INTEGER NOT NULL,
    name TEXT NOT NULL,       -- e.g., "Grade 1", "Grade 2", ... "Grade 8"
    level INTEGER NOT NULL,   -- numeric order for promotion
    created_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY(school_id) REFERENCES Schools(id)
);
CREATE TABLE IF NOT EXISTS promotion_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_id INTEGER NOT NULL,
    action TEXT NOT NULL,
    timestamp TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);



