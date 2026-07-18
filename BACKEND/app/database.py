import sqlite3
from decimal import Decimal

from flask import current_app, g
from werkzeug.security import generate_password_hash


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def initialize_database(app):
    with app.app_context():
        db = get_db()
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS customers (
              id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL,
              password_hash TEXT NOT NULL, display_name TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS accounts (
              id INTEGER PRIMARY KEY, customer_id INTEGER UNIQUE NOT NULL,
              balance_cents INTEGER NOT NULL DEFAULT 0 CHECK(balance_cents >= 0),
              FOREIGN KEY(customer_id) REFERENCES customers(id)
            );
            CREATE TABLE IF NOT EXISTS transactions (
              id INTEGER PRIMARY KEY, account_id INTEGER NOT NULL,
              kind TEXT NOT NULL CHECK(kind IN ('deposit', 'withdrawal')),
              amount_cents INTEGER NOT NULL CHECK(amount_cents > 0),
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
              FOREIGN KEY(account_id) REFERENCES accounts(id)
            );
            """
        )
        existing = db.execute("SELECT id FROM customers WHERE username = ?", ("demo",)).fetchone()
        if existing is None:
            cursor = db.execute(
                "INSERT INTO customers (username, password_hash, display_name) VALUES (?, ?, ?)",
                ("demo", generate_password_hash("DemoPass123!"), "Demo Customer"),
            )
            db.execute("INSERT INTO accounts (customer_id, balance_cents) VALUES (?, ?)", (cursor.lastrowid, 100000))
        db.commit()
