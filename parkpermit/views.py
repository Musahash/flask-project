"""All pages of the app."""
from flask import (Blueprint, abort, current_app, flash, g, redirect,
                   render_template, request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from .database import change, fetch_all, fetch_one, lock_plate, unlock_plate
from .defences import SIGN_IN_LIMIT, limiter, officer_only, signed_in
from .forms import PermitForm, SignInForm, SignUpForm

pages = Blueprint("pages", __name__)


@pages.before_app_request
def find_person():
    """The role is read from the database each time, never from the browser."""
    g.person = None
    if session.get("person_id"):
        g.person = fetch_one("SELECT * FROM people WHERE id = ?", (session["person_id"],))


def with_plates(rows):
    return [{**dict(row), "plate": unlock_plate(row["plate_enc"])} for row in rows]


# ---------- Accounts ----------

@pages.route("/sign-up", methods=["GET", "POST"])
def sign_up():
    form = SignUpForm()
    if form.validate_on_submit():
        email = form.email.data.lower()
        if fetch_one("SELECT id FROM people WHERE email = ?", (email,)):
            flash("This email already has an account.")
        else:
            # role is not taken from the form: new accounts are always students
            change("INSERT INTO people (email, pw_hash, role) VALUES (?, ?, 'student')",
                   (email, generate_password_hash(form.password.data)))
            flash("Account created. You can sign in now.")
            return redirect(url_for("pages.sign_in"))
    return render_template("account.html", form=form, title="Create account")


@pages.route("/sign-in", methods=["GET", "POST"])
@limiter.limit(SIGN_IN_LIMIT, methods=["POST"])
def sign_in():
    form = SignInForm()
    if form.validate_on_submit():
        person = fetch_one("SELECT * FROM people WHERE email = ?", (form.email.data.lower(),))
        if person and check_password_hash(person["pw_hash"], form.password.data):
            session.clear()
            session.permanent = True
            session["person_id"] = person["id"]
            current_app.logger.info("sign-in ok person=%s", person["id"])
            return redirect(url_for("pages.my_permits"))
        current_app.logger.warning("sign-in failed ip=%s", request.remote_addr)
        flash("Email or password is wrong.")
    return render_template("account.html", form=form, title="Sign in")


@pages.post("/sign-out")
def sign_out():
    session.clear()
    return redirect(url_for("pages.sign_in"))


# ---------- Student pages ----------

@pages.get("/")
@signed_in
def my_permits():
    rows = fetch_all("SELECT * FROM permits WHERE owner_id = ? ORDER BY id DESC",
                     (g.person["id"],))
    return render_template("my_permits.html", permits=with_plates(rows))


@pages.route("/permits/new", methods=["GET", "POST"])
@signed_in
def new_permit():
    form = PermitForm()
    if form.validate_on_submit():
        change("INSERT INTO permits (owner_id, car, plate_enc, zone, start_date)"
               " VALUES (?, ?, ?, ?, ?)",
               (g.person["id"], form.car.data, lock_plate(form.plate.data.upper()),
                form.zone.data, form.start_date.data.isoformat()))
        return redirect(url_for("pages.my_permits"))
    return render_template("new_permit.html", form=form)


@pages.get("/permits/<int:permit_id>")
@signed_in
def show_permit(permit_id):
    row = fetch_one("SELECT * FROM permits WHERE id = ? AND owner_id = ?",
                    (permit_id, g.person["id"]))
    if row is None:
        abort(404)
    return render_template("show_permit.html", permit=with_plates([row])[0])


@pages.post("/permits/<int:permit_id>/cancel")
@signed_in
def cancel_permit(permit_id):
    if not change("DELETE FROM permits WHERE id = ? AND owner_id = ?",
                  (permit_id, g.person["id"])):
        abort(404)
    current_app.logger.info("permit %s cancelled person=%s", permit_id, g.person["id"])
    return redirect(url_for("pages.my_permits"))


# ---------- Officer pages ----------

@pages.get("/officer")
@officer_only
def officer_queue():
    rows = fetch_all("SELECT permits.*, people.email FROM permits"
                     " JOIN people ON people.id = permits.owner_id ORDER BY permits.id")
    return render_template("officer.html", permits=with_plates(rows))


@pages.post("/officer/<int:permit_id>/decide")
@officer_only
def decide(permit_id):
    decision = request.form.get("decision")
    if decision not in ("Approved", "Rejected"):
        abort(400)
    if change("UPDATE permits SET state = ? WHERE id = ? AND state = 'Pending'",
              (decision, permit_id)):
        current_app.logger.info("permit %s %s by person=%s", permit_id, decision, g.person["id"])
    else:
        flash("This request was already decided or cancelled.")
    return redirect(url_for("pages.officer_queue"))
