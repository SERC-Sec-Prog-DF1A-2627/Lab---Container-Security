"""Small helpers called explicitly by the routes."""

import re
import secrets

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from cryptography.fernet import Fernet
from flask import current_app, session

PASSWORD_STORAGE = "argon2id"
NOTE_STORAGE = "fernet"
PASSWORD_MIN = 15
PASSWORD_MAX = 128
TITLE_MAX = 100
CONTENT_MAX = 3000
_USERNAME = re.compile(r"[a-z0-9_]{3,32}")
_HASHER = PasswordHasher()
_DUMMY_HASH = _HASHER.hash(secrets.token_urlsafe(32))


def validate_registration(username, password):
    if not isinstance(username, str) or not _USERNAME.fullmatch(username):
        return "Use 3–32 letters, digits or underscores for the username."
    if not isinstance(password, str) or not PASSWORD_MIN <= len(password) <= PASSWORD_MAX:
        return "Choose a password of 15–128 characters."
    return None


def validate_note(title, content):
    if not isinstance(title, str) or not title.strip() or len(title) > TITLE_MAX:
        return "Enter a title of 1–100 characters."
    if not isinstance(content, str) or not content.strip() or len(content) > CONTENT_MAX:
        return "Enter note content of 1–3000 characters."
    return None


def hash_password(password):
    return _HASHER.hash(password)


def verify_password(stored, password):
    try:
        return _HASHER.verify(stored, password)
    except (VerificationError, InvalidHashError):
        return False


def authenticate(find_user, username, password):
    # find_user is a callable that accepts the normalised username.
    if not _USERNAME.fullmatch(username) or not 1 <= len(password) <= PASSWORD_MAX:
        return None
    user = find_user(username)
    stored = _DUMMY_HASH if user is None else user["password_hash"]
    matches = verify_password(stored, password)
    return user if matches else None


def start_session(user_id):
    session.clear()
    session["user_id"] = user_id
    session.permanent = True


def encrypt_content(content, key):
    return Fernet(key).encrypt(content.encode("utf-8")).decode("ascii")


def decrypt_content(stored, key):
    return Fernet(key).decrypt(stored.encode("ascii")).decode("utf-8")


def content_to_store(content):
    return encrypt_content(content, current_app.config["FERNET_KEY"])


def content_for_display(stored):
    return decrypt_content(stored, current_app.config["FERNET_KEY"])


def audit(event):
    # Call this with fixed values from the application, never request text.
    current_app.logger.warning("security_event=%s", event)
