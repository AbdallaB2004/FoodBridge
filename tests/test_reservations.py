import app as foodbridge
from tests.helpers import log_in, run_sql, sign_up, user_id


# FB-E4 Reservations (FOOD-11)
def test_recipient_can_reserve_available_listing(client):
    # Create donor and recipient accounts
    sign_up(client, "Cafe", "cafe@example.com", "donor")
    sign_up(client, "Food Bank", "bank@example.com", "recipient")

    # Create an available food listing
    listing_id = run_sql("""
        INSERT INTO listings
        (donor_id, title, category, quantity, location, collection_deadline)
        VALUES (?, 'Bread', 'bakery', 10, 'London', date('now', '+7 days'))
    """, (user_id("cafe@example.com"),))

    # Log in as recipient and reserve the listing
    log_in(client, "bank@example.com")
    client.post(f"/listings/{listing_id}/reserve")

    # Check the reservation in the database
    with foodbridge.app.app_context():
        rows = foodbridge.query_db("""
            SELECT r.recipient_id, r.status, l.status AS listing_status
            FROM reservations r
            JOIN listings l ON l.id = r.listing_id
            WHERE r.listing_id = ?
        """, (listing_id,))

    # Verify that the reservation was successful
    assert len(rows) == 1
    assert rows[0]["recipient_id"] == user_id("bank@example.com")
    assert rows[0]["status"] == "reserved"
    assert rows[0]["listing_status"] == "reserved"