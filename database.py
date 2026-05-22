"""
database.py — SQLite setup and helper functions.

This file handles:
  - Creating the database file (expenses.db)
  - Creating the users and expenses tables
  - Simple query helpers used by app.py
"""
import sqlite3
from pathlib import Path

# Database file lives in the project root (same folder as app.py)
DB_PATH = Path(__file__).parent / "expenses.db"


def get_db():
    """
    Open a connection to SQLite.
    row_factory makes rows behave like dictionaries (row["column_name"]).
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Create tables if they do not exist yet.
    Run once when the app starts.
    """
    conn = get_db()
    cursor = conn.cursor()

    # Users table — one row per registered account
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Expenses table — each expense belongs to ONE user (user_id)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    conn.commit()
    conn.close()


def get_user_by_username(username):
    """Find a user by username (used during login/signup checks)."""
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    return user


def create_user(username, password_hash):
    """Insert a new user and return their new id."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        (username, password_hash),
    )
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return user_id


def get_user_by_id(user_id):
    """Load user info for the logged-in session."""
    conn = get_db()
    user = conn.execute(
        "SELECT id, username, created_at FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()
    return user
