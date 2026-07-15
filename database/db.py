import os
import sqlite3

from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "expense_tracker.db")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS categories (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS expenses (
    id           INTEGER PRIMARY KEY,
    user_id      INTEGER NOT NULL,
    category_id  INTEGER NOT NULL,
    amount       REAL NOT NULL CHECK (amount > 0),
    description  TEXT,
    expense_date DATE NOT NULL DEFAULT CURRENT_DATE,
    created_at   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)     REFERENCES users(id)      ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT
);
"""

DEFAULT_CATEGORIES = ["Bills", "Food", "Transport", "Health", "Entertainment", "Shopping", "Other"]

DEMO_USER = {"name": "Demo User", "email": "demo@spendly.app", "password": "demo1234"}

DEMO_EXPENSES = [
    # (category_name, amount, description, expense_date)
    ("Bills", 4500.0, "Electricity bill", "2026-07-02"),
    ("Food", 3200.0, "Groceries", "2026-07-05"),
    ("Health", 2050.0, "Pharmacy", "2026-07-08"),
    ("Transport", 1800.0, "Fuel", "2026-07-10"),
    ("Food", 650.0, "Dinner out", "2026-07-12"),
]


def get_db(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path=DB_PATH):
    conn = get_db(db_path)
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    conn.close()


def seed_db(db_path=DB_PATH):
    conn = get_db(db_path)

    conn.executemany(
        "INSERT OR IGNORE INTO categories (name) VALUES (?)",
        [(c,) for c in DEFAULT_CATEGORIES],
    )
    conn.execute(
        "INSERT OR IGNORE INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        (DEMO_USER["name"], DEMO_USER["email"], generate_password_hash(DEMO_USER["password"])),
    )
    conn.commit()

    user = conn.execute("SELECT id FROM users WHERE email = ?", (DEMO_USER["email"],)).fetchone()
    already_has_expenses = conn.execute(
        "SELECT COUNT(*) AS n FROM expenses WHERE user_id = ?", (user["id"],)
    ).fetchone()["n"]

    if not already_has_expenses:
        for cat_name, amount, description, expense_date in DEMO_EXPENSES:
            category = conn.execute("SELECT id FROM categories WHERE name = ?", (cat_name,)).fetchone()
            conn.execute(
                "INSERT INTO expenses (user_id, category_id, amount, description, expense_date) "
                "VALUES (?, ?, ?, ?, ?)",
                (user["id"], category["id"], amount, description, expense_date),
            )
        conn.commit()

    conn.close()


if __name__ == "__main__":
    init_db()
    seed_db()
    print(f"Database initialized and seeded at {DB_PATH}")
