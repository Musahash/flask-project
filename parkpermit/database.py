"""SQLite connection, tables and plate encryption."""
import sqlite3

from cryptography.fernet import Fernet
from flask import current_app, g

TABLES = """
CREATE TABLE IF NOT EXISTS people (
    id       INTEGER PRIMARY KEY,
    email    TEXT NOT NULL UNIQUE,
    pw_hash  TEXT NOT NULL,
    role     TEXT NOT NULL DEFAULT 'student' CHECK (role IN ('student', 'officer'))
);
CREATE TABLE IF NOT EXISTS permits (
    id         INTEGER PRIMARY KEY,
    owner_id   INTEGER NOT NULL REFERENCES people(id),
    car        TEXT NOT NULL,
    plate_enc  TEXT NOT NULL,
    zone       TEXT NOT NULL,
    start_date TEXT NOT NULL,
    state      TEXT NOT NULL DEFAULT 'Pending'
);
"""


def connection():
    if "conn" not in g:
        g.conn = sqlite3.connect(current_app.config["DATABASE"])
        g.conn.row_factory = sqlite3.Row
    return g.conn


def fetch_all(sql, values=()):
    return connection().execute(sql, values).fetchall()


def fetch_one(sql, values=()):
    return connection().execute(sql, values).fetchone()


def change(sql, values=()):
    """Run an INSERT, UPDATE or DELETE and return how many rows changed."""
    with connection() as conn:
        return conn.execute(sql, values).rowcount


def lock_plate(plate):
    return Fernet(current_app.config["PLATE_KEY"]).encrypt(plate.encode()).decode()


def unlock_plate(token):
    return Fernet(current_app.config["PLATE_KEY"]).decrypt(token.encode()).decode()


def close(_error=None):
    conn = g.pop("conn", None)
    if conn:
        conn.close()


def init_app(app):
    app.teardown_appcontext(close)
    with app.app_context():
        connection().executescript(TABLES)
