"""The three new concepts: roles, CSRF protection and rate limiting."""
from functools import wraps

from flask import abort, current_app, g, redirect, url_for
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_wtf import CSRFProtect

# CSRF: every POST must carry the secret token from our own form
csrf = CSRFProtect()

# Rate limiting: counts requests per IP address
limiter = Limiter(key_func=get_remote_address)
SIGN_IN_LIMIT = "5 per minute"


def signed_in(view):
    @wraps(view)
    def check(**kwargs):
        if g.person is None:
            return redirect(url_for("pages.sign_in"))
        return view(**kwargs)
    return check


def officer_only(view):
    """Roles: only an account with role 'officer' may continue."""
    @wraps(view)
    @signed_in
    def check(**kwargs):
        if current_app.config["CHECK_ROLES"] and g.person["role"] != "officer":
            current_app.logger.warning("role blocked person=%s", g.person["id"])
            abort(403)
        return view(**kwargs)
    return check
