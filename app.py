"""SecureNotes Flask application factory and routes."""

from datetime import timedelta
from functools import wraps
import hmac
from pathlib import Path
import sqlite3
from urllib.parse import urlsplit

from flask import Flask, abort, redirect, render_template, request, session, url_for
from flask_wtf.csrf import CSRFProtect
from werkzeug.exceptions import HTTPException, SecurityError

import config
import database
import security

ROOT = Path(__file__).resolve().parent


def create_app(test_config=None):
    app = Flask(__name__)
    storage = f"{security.PASSWORD_STORAGE}-{security.NOTE_STORAGE}"
    app.config.from_mapping(
        DEBUG=False,
        MAX_CONTENT_LENGTH=65536,
        SESSION_COOKIE_NAME="securenotes_session",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_REFRESH_EACH_REQUEST=False,
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=20),
        WTF_CSRF_TIME_LIMIT=1200,
    )
    if test_config is None:
        app.config.update(config.runtime_config(ROOT / ".lab" / f"notes-{storage}.sqlite3"))
    else:
        app.config.update(test_config)
    app.config["SESSION_COOKIE_SECURE"] = bool(app.config.get("PUBLIC_ORIGIN"))
    dataset_id = database.init_database(app.config["DATABASE"], security.PASSWORD_STORAGE, security.NOTE_STORAGE)
    # Tie cookies to this database. Account IDs can be reused in a fresh lab dataset.
    app.secret_key = hmac.digest(app.secret_key.encode("ascii"), dataset_id.encode("ascii"), "sha256")
    app.teardown_appcontext(database.close_db)
    CSRFProtect(app)

    @app.before_request
    def verify_browser_origin():
        # The Codespaces proxy terminates HTTPS. Use a configured public origin
        # for unsafe requests without accepting client-supplied forwarding headers.
        expected = app.config.get("PUBLIC_ORIGIN")
        if expected and request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            origin = request.headers.get("Origin")
            if origin is None:
                try:
                    referer = urlsplit(request.referrer or "")
                    origin = f"{referer.scheme}://{referer.netloc}"
                except ValueError:
                    abort(400)
            if origin != expected:
                abort(400)

    @app.after_request
    def prevent_browser_caching(response):
        if request.endpoint != "static":
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.after_request
    def add_security_headers(response):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; object-src 'none'; base-uri 'none'; "
            "frame-ancestors 'none'; form-action 'self'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        return response

    @app.errorhandler(HTTPException)
    def http_error(error):
        messages = {
            400: "The request could not be accepted. Reload the form and try again.",
            403: "This action is unavailable.",
            404: "That page or note is unavailable.",
            405: "This HTTP method is unavailable.",
            413: "The submitted form is too large.",
        }
        response = error.get_response()
        if isinstance(error, SecurityError):
            # Host validation can leave Flask without a URL adapter for Jinja.
            response.set_data("The request could not be accepted.")
            response.mimetype = "text/plain"
            return response
        response.set_data(render_template("error.html", message=messages.get(
            error.code, "The request could not be completed."
        )))
        return response

    @app.errorhandler(Exception)
    def unexpected_error(_error):
        app.logger.error("security_event=unexpected_error")
        return render_template("error.html", message="The request could not be completed."), 500

    def protected(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user_id = session.get("user_id")
            if type(user_id) is not int or not database.user_exists(database.get_db(), user_id):
                session.clear()
                return redirect(url_for("login"))
            return view(*args, **kwargs)
        return wrapped

    def owned_note_or_404(note_id):
        note = database.find_note(database.get_db(), note_id, session["user_id"])
        if note is None:
            security.audit("note_access_denied_or_missing")
            abort(404)
        return note

    @app.get("/healthz")
    def health():
        return "ok\n"

    @app.get("/")
    def index():
        return redirect(url_for("notes") if "user_id" in session else url_for("login"))

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "GET":
            return render_template("register.html")
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        error = security.validate_registration(username, password)
        if error:
            return render_template("register.html", error=error, username=username), 400
        try:
            database.insert_user(database.get_db(), username, security.hash_password(password))
        except sqlite3.IntegrityError as error:
            if error.sqlite_errorcode != sqlite3.SQLITE_CONSTRAINT_UNIQUE:
                raise
            return render_template(
                "register.html", error="Registration could not be completed.", username=username
            ), 409
        return redirect(url_for("login"), code=303)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "GET":
            return render_template("login.html")
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        db = database.get_db()

        def find_user(name):
            return database.find_user_by_name(db, name)

        user = security.authenticate(find_user, username, password)
        if user is None:
            security.audit("login_failed")
            return render_template("login.html", error="Invalid username or password."), 401
        security.start_session(user["id"])
        return redirect(url_for("notes"), code=303)

    @app.post("/logout")
    @protected
    def logout():
        session.clear()
        return redirect(url_for("login"), code=303)

    @app.route("/notes", methods=["GET", "POST"])
    @protected
    def notes():
        db = database.get_db()
        owner_id = session["user_id"]
        items = database.list_notes(db, owner_id)
        if request.method == "GET":
            return render_template("notes.html", notes=items)
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "")
        error = security.validate_note(title, content)
        if error:
            return render_template(
                "notes.html", notes=items, error=error, title=title, content=content
            ), 400
        note_id = database.insert_note(db, owner_id, title, security.content_to_store(content))
        return redirect(url_for("view_note", note_id=note_id), code=303)

    @app.get("/notes/<int:note_id>")
    @protected
    def view_note(note_id):
        note = owned_note_or_404(note_id)
        content = security.content_for_display(note["content"])
        return render_template("view.html", note=note, content=content)

    @app.route("/notes/<int:note_id>/edit", methods=["GET", "POST"])
    @protected
    def edit_note(note_id):
        note = owned_note_or_404(note_id)
        if request.method == "GET":
            return render_template(
                "edit.html", note=note, title=note["title"],
                content=security.content_for_display(note["content"]),
            )
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "")
        error = security.validate_note(title, content)
        if error:
            return render_template(
                "edit.html", note=note, title=title, content=content, error=error
            ), 400
        changed = database.update_note(
            database.get_db(), note_id, session["user_id"], title,
            security.content_to_store(content),
        )
        if changed != 1:
            security.audit("note_access_denied_or_missing")
            abort(404)
        return redirect(url_for("view_note", note_id=note_id), code=303)

    @app.post("/notes/<int:note_id>/delete")
    @protected
    def delete_note(note_id):
        changed = database.delete_note(database.get_db(), note_id, session["user_id"])
        if changed != 1:
            security.audit("note_access_denied_or_missing")
            abort(404)
        return redirect(url_for("notes"), code=303)

    return app
