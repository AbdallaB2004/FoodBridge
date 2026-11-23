import app as foodbridge
from tests.helpers import log_in, sign_up

# Accounts, FB-E1 (FOOD-2): signing up, logging in and logging out.


def test_sign_up_creates_the_account_and_sends_you_to_login(client):
    response = sign_up(client, "Greens Cafe", "cafe@example.com", "donor")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_password_is_stored_hashed(client):
    sign_up(client, "Greens Cafe", "cafe@example.com", "donor", password="password123")
    with foodbridge.app.app_context():
        user = foodbridge.query_db(
            "SELECT * FROM users WHERE email = ?", ("cafe@example.com",), one=True
        )
    assert user["password_hash"] != "password123"


def test_sign_up_refuses_a_short_password(client):
    response = sign_up(client, "Greens Cafe", "cafe@example.com", "donor", password="short")
    assert b"Password needs 8+ characters" in response.data


def test_sign_up_refuses_an_email_already_in_use(client):
    sign_up(client, "Greens Cafe", "cafe@example.com", "donor")
    response = sign_up(client, "Someone Else", "cafe@example.com", "recipient")
    assert b"already registered" in response.data


def test_nobody_can_sign_up_as_an_admin(client):
    sign_up(client, "Sneaky", "sneaky@example.com", "admin")
    with foodbridge.app.app_context():
        user = foodbridge.query_db(
            "SELECT * FROM users WHERE email = ?", ("sneaky@example.com",), one=True
        )
    assert user is None


def test_log_in_with_the_right_password_opens_the_dashboard(client):
    sign_up(client, "Greens Cafe", "cafe@example.com", "donor")
    response = log_in(client, "cafe@example.com")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/dashboard")


def test_log_in_with_the_wrong_password_is_refused(client):
    sign_up(client, "Greens Cafe", "cafe@example.com", "donor")
    response = log_in(client, "cafe@example.com", password="not-my-password")
    assert b"Wrong email or password" in response.data


def test_logging_out_locks_the_dashboard_again(client):
    sign_up(client, "Greens Cafe", "cafe@example.com", "donor")
    log_in(client, "cafe@example.com")
    assert client.get("/dashboard").status_code == 200
    client.get("/logout")
    assert client.get("/dashboard").status_code == 302
