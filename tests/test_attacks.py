"""Each new concept twice: defence OFF (attack works), ON (attack blocked)."""
from conftest import PASSWORDS, enter, send


def permit_state(app):
    return "Approved" if "Approved" in enter(app, "sara").get("/permits/1").text else "Pending"


# ----- Roles -----

def test_roles_off_student_approves_own_permit(start):
    app = start("roles")
    sara = enter(app, "sara")
    assert "22 B 67890" in sara.get("/officer").text          # omar's plate is visible
    send(sara, "/officer/1/decide", {"decision": "Approved"}, page="/")
    assert permit_state(app) == "Approved"


def test_roles_on_student_is_blocked(start):
    app = start()
    sara = enter(app, "sara")
    assert sara.get("/officer").status_code == 403
    assert send(sara, "/officer/1/decide", {"decision": "Approved"}, page="/").status_code == 403
    assert permit_state(app) == "Pending"


def test_roles_on_officer_can_decide(start):
    app = start()
    officer = enter(app, "officer")
    assert send(officer, "/officer/1/decide", {"decision": "Approved"}, page="/").status_code == 302
    assert permit_state(app) == "Approved"


# ----- CSRF -----

def test_csrf_off_other_website_approves(start):
    app = start("csrf")
    officer = enter(app, "officer")
    officer.post("/officer/1/decide", data={"decision": "Approved"})     # no token
    assert permit_state(app) == "Approved"


def test_csrf_on_other_website_is_blocked(start):
    app = start()
    officer = enter(app, "officer")
    assert officer.post("/officer/1/decide", data={"decision": "Approved"}).status_code == 400
    assert permit_state(app) == "Pending"


# ----- Rate limiting -----

def guess(app, times):
    thief = app.test_client()
    data = {"email": "sara@uni.test", "password": "wrong-password"}
    return thief, [send(thief, "/sign-in", data).status_code for _ in range(times)]


def test_limit_off_unlimited_guesses(start):
    thief, codes = guess(start("limit"), 20)
    assert codes == [200] * 20
    reply = send(thief, "/sign-in", {"email": "sara@uni.test", "password": PASSWORDS["sara"]})
    assert reply.status_code == 302                           # guess 21 gets in


def test_limit_on_blocks_after_five(start):
    thief, codes = guess(start(), 7)
    assert codes == [200] * 5 + [429] * 2
    reply = send(thief, "/sign-in", {"email": "sara@uni.test", "password": PASSWORDS["sara"]})
    assert reply.status_code == 429                           # even the right password waits
