import hashlib
import os
import secrets
import sqlite3
from contextlib import contextmanager
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS organizations(id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY, org INTEGER NOT NULL REFERENCES organizations,
    email TEXT NOT NULL UNIQUE, password TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions(
    digest TEXT PRIMARY KEY, user INTEGER NOT NULL REFERENCES users,
    expires INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS calls(
    id TEXT PRIMARY KEY, org INTEGER NOT NULL REFERENCES organizations,
    label TEXT NOT NULL, digest TEXT NOT NULL, created TEXT NOT NULL,
    status TEXT NOT NULL, report TEXT, duration REAL, error TEXT,
    synthetic INTEGER NOT NULL DEFAULT 0, UNIQUE(org, digest)
);
CREATE INDEX IF NOT EXISTS calls_org_created ON calls(org, created DESC);
CREATE INDEX IF NOT EXISTS calls_queue ON calls(status, created);
CREATE TABLE IF NOT EXISTS executions(
    id TEXT PRIMARY KEY, call TEXT NOT NULL REFERENCES calls,
    stage TEXT NOT NULL, started TEXT NOT NULL, finished TEXT,
    status TEXT NOT NULL, engine TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS review_revisions(
    id INTEGER PRIMARY KEY, call TEXT NOT NULL REFERENCES calls,
    user INTEGER NOT NULL REFERENCES users, category TEXT NOT NULL,
    note TEXT NOT NULL, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS revisions_call ON review_revisions(call,id DESC);
CREATE TABLE IF NOT EXISTS actions(
    id TEXT PRIMARY KEY, org INTEGER NOT NULL REFERENCES organizations,
    issue TEXT NOT NULL, description TEXT NOT NULL, owner TEXT NOT NULL,
    due TEXT NOT NULL, progress INTEGER NOT NULL CHECK(progress BETWEEN 0 AND 100)
);
CREATE TABLE IF NOT EXISTS audit(
    id INTEGER PRIMARY KEY, org INTEGER NOT NULL REFERENCES organizations,
    user INTEGER NOT NULL REFERENCES users, event TEXT NOT NULL,
    target TEXT NOT NULL, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def root():
    path = Path(os.getenv("VOCALIS_DATA", "data")).resolve()
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    return path


@contextmanager
def db():
    connection = sqlite3.connect(root() / "vocalis.sqlite3", timeout=10)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute("PRAGMA foreign_keys=ON")
        with connection:
            yield connection
    finally:
        connection.close()


def initialize():
    with db() as connection:
        connection.execute("PRAGMA journal_mode=WAL")
        connection.executescript(SCHEMA)


def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1)
    return f"{salt}:{digest.hex()}"


def create_admin(org, email, password):
    if len(password) < 12:
        raise ValueError("Use at least 12 characters.")
    initialize()
    with db() as connection:
        org_id = connection.execute("INSERT INTO organizations(name) VALUES (?)", (org,)).lastrowid
        connection.execute(
            "INSERT INTO users(org,email,password) VALUES (?,?,?)",
            (org_id, email.strip().lower(), password_hash(password)),
        )


def recording(org, call):
    return root() / "audio" / str(org) / call
