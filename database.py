"""Open SQLite and keep query text separate from the values bound to it."""

import secrets
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import current_app, g

SCHEMA = Path(__file__).with_name("schema.sql")


def connect(path):
    connection = sqlite3.connect(path, timeout=5)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_database(path, password_format, note_format):
    """Initialise compatible storage and return its persistent random dataset ID."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with closing(connect(path)) as connection:
        connection.executescript(SCHEMA.read_text(encoding="utf-8"))
        with connection:
            connection.execute(
                "INSERT OR IGNORE INTO storage_format VALUES (1, ?, ?, ?)",
                (password_format, note_format, secrets.token_hex(16)),
            )
            row = connection.execute(
                "SELECT passwords, notes, dataset_id FROM storage_format WHERE singleton = 1"
            ).fetchone()
            if (row["passwords"], row["notes"]) != (password_format, note_format):
                raise RuntimeError("Database format mismatch. Select a fresh lab database.")
            return row["dataset_id"]


def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def find_user_by_name(db, username):
    return db.execute(
        "SELECT id, username, password_hash FROM users WHERE username = ?", (username,)
    ).fetchone()


def insert_user(db, username, password_hash):
    with db:
        db.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash),
        )


def list_notes(db, owner_id):
    return db.execute(
        "SELECT id, title FROM notes WHERE owner_id = ? ORDER BY id",
        (owner_id,),
    ).fetchall()


def find_note(db, note_id, owner_id):
    return db.execute(
        "SELECT id, title, content FROM notes WHERE id = ? AND owner_id = ?",
        (note_id, owner_id),
    ).fetchone()


def insert_note(db, owner_id, title, content):
    with db:
        cursor = db.execute(
            "INSERT INTO notes (owner_id, title, content) VALUES (?, ?, ?)",
            (owner_id, title, content),
        )
        return cursor.lastrowid


def update_note(db, note_id, owner_id, title, content):
    with db:
        cursor = db.execute(
            "UPDATE notes SET title = ?, content = ? WHERE id = ? AND owner_id = ?",
            (title, content, note_id, owner_id),
        )
        return cursor.rowcount


def delete_note(db, note_id, owner_id):
    with db:
        cursor = db.execute(
            "DELETE FROM notes WHERE id = ? AND owner_id = ?", (note_id, owner_id)
        )
        return cursor.rowcount


def user_exists(db, user_id):
    return db.execute("SELECT 1 FROM users WHERE id = ?", (user_id,)).fetchone() is not None
