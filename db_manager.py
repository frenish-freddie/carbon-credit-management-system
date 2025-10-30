import sqlite3
from typing import List, Tuple, Optional

DB_NAME = "base.db"

def init_db():
    """Create tables and seed default accounts & settings if missing."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    # users table: role can be 'admin'|'manager'|'user'
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        total_credits REAL NOT NULL DEFAULT 0,
        credits_used REAL NOT NULL DEFAULT 0
    )
    """)

    # trade_requests: buyer requests to buy from seller OR user selling to market (seller can be 'market')
    cur.execute("""
    CREATE TABLE IF NOT EXISTS trade_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        requester TEXT NOT NULL,      -- who initiated
        counterparty TEXT,            -- other party (could be 'market' or a username)
        amount REAL NOT NULL,
        type TEXT NOT NULL,           -- 'buy' or 'sell'
        status TEXT NOT NULL DEFAULT 'pending', -- pending, approved, rejected
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # settings: store carbon_rate and other key-values
    cur.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    )
    """)

    conn.commit()

    # Seed defaults if not present
    # Carbon rate (INR per kg)
    cur.execute("SELECT value FROM settings WHERE key = 'carbon_rate'")
    if not cur.fetchone():
        cur.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("carbon_rate", "5.0"))

    # Default admin / manager / user accounts (only if missing)
    def ensure_user(u, p, role, total=0.0, used=0.0):
        cur.execute("SELECT username FROM users WHERE username = ?", (u,))
        if not cur.fetchone():
            cur.execute(
                "INSERT INTO users (username,password,role,total_credits,credits_used) VALUES (?,?,?,?,?)",
                (u, p, role, float(total), float(used))
            )

    ensure_user("admin", "admin123", "admin", 0.0, 0.0)
    ensure_user("manager1", "mgr123", "manager", 0.0, 0.0)
    ensure_user("user1", "user123", "user", 100.0, 0.0)  # sample user with some credits

    conn.commit()
    conn.close()


# --- user operations ---
def add_user_db(username: str, password: str, role: str = "user", total_credits: float = 0.0) -> bool:
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (username,password,role,total_credits,credits_used) VALUES (?,?,?,?,0)",
            (username, password, role, float(total_credits))
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def remove_user_db(username: str) -> bool:
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    changed = cur.rowcount
    conn.commit()
    conn.close()
    return changed > 0

def load_user_db(username: str) -> Optional[Tuple]:
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT username,password,role,total_credits,credits_used FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    return row

def load_all_users_db() -> List[Tuple]:
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT username,role,total_credits,credits_used FROM users")
    rows = cur.fetchall()
    conn.close()
    return rows

def update_user_db(username: str, total_credits: float, credits_used: float):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        UPDATE users
        SET total_credits = ?, credits_used = ?
        WHERE username = ?
    """, (float(total_credits), float(credits_used), username))
    conn.commit()
    conn.close()


# --- settings ---
def get_setting(key: str) -> Optional[str]:
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT value FROM settings WHERE key = ?", (key,))
    r = cur.fetchone()
    conn.close()
    return r[0] if r else None

def set_setting(key: str, value: str):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
    conn.commit()
    conn.close()


# --- trades ---
def create_trade_request(requester: str, counterparty: Optional[str], amount: float, trade_type: str) -> int:
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO trade_requests (requester, counterparty, amount, type)
        VALUES (?, ?, ?, ?)
    """, (requester, counterparty, float(amount), trade_type))
    conn.commit()
    rowid = cur.lastrowid
    conn.close()
    return rowid

def load_trade_requests(status_filter: Optional[str] = None) -> List[Tuple]:
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    if status_filter:
        cur.execute("SELECT id,requester,counterparty,amount,type,status,created_at FROM trade_requests WHERE status = ? ORDER BY created_at DESC", (status_filter,))
    else:
        cur.execute("SELECT id,requester,counterparty,amount,type,status,created_at FROM trade_requests ORDER BY created_at DESC")
    rows = cur.fetchall()
    conn.close()
    return rows

def load_trade_by_id(trade_id: int) -> Optional[Tuple]:
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT id,requester,counterparty,amount,type,status FROM trade_requests WHERE id = ?", (trade_id,))
    r = cur.fetchone()
    conn.close()
    return r

def update_trade_status(trade_id: int, new_status: str):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("UPDATE trade_requests SET status = ? WHERE id = ?", (new_status, trade_id))
    conn.commit()
    conn.close()
