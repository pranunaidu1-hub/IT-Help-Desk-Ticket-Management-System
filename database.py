"""SQLite data layer for the IT Help Desk application."""
import hashlib
import os
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "helpdesk.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 180_000)
    return salt.hex() + "$" + digest.hex()


def verify_password(password, stored):
    try:
        salt_hex, _ = stored.split("$", 1)
        return hash_password(password, bytes.fromhex(salt_hex)) == stored
    except (ValueError, TypeError):
        return False


def initialize_database():
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('admin', 'employee')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                priority TEXT NOT NULL CHECK(priority IN ('Low','Medium','High')),
                status TEXT NOT NULL DEFAULT 'Open'
                    CHECK(status IN ('Open','In Progress','Resolved','Closed')),
                created_by INTEGER NOT NULL,
                assigned_to TEXT DEFAULT '',
                resolution TEXT DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(created_by) REFERENCES users(id)
            );
        """)
        admin = conn.execute("SELECT id FROM users WHERE username='admin'").fetchone()
        if not admin:
            conn.execute(
                "INSERT INTO users(username, full_name, password_hash, role) VALUES(?,?,?,?)",
                ("admin", "System Administrator", hash_password("Admin@12345"), "admin")
            )


def register_user(username, full_name, password):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO users(username, full_name, password_hash, role) VALUES(?,?,?,?)",
            (username.strip(), full_name.strip(), hash_password(password), "employee")
        )


def authenticate(username, password):
    with get_connection() as conn:
        user = conn.execute("SELECT * FROM users WHERE username=?",
                            (username.strip(),)).fetchone()
    if user and verify_password(password, user["password_hash"]):
        return dict(user)
    return None


def create_ticket(title, description, category, priority, user_id):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO tickets(title, description, category, priority, created_by)
               VALUES(?,?,?,?,?)""",
            (title.strip(), description.strip(), category, priority, user_id)
        )


def list_tickets(user):
    sql = """SELECT t.*, u.full_name AS requester
             FROM tickets t JOIN users u ON u.id=t.created_by"""
    params = ()
    if user["role"] != "admin":
        sql += " WHERE t.created_by=?"
        params = (user["id"],)
    sql += " ORDER BY t.created_at DESC"
    with get_connection() as conn:
        return conn.execute(sql, params).fetchall()


def update_ticket(ticket_id, status, priority, assigned_to, resolution):
    with get_connection() as conn:
        conn.execute(
            """UPDATE tickets SET status=?, priority=?, assigned_to=?,
               resolution=?, updated_at=CURRENT_TIMESTAMP WHERE id=?""",
            (status, priority, assigned_to.strip(), resolution.strip(), ticket_id)
        )


def delete_ticket(ticket_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM tickets WHERE id=?", (ticket_id,))


def ticket_counts(user):
    where = "" if user["role"] == "admin" else " WHERE created_by=?"
    params = () if user["role"] == "admin" else (user["id"],)
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT status, COUNT(*) AS total FROM tickets" + where + " GROUP BY status",
            params
        ).fetchall()
    counts = {"Open": 0, "In Progress": 0, "Resolved": 0, "Closed": 0}
    counts.update({row["status"]: row["total"] for row in rows})
    return counts
