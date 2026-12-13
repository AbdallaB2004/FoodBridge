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

def test_recipient_can_cancel_own_reservation(client):
    # Create donor and recipient accounts
    sign_up(client, "Cafe", "cafe@example.com", "donor")
    sign_up(client, "Food Bank", "bank@example.com", "recipient")

    # Create a reserved food listing
    listing_id = run_sql("""
        INSERT INTO listings
        (donor_id, title, category, quantity, location, collection_deadline, status)
        VALUES (?, 'Bread', 'bakery', 10, 'London', date('now', '+7 days'), 'reserved')
    """, (user_id("cafe@example.com"),))

    # Create an existing reservation
    reservation_id = run_sql(
        "INSERT INTO reservations (listing_id, recipient_id) VALUES (?, ?)",
        (listing_id, user_id("bank@example.com")),
    )

    # Log in and cancel the reservation
    log_in(client, "bank@example.com")
    client.post(f"/reservations/{reservation_id}/cancel")

    # Check the updated database records
    with foodbridge.app.app_context():
        row = foodbridge.query_db("""
            SELECT r.status AS reservation_status, l.status AS listing_status
            FROM reservations r JOIN listings l ON l.id = r.listing_id
            WHERE r.id = ?
        """, (reservation_id,), one=True)

    # Verify cancellation and listing availability
    assert row is not None
    assert row["reservation_status"] == "cancelled"
    assert row["listing_status"] == "available"

def test_donor_can_confirm_collection(client):
    # Create donor and recipient accounts
    sign_up(client, "Cafe", "cafe@example.com", "donor")
    sign_up(client, "Food Bank", "bank@example.com", "recipient")

    # Create a reserved food listing
    listing_id = run_sql("""
        INSERT INTO listings
        (donor_id, title, category, quantity, location, collection_deadline, status)
        VALUES (?, 'Bread', 'bakery', 10, 'London', date('now', '+7 days'), 'reserved')
    """, (user_id("cafe@example.com"),))

    # Create an existing reservation
    reservation_id = run_sql(
        "INSERT INTO reservations (listing_id, recipient_id) VALUES (?, ?)",
        (listing_id, user_id("bank@example.com")),
    )

    # Log in as donor and confirm collection
    log_in(client, "cafe@example.com")
    client.post(f"/reservations/{reservation_id}/collect")

    # Check the updated database records
    with foodbridge.app.app_context():
        row = foodbridge.query_db("""
            SELECT r.status AS reservation_status, l.status AS listing_status
            FROM reservations r JOIN listings l ON l.id = r.listing_id
            WHERE r.id = ?
        """, (reservation_id,), one=True)

    # Verify successful collection
    assert row is not None
    assert row["reservation_status"] == "collected"
    assert row["listing_status"] == "collected"