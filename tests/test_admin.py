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


def test_admin_can_view_users_and_donations(client):
    # Create administrator, donor and recipient accounts
    sign_up(client, "Site Admin", "admin@example.com", "donor")
    sign_up(client, "London Cafe", "cafe@example.com", "donor")
    sign_up(client, "Food Bank", "bank@example.com", "recipient")

    # Give the administrator account admin privileges
    run_sql(
        "UPDATE users SET role = 'admin' WHERE email = ?",
        ("admin@example.com",),
    )

    # Create a food donation
    run_sql("""
        INSERT INTO listings
        (donor_id, title, category, quantity, location, collection_deadline)
        VALUES (
            (SELECT id FROM users WHERE email = ?),
            'Fresh Bread', 'bakery', 10, 'London',
            date('now', '+7 days')
        )
    """, ("cafe@example.com",))

    # Log in as administrator
    log_in(client, "admin@example.com")
    response = client.get("/admin")

    # Verify that users and donations are displayed
    assert response.status_code == 200
    assert b"London Cafe" in response.data
    assert b"Food Bank" in response.data
    assert b"Fresh Bread" in response.data