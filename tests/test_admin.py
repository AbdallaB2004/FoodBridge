import pytest
from tests.helpers import log_in, run_sql, sign_up


# FB-E7 Admin (FOOD-22)
def test_admin_requires_login(client):
    response = client.get("/admin")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


@pytest.mark.parametrize("role", ["donor", "recipient"])
def test_non_admin_cannot_access_admin_page(client, role):
    sign_up(client, "Test User", "user@example.com", role)
    log_in(client, "user@example.com")

    response = client.get("/admin")

    assert response.status_code == 403


def test_admin_can_access_admin_page(client):
    sign_up(client, "Site Admin", "admin@example.com", "donor")

    run_sql(
        "UPDATE users SET role = 'admin' WHERE email = ?",
        ("admin@example.com",),
    )

    log_in(client, "admin@example.com")
    response = client.get("/admin")

    assert response.status_code == 200