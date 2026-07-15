import sqlite3

import pytest

from database.db import DEFAULT_CATEGORIES, DEMO_USER, get_db, init_db, seed_db


@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "test.db")


def test_init_db_creates_tables(db_path):
    init_db(db_path)
    conn = get_db(db_path)
    tables = {
        row["name"]
        for row in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
    }
    conn.close()
    assert {"users", "categories", "expenses"} <= tables


def test_init_db_is_idempotent(db_path):
    init_db(db_path)
    init_db(db_path)


def test_get_db_enables_foreign_keys(db_path):
    conn = get_db(db_path)
    enabled = conn.execute("PRAGMA foreign_keys").fetchone()[0]
    conn.close()
    assert enabled == 1


def test_seed_db_inserts_expected_categories(db_path):
    init_db(db_path)
    seed_db(db_path)
    conn = get_db(db_path)
    names = {row["name"] for row in conn.execute("SELECT name FROM categories")}
    conn.close()
    assert names == set(DEFAULT_CATEGORIES)


def test_seed_db_is_idempotent(db_path):
    init_db(db_path)
    seed_db(db_path)
    conn = get_db(db_path)
    counts_before = (
        conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0],
        conn.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        conn.execute("SELECT COUNT(*) FROM expenses").fetchone()[0],
    )
    conn.close()

    seed_db(db_path)

    conn = get_db(db_path)
    counts_after = (
        conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0],
        conn.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        conn.execute("SELECT COUNT(*) FROM expenses").fetchone()[0],
    )
    conn.close()

    assert counts_before == counts_after


def test_seed_db_creates_demo_user_with_hashed_password(db_path):
    init_db(db_path)
    seed_db(db_path)
    conn = get_db(db_path)
    user = conn.execute(
        "SELECT * FROM users WHERE email = ?", (DEMO_USER["email"],)
    ).fetchone()
    conn.close()
    assert user is not None
    assert user["password_hash"] != DEMO_USER["password"]


def test_expenses_foreign_key_enforced(db_path):
    init_db(db_path)
    seed_db(db_path)
    conn = get_db(db_path)
    user = conn.execute("SELECT id FROM users LIMIT 1").fetchone()
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO expenses (user_id, category_id, amount, description) "
            "VALUES (?, ?, ?, ?)",
            (user["id"], 9999, 100.0, "bad category"),
        )
    conn.close()
