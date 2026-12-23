"""The controls from our weeks."""
import sqlite3

import pytest

from conftest import PASSWORDS, enter, send

GOOD = {"car": "Honda Civic", "plate": "22 c 11111", "zone": "North", "start_date": "2099-01-01"}


def read(app, sql):
    return sqlite3.connect(app.config["DATABASE"]).execute(sql).fetchall()


def test_request_show_and_cancel(start):
    app = start()
    sara = enter(app, "sara")
    assert send(sara, "/permits/new", GOOD, page="/permits/new").status_code == 302
    assert "22 C 11111" in sara.get("/permits/3").text
    send(sara, "/permits/3/cancel", page="/")
    assert sara.get("/permits/3").status_code == 404


@pytest.mark.parametrize("name,bad", [("car", "<b>x</b>"), ("plate", "A'; --"),
                                      ("zone", "VIP"), ("start_date", "2001-01-01")])
def test_bad_input_is_refused(start, name, bad):
    app = start()
    send(enter(app, "sara"), "/permits/new", {**GOOD, name: bad}, page="/permits/new")
    assert read(app, "SELECT COUNT(*) FROM permits") == [(2,)]


def test_sql_injection_does_not_sign_in(start):
    client = start().test_client()
    reply = send(client, "/sign-in", {"email": "' OR 1=1 --", "password": "x"})
    assert "Email or password is wrong" in reply.text


def test_other_students_permit_is_hidden(start):
    app = start()
    sara = enter(app, "sara")
    assert "Kia Rio" not in sara.get("/").text
    assert sara.get("/permits/2").status_code == 404
    assert send(sara, "/permits/2/cancel", page="/").status_code == 404
    assert read(app, "SELECT COUNT(*) FROM permits WHERE id = 2") == [(1,)]


def test_sign_up_cannot_choose_officer_role(start):
    app = start()
    send(app.test_client(), "/sign-up", {"email": "new@uni.test", "password": "long-enough-pw",
                                         "role": "officer"}, page="/sign-up")
    assert read(app, "SELECT role FROM people WHERE email = 'new@uni.test'") == [("student",)]


def test_password_hashed_and_plate_encrypted(start):
    app = start()
    assert read(app, "SELECT pw_hash FROM people WHERE id = 2")[0][0].startswith("scrypt:")
    assert "12345" not in read(app, "SELECT plate_enc FROM permits WHERE id = 1")[0][0]


def test_sign_out_ends_session(start):
    sara = enter(start(), "sara")
    send(sara, "/sign-out", page="/")
    assert "/sign-in" in sara.get("/").headers["Location"]


def test_cookie_settings(start):
    cookie = start().test_client().get("/sign-in").headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie


def test_error_page_and_log_hide_details(start, caplog):
    app = start()

    @app.get("/crash")
    def crash():
        raise ValueError("plate 22 A 12345")

    reply = app.test_client().get("/crash")
    assert reply.status_code == 500
    assert "12345" not in reply.text + caplog.text


def test_password_not_in_log(start, caplog):
    send(start().test_client(), "/sign-in", {"email": "sara@uni.test", "password": "typed-by-mistake"})
    assert "sign-in failed" in caplog.text and "typed-by-mistake" not in caplog.text
