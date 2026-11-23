from tests.helpers import log_in, run_sql, sign_up, user_id

# Dashboards, FB-E6 (FOOD-18): each person sees their own things and nobody else's.

ADD_LISTING = """
    INSERT INTO listings (donor_id, title, category, quantity, location, collection_deadline)
    VALUES (?, ?, 'bakery', 10, 'London', '2026-12-31')
"""


def test_dashboard_needs_you_to_be_logged_in(client):
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_donor_sees_their_own_listings_only(client):
    # FOOD-19
    sign_up(client, "Greens Cafe", "cafe@example.com", "donor")
    sign_up(client, "Corner Shop", "shop@example.com", "donor")
    run_sql(ADD_LISTING, (user_id("cafe@example.com"), "Surplus bread"))
    run_sql(ADD_LISTING, (user_id("shop@example.com"), "Tinned soup"))

    log_in(client, "cafe@example.com")
    page = client.get("/dashboard").get_data(as_text=True)
    assert "Surplus bread" in page
    assert "Tinned soup" not in page


def test_recipient_sees_their_own_collections_only(client):
    # FOOD-20
    sign_up(client, "Greens Cafe", "cafe@example.com", "donor")
    sign_up(client, "Hope Food Bank", "bank@example.com", "recipient")
    sign_up(client, "Other Charity", "other@example.com", "recipient")
    bread = run_sql(ADD_LISTING, (user_id("cafe@example.com"), "Surplus bread"))
    soup = run_sql(ADD_LISTING, (user_id("cafe@example.com"), "Tinned soup"))
    add_reservation = "INSERT INTO reservations (listing_id, recipient_id) VALUES (?, ?)"
    run_sql(add_reservation, (bread, user_id("bank@example.com")))
    run_sql(add_reservation, (soup, user_id("other@example.com")))

    log_in(client, "bank@example.com")
    page = client.get("/dashboard").get_data(as_text=True)
    assert "Surplus bread" in page
    assert "Tinned soup" not in page


def test_admin_is_sent_to_the_admin_page(client):
    sign_up(client, "Site Admin", "admin@example.com", "donor")
    run_sql("UPDATE users SET role = 'admin' WHERE email = ?", ("admin@example.com",))

    log_in(client, "admin@example.com")
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/admin")
