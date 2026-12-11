"""Initialise, seed or inspect the current fictional lab storage without leaking data."""

import argparse
from getpass import getpass
from contextlib import closing
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app
import database
import security


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["init", "seed", "summary"])
    arguments = parser.parse_args()
    # This simple file contains one NAME=VALUE pair per line and is never evaluated as code.
    if Path(".lab/keys.env").is_file():
        for line in Path(".lab/keys.env").read_text(encoding="ascii").splitlines():
            name, value = line.split("=", 1)
            if name in {"SECURENOTES_SESSION_KEY", "SECURENOTES_FERNET_KEY"}:
                os.environ.setdefault(name, value)
    app = create_app()
    path = Path(app.config["DATABASE"])
    print(f"Database selected: {path.name}")
    with app.app_context(), closing(database.connect(path)) as db:
        if arguments.command == "seed":
            missing = [name for name in ("alice_lab", "bob_lab")
                       if database.find_user_by_name(db, name) is None]
            if missing:
                password = getpass("Choose a disposable lab password for the seed accounts: ")
                if not 15 <= len(password) <= 128:
                    parser.error("Use a fictional password of 15–128 characters.")
            for name in missing:
                database.insert_user(db, name, security.hash_password(password))
                user = database.find_user_by_name(db, name)
                database.insert_note(
                    db, user["id"], f"Sample for {name}",
                    security.content_to_store("Fictional meeting note."),
                )
            print("Seeded fictional Alice and Bob where absent.")
        elif arguments.command == "summary":
            user_rows = db.execute("SELECT password_hash FROM users").fetchall()
            note_rows = db.execute("SELECT content FROM notes").fetchall()
            hash_count = sum(row[0].startswith("$argon2id$") for row in user_rows)
            text_count = sum("Fictional meeting note." in row[0] for row in note_rows)
            print(f"Users: {len(user_rows)}, Argon2id records: {hash_count}")
            print(f"Notes: {len(note_rows)}, rows with the seeded plaintext phrase: {text_count}")
        else:
            print("Tables ready.")


if __name__ == "__main__":
    main()
