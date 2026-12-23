"""Builds the app: settings, defences, error page."""
import logging
import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, render_template
from werkzeug.exceptions import HTTPException

from . import database
from .defences import csrf, limiter
from .views import pages

ROOT = Path(__file__).resolve().parent.parent

MESSAGES = {
    400: "The form was not accepted. Open the page again and retry.",
    403: "Your account is not allowed to do this.",
    404: "This page does not exist.",
    429: "Too many sign-in attempts. Wait one minute and try again.",
}


def create_app(weak=None, test_settings=None):
    load_dotenv(ROOT / ".env")
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        PLATE_KEY=os.environ.get("PLATE_KEY"),
        DATABASE=str(ROOT / "parkpermit.db"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=20),
        WEAK=weak,
        # The three new concepts. weak="..." switches one of them off.
        CHECK_ROLES=weak != "roles",
        WTF_CSRF_ENABLED=weak != "csrf",
        RATELIMIT_ENABLED=weak != "limit",
        RATELIMIT_STORAGE_URI="memory://",
    )
    app.config.update(test_settings or {})
    if not (app.config["SECRET_KEY"] and app.config["PLATE_KEY"]):
        raise SystemExit("Keys are missing. Run: python setup_env.py")

    csrf.init_app(app)
    limiter.init_app(app)
    database.init_app(app)
    app.register_blueprint(pages)
    app.logger.setLevel(logging.INFO)

    @app.errorhandler(Exception)
    def one_error_page(error):
        code = error.code if isinstance(error, HTTPException) else 500
        if code == 500:
            # Only the type: the message could contain private data
            app.logger.error("crash: %s", type(error).__name__)
        text = MESSAGES.get(code, "Something went wrong on our side.")
        return render_template("error.html", code=code, text=text), code

    return app
