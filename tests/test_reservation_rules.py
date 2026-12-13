import pytest
import app as foodbridge
from tests.helpers import log_in, run_sql, sign_up, user_id


# FB-E4 Reservation validation and permission tests (FOOD-11)
@pytest.mark.parametrize("action, role, days", [
    ("reserve", "donor", "+7 days"),
    ("reserve", "recipient", "-1 day"),
    ("duplicate", "recipient", "+7 days"),
    ("cancel", "recipient", "+7 days"),
    ("collect", "donor", "+7 days"),
    ("collect", "owner", "-1 day"),
])
def test_block_invalid_action(client, action, role, days):
    # Create donor and recipient accounts
    sign_up(client, "Cafe", "cafe@example.com", "donor")
    sign_up(client, "Bank", "bank@example.com", "recipient")

    # Create a listing with the required status and deadline
    status = "available" if action == "reserve" else "reserved"

    listing = run_sql("""
        INSERT INTO listings
        (donor_id, title, category, quantity, location, collection_deadline, status)
        VALUES (?, 'Bread', 'bakery', 10, 'London', date('now', ?), ?)
    """, (user_id("cafe@example.com"), days, status))

    # Create an existing reservation where required
    expected = []

    if status == "reserved":
        bank = user_id("bank@example.com")
        rid = run_sql(
            "INSERT INTO reservations (listing_id, recipient_id) VALUES (?, ?)",
            (listing, bank),
        )
        expected = [(rid, bank, "reserved")]

    # Log in as the listing owner or another user
    if role == "owner":
        log_in(client, "cafe@example.com")
    else:
        sign_up(client, "Other", "other@example.com", role)
        log_in(client, "other@example.com")

    # Attempt the invalid action
    if action in ("reserve", "duplicate"):
        client.post(f"/listings/{listing}/reserve")
    else:
        client.post(f"/reservations/{rid}/{action}")

    # Check the database after the attempted action
    with foodbridge.app.app_context():
        rows = foodbridge.query_db(
            "SELECT id, recipient_id, status FROM reservations WHERE listing_id = ?",
            (listing,),
        )
        item = foodbridge.query_db(
            "SELECT status FROM listings WHERE id = ?", (listing,), one=True
        )

    # Verify that no unauthorised reservation changes occurred
    assert [tuple(row) for row in rows] == expected
    assert item["status"] in ([status, "expired"] if days == "-1 day" else [status])