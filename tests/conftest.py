import os
import re
import sys
from pathlib import Path

import pytest
from cryptography.fernet import Fernet

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import seed                                   # noqa: E402
from parkpermit import create_app             # noqa: E402
from parkpermit.defences import limiter       # noqa: E402

PASSWORDS = {email.split("@")[0]: password for _, email, password, _ in seed.ACCOUNTS}


@pytest.fixture
def start(tmp_path):
    """start() = all defences ON, start("csrf") = that defence OFF."""
    def build(weak=None):
        app = create_app(weak, {
            "TESTING": True, "DATABASE": str(tmp_path / "t.db"),
            "SECRET_KEY": os.environ.get("SECRET_KEY") or "local-test-key",
            "PLATE_KEY": Fernet.generate_key()})
        with app.app_context():
            seed.fill()
        if weak != "limit":
            limiter.reset()
        return app
    return build


def send(client, url, data=None, page="/sign-in"):
    """POST with the CSRF token from a page, like a person using our form."""
    html = client.get(page, follow_redirects=True).text
    token = re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)
    return client.post(url, data={"csrf_token": token, **(data or {})})


def enter(app, name):
    client = app.test_client()
    reply = send(client, "/sign-in", {"email": f"{name}@uni.test", "password": PASSWORDS[name]})
    assert reply.status_code == 302
    return client
