"""Test clients use fresh SQLite files, random keys and real form tokens."""

import re
import secrets

from cryptography.fernet import Fernet
import pytest

from app import create_app

TOKEN = re.compile(rb'name="csrf_token" value="([^"]+)"')
PASSWORD = "Fictional long test password!"


@pytest.fixture()
def make_app(tmp_path):
    def factory(origin="", *, session_key=None):
        return create_app({
            "TESTING": True,
            "DATABASE": str(tmp_path / "test.sqlite3"),
            "SECRET_KEY": session_key or secrets.token_hex(32),
            "FERNET_KEY": Fernet.generate_key().decode("ascii"),
            "PUBLIC_ORIGIN": origin,
            "TRUSTED_HOSTS": ["localhost", "lab.example"],
        })
    return factory


@pytest.fixture()
def app(make_app):
    return make_app()


def form_token(client, page, base_url="http://localhost"):
    reply = client.get(page, base_url=base_url)
    assert reply.status_code == 200, reply.status_code
    match = TOKEN.search(reply.data)
    # Early Block 1 checkpoints intentionally omit this field.
    return match.group(1).decode("ascii") if match else None


def post_form(client, endpoint, fields, *, page=None, base_url="http://localhost", headers=None):
    data = dict(fields)
    token = form_token(client, page or endpoint, base_url)
    if token:
        data["csrf_token"] = token
    return client.post(endpoint, data=data, base_url=base_url, headers=headers or {})


def register(client, username, password=PASSWORD):
    return post_form(client, "/register", {"username": username, "password": password})


def login(client, username, password=PASSWORD):
    return post_form(client, "/login", {"username": username, "password": password})


def signed_in(app, username):
    client = app.test_client()
    assert register(client, username).status_code == 303
    assert login(client, username).status_code == 303
    return client


def create_note(client, title="Meeting", content="Fictional note content."):
    reply = post_form(client, "/notes", {"title": title, "content": content})
    assert reply.status_code == 303
    return reply.headers["Location"]
