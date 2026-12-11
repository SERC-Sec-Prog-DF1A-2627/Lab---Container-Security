from contextlib import closing
from datetime import timedelta
from pathlib import Path

from cryptography.fernet import Fernet
import pytest

import config
import database
import security
from conftest import PASSWORD, create_note, form_token, login, post_form, register, signed_in


def test_smoke_crud(app):
    client = signed_in(app, "carol_lab")
    note = create_note(client)
    assert b"Fictional note content." in client.get(note).data
    assert b"Meeting" in client.get("/notes").data
    assert b"Fictional note content." in client.get(note + "/edit").data
    reply = post_form(client, note + "/edit", {"title": "Changed", "content": "New text"})
    assert reply.status_code == 303
    assert b"New text" in client.get(note).data
    assert post_form(client, note + "/delete", {}, page=note).status_code == 303
    assert client.get(note).status_code == 404


def test_validation_registration(app):
    client = app.test_client()
    for user, password in [("", PASSWORD), ("too short?", PASSWORD), ("valid_lab", "short")]:
        assert register(client, user, password).status_code == 400
    assert register(client, "valid_lab").status_code == 303


def test_validation_create_and_edit(app):
    client = signed_in(app, "valid_lab")
    url = create_note(client)
    for fields in (
        {"title": "", "content": "Valid"},
        {"title": "x" * 101, "content": "Valid"},
        {"title": "Valid", "content": "  "},
        {"title": "Valid", "content": "x" * 3001},
    ):
        assert post_form(client, "/notes", fields).status_code == 400
        assert post_form(client, url + "/edit", fields).status_code == 400
    assert b"Fictional note content." in client.get(url).data


def test_sql_value_binding(app):
    client = signed_in(app, "sql_lab")
    url = create_note(client, "A colleague's note", "SELECT words; just a note")
    assert b"SELECT words; just a note" in client.get(url).data
    # The connection wrapper is an exercise scaffold, so inspect the app's data-access code too.
    assert "legacy_literal" not in Path(database.__file__).read_text(encoding="utf-8")


def test_html_literals(app):
    client = signed_in(app, "html_lab")
    url = create_note(client, "<b>Title</b>", "<em>Plain text</em>")
    html = client.get(url).data
    assert b"&lt;em&gt;Plain text&lt;/em&gt;" in html
    assert b"<em>Plain text</em>" not in html
    template = Path(app.root_path) / "templates/view.html"
    assert "| safe" not in template.read_text(encoding="utf-8")


def test_password_records_are_argon2id(app):
    client = app.test_client()
    assert register(client, "password_lab").status_code == 303
    with closing(database.connect(app.config["DATABASE"])) as db:
        record = database.find_user_by_name(db, "password_lab")["password_hash"]
    assert record.startswith("$argon2id$")
    assert record != PASSWORD
    assert security.hash_password(PASSWORD) != record
    assert security.verify_password(record, PASSWORD)
    assert not security.verify_password(record, "Wrong fictional password.")
    assert not security.verify_password("invalid record", PASSWORD)


def test_auth_generic(app):
    client = app.test_client()
    assert register(client, "existing_lab").status_code == 303
    wrong = login(client, "existing_lab", "A wrong fictional password")
    unknown = login(client, "missing_lab", "A wrong fictional password")
    for response in (wrong, unknown):
        assert response.status_code == 401
        assert b"Invalid username or password." in response.data
        assert b"A wrong fictional password" not in response.data
    assert login(client, "existing_lab").status_code == 303


def test_session_login_and_logout(app):
    client = app.test_client()
    assert client.get("/notes").headers["Location"] == "/login"
    assert register(client, "session_lab").status_code == 303
    with client.session_transaction() as state:
        state["old_value"] = "discard"
    response = login(client, "session_lab")
    assert response.status_code == 303
    cookie = response.headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie
    assert "Expires=" in cookie and "; Secure" not in cookie
    with client.session_transaction() as state:
        assert set(state) == {"user_id", "_permanent"}
    assert app.permanent_session_lifetime == timedelta(minutes=20)
    assert client.get("/logout").status_code == 405
    assert post_form(client, "/logout", {}, page="/notes").status_code == 303
    assert client.get("/notes").headers["Location"] == "/login"


def test_owner_scoped_routes(app):
    alice = signed_in(app, "alice_test")
    bob = signed_in(app, "bob_test")
    url = create_note(alice, "Only Alice sees this")
    assert b"Only Alice sees this" not in bob.get("/notes").data
    assert bob.get(url).status_code == 404
    assert bob.get(url + "/edit").status_code == 404
    assert post_form(bob, url + "/edit", {"title": "My test", "content": "Sample"}, page="/notes").status_code == 404
    assert post_form(bob, url + "/delete", {}, page="/notes").status_code == 404
    assert b"Only Alice sees this" in alice.get(url).data
    # Check actual query scope and write predicate, in addition to HTTP behaviour.
    with closing(database.connect(app.config["DATABASE"])) as db:
        alice_id = database.find_user_by_name(db, "alice_test")["id"]
        bob_id = database.find_user_by_name(db, "bob_test")["id"]
        note_id = int(url.rsplit("/", 1)[-1])
        assert database.find_note(db, note_id, bob_id) is None
        assert database.update_note(db, note_id, bob_id, "Test", "Sample") == 0
        assert database.delete_note(db, note_id, bob_id) == 0
        assert database.find_note(db, note_id, alice_id) is not None


def test_auth_guard_refuses_stale_user(app):
    client = app.test_client()
    with client.session_transaction() as state:
        state["user_id"] = 9999
    assert client.get("/notes").headers["Location"] == "/login"


@pytest.mark.parametrize(
    "endpoint, form_page",
    [("/login", "/login"), ("/register", "/register"), ("/notes", "/notes"),
     ("/logout", "/notes"), ("/notes/1/edit", "/notes/1/edit"), ("/notes/1/delete", "/notes/1")],
)
def test_csrf_tokens_on_all_post_forms(app, endpoint, form_page):
    client = signed_in(app, "csrf_lab")
    assert create_note(client) == "/notes/1"
    assert form_token(client, form_page)
    for data in ({}, {"csrf_token": "deliberately-invalid-token"}):
        response = client.post(endpoint, data=data)
        assert response.status_code == 400
    assert client.get("/notes/1/delete").status_code == 405


def test_csrf_valid_token_still_checks_owner(app):
    alice = signed_in(app, "alice_test")
    bob = signed_in(app, "bob_test")
    url = create_note(alice)
    token = form_token(bob, "/notes")
    assert token
    assert bob.post(url + "/delete", data={"csrf_token": token}).status_code == 404
    assert alice.get(url).status_code == 200


def test_error_responses_and_status(app, monkeypatch):
    client = signed_in(app, "error_lab")
    response = client.get("/missing-page")
    assert response.status_code == 404 and b"That page or note is unavailable." in response.data
    response = client.get("/logout")
    assert response.status_code == 405 and "POST" in response.headers["Allow"]
    response = client.post("/register", data={"padding": "z" * 70000})
    assert response.status_code == 413
    assert register(client, "error_lab").status_code == 409

    def unavailable(_db, _owner_id):
        raise RuntimeError("internal-test-marker")

    monkeypatch.setattr(database, "list_notes", unavailable)
    response = client.get("/notes")
    assert response.status_code == 500
    assert b"The request could not be completed." in response.data
    assert b"internal-test-marker" not in response.data
    assert b"Traceback" not in response.data


def test_logging_has_fixed_events(app, monkeypatch, caplog):
    alice = signed_in(app, "alice_test")
    bob = signed_in(app, "bob_test")
    note = create_note(alice, content="private-note-marker")
    login(bob, "alice_test", "wrong-password-marker")
    bob.get(note)

    def unavailable(_db, _owner_id):
        raise RuntimeError("internal-test-marker")

    monkeypatch.setattr(database, "list_notes", unavailable)
    alice.get("/notes")
    for event in ("login_failed", "note_access_denied_or_missing", "unexpected_error"):
        assert f"security_event={event}" in caplog.text
    for private in ("private-note-marker", "wrong-password-marker", "internal-test-marker"):
        assert private not in caplog.text
    assert app.config["SECRET_KEY"].hex() not in caplog.text
    assert app.config["FERNET_KEY"] not in caplog.text


def test_encryption_at_rest_and_decryption(app):
    client = signed_in(app, "crypto_lab")
    url = create_note(client, content="Fictional private café text")
    assert b"Fictional private caf" in client.get(url).data
    assert post_form(client, url + "/edit", {"title": "New", "content": "Changed body"}).status_code == 303
    with closing(database.connect(app.config["DATABASE"])) as db:
        record = db.execute("SELECT title, content FROM notes").fetchone()
    assert record["title"] == "New"
    assert "Changed body" not in record["content"]
    assert security.decrypt_content(record["content"], app.config["FERNET_KEY"]) == "Changed body"


def test_storage_format_refuses_mixed_data(app):
    with pytest.raises(RuntimeError, match="format mismatch"):
        database.init_database(app.config["DATABASE"], "other", "other")


def test_dataset_scoped_session_survives_restart_but_cannot_cross_databases(make_app, tmp_path):
    from app import create_app

    app = make_app(session_key="synthetic-only-fixture")
    client = signed_in(app, "dataset_lab")
    cookie_name = app.config["SESSION_COOKIE_NAME"]
    cookie = client.get_cookie(cookie_name).value
    restart = create_app(read_settings(app)).test_client()
    restart.set_cookie(cookie_name, cookie)
    assert restart.get("/notes").status_code == 200

    other = create_app(read_settings(app) | {"DATABASE": str(tmp_path / "other.sqlite3")})
    other_client = signed_in(other, "other_lab")
    other_client.set_cookie(cookie_name, cookie)
    assert other_client.get("/notes").headers["Location"] == "/login"


def read_settings(app):
    return {"TESTING": True, "DATABASE": app.config["DATABASE"],
            "SECRET_KEY": "synthetic-only-fixture", "FERNET_KEY": app.config["FERNET_KEY"],
            "PUBLIC_ORIGIN": "", "TRUSTED_HOSTS": ["localhost"]}


def test_secrets_are_required_valid_and_independent(monkeypatch):
    monkeypatch.delenv("SECURENOTES_SESSION_KEY", raising=False)
    monkeypatch.delenv("SECURENOTES_FERNET_KEY", raising=False)
    with pytest.raises(RuntimeError, match="SECURENOTES_SESSION_KEY"):
        config.load_keys()
    signing = "5a" * 32  # Public synthetic fixture, used only as a test value.
    monkeypatch.setenv("SECURENOTES_SESSION_KEY", signing)
    monkeypatch.setenv("SECURENOTES_FERNET_KEY", "invalid!")
    with pytest.raises(RuntimeError, match="SECURENOTES_FERNET_KEY"):
        config.load_keys()
    key = Fernet.generate_key().decode("ascii")
    monkeypatch.setenv("SECURENOTES_FERNET_KEY", key)
    assert config.load_keys() == (signing, key) == config.load_keys()
    import base64
    monkeypatch.setenv("SECURENOTES_FERNET_KEY", base64.urlsafe_b64encode(bytes.fromhex(signing)).decode())
    with pytest.raises(RuntimeError, match="independent"):
        config.load_keys()


def test_headers(app):
    response = app.test_client().get("/login")
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "same-origin"
    assert "Strict-Transport-Security" not in response.headers


def test_private_https_profile_without_forwarded_header_trust(make_app):
    app = make_app("https://lab.example")
    assert not app.debug
    client = app.test_client()
    internal = "http://localhost"
    origin = "https://lab.example"
    fields = {"username": "https_lab", "password": PASSWORD}
    assert post_form(client, "/register", fields, base_url=internal, headers={"Origin": origin}).status_code == 303
    for headers in ({}, {"Origin": "https://other.example"}, {"X-Forwarded-Host": "lab.example"}):
        assert post_form(client, "/login", fields, base_url=internal, headers=headers).status_code == 400
    reply = post_form(client, "/login", fields, base_url=origin, headers={
        "Referer": origin + "/login",
    })
    assert reply.status_code == 303
    cookie = reply.headers["Set-Cookie"]
    assert all(flag in cookie for flag in ("Secure", "HttpOnly", "SameSite=Lax"))
    assert client.get("/healthz", base_url="http://other.example").status_code == 400
