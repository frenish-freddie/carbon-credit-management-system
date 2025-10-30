import sqlite3

DB_NAME = "base.db"

def get_connection():
    """Return a connection to the database."""
    return sqlite3.connect(DB_NAME)


def init_db():
    """Initialize database tables if they don't exist."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    # -------------------------- USERS TABLE
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            total_credits REAL NOT NULL,
            used_credits REAL DEFAULT 0
        )
    """)

    # ------------------ ADMINS TABLE
    cur.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL
        )
    """)

    # ------------------------- MANAGERS TABLE
    cur.execute("""
        CREATE TABLE IF NOT EXISTS managers (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL
        )
    """)

    # -------------------------TRADE REQUESTS TABLE
    cur.execute("""
        CREATE TABLE IF NOT EXISTS trade_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            buyer TEXT NOT NULL,
            seller TEXT NOT NULL,
            amount REAL NOT NULL,
            status TEXT DEFAULT 'pending'
        )
    """)

    # --------------------------SETTINGS TABLE (Carbon Rate)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            carbon_rate REAL
        )
    """)

    # -------------------------- ADD DEFAULT ADMIN (if not exists)
    
    cur.execute("SELECT * FROM admins WHERE username = ?", ("frenish",))
    if not cur.fetchone():
        cur.execute("INSERT INTO admins (username, password) VALUES (?, ?)", ("frenish", "hello123"))
        print("✅ Default admin 'frenish' added successfully.")

    conn.commit()
    conn.close()
#--------------------------------The end----------------------------------------------------