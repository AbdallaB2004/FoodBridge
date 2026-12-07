"""Tests for FB-E5 Integrity guards (Petru, FOOD-15).

FOOD-16: a listing can't be reserved twice.
FOOD-17: listings past their deadline expire automatically.
Each test gets a brand new temporary database. Run with:  python -m pytest
"""
import sqlite3
from datetime import date, timedelta

import pytest

from app import app, claim_listing, mark_expired

FUTURE = (date.today() + timedelta(days=7)).isoformat()
PAST = (date.today() - timedelta(days=1)).isoformat()
TODAY = date.today().isoformat()


@pytest.fixture
def client(tmp_path):
    """A fresh database with one donor (id 1) and two recipients (ids 2 and 3)."""
    db_path = tmp_path / "test.db"
    conn = sqlite3.connect(db_path)
    with open("schema.sql") as f:
        conn.executescript(f.read())
    conn.executemany(
        "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, 'x', ?)",
        [("Shop", "shop@test.com", "donor"),
         ("Charity A", "a@test.com", "recipient"),
         ("Charity B", "b@test.com", "recipient")],
    )
    conn.commit()
    conn.close()
    app.config.update(TESTING=True, DATABASE=str(db_path))
    with app.test_client() as test_client:
        yield test_client


def add_listing(deadline=FUTURE, status="available"):
    """Puts a listing straight into the test database and returns its id."""
    conn = sqlite3.connect(app.config["DATABASE"])
    cur = conn.execute(
        """INSERT INTO listings
           (donor_id, title, category, quantity, location, collection_deadline, status)
           VALUES (1, 'Bread', 'Bakery', 5, 'Leeds', ?, ?)""",
        (deadline, status),
    )
    conn.commit()
    conn.close()
    return cur.lastrowid


def rows(sql, args=()):
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    result = conn.execute(sql, args).fetchall()
    conn.close()
    return result


def status_of(listing_id):
    return rows("SELECT status FROM listings WHERE id = ?", (listing_id,))[0]["status"]


# ---------- FOOD-17: expiry ----------

def test_past_deadline_listing_expires(client):
    old = add_listing(deadline=PAST)
    with app.app_context():
        assert mark_expired() == 1
    assert status_of(old) == "expired"


def test_future_and_today_listings_stay_available(client):
    future = add_listing(deadline=FUTURE)
    today = add_listing(deadline=TODAY)
    with app.app_context():
        mark_expired()
    assert status_of(future) == "available"
    assert status_of(today) == "available"


def test_only_available_listings_expire(client):
    reserved = add_listing(deadline=PAST, status="reserved")
    collected = add_listing(deadline=PAST, status="collected")
    with app.app_context():
        mark_expired()
    assert status_of(reserved) == "reserved"
    assert status_of(collected) == "collected"


def test_expiry_happens_automatically_on_any_page(client):
    old = add_listing(deadline=PAST)
    client.get("/")  # just visiting any page should trigger it
    assert status_of(old) == "expired"


# ---------- FOOD-16: no double-booking ----------

def test_claim_reserves_an_available_listing(client):
    listing = add_listing()
    with app.test_request_context():
        reservation_id = claim_listing(listing, 2)
    assert reservation_id is not None
    assert status_of(listing) == "reserved"
    assert len(rows("SELECT * FROM reservations")) == 1


def test_second_claim_on_same_listing_fails(client):
    listing = add_listing()
    with app.test_request_context():
        first = claim_listing(listing, 2)
        second = claim_listing(listing, 3)
    assert first is not None
    assert second is None
    # Still exactly one reservation, and it belongs to the first charity.
    saved = rows("SELECT * FROM reservations")
    assert len(saved) == 1
    assert saved[0]["recipient_id"] == 2


def test_cannot_claim_past_deadline_listing(client):
    listing = add_listing(deadline=PAST)
    with app.test_request_context():
        assert claim_listing(listing, 2) is None
    assert rows("SELECT * FROM reservations") == []


def test_cannot_claim_missing_listing(client):
    with app.test_request_context():
        assert claim_listing(999, 2) is None


def test_database_blocks_two_active_reservations(client):
    # The unique index is the last safety net: even writing straight to the
    # database can't create a second active reservation for one listing.
    listing = add_listing()
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.execute("INSERT INTO reservations (listing_id, recipient_id) VALUES (?, 2)",
                 (listing,))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO reservations (listing_id, recipient_id) VALUES (?, 3)",
                     (listing,))
    conn.close()


def test_listing_can_be_reserved_again_after_cancel(client):
    # A cancelled reservation doesn't count, so the index allows a new one.
    listing = add_listing()
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.execute("""INSERT INTO reservations (listing_id, recipient_id, status)
                    VALUES (?, 2, 'cancelled')""", (listing,))
    conn.execute("INSERT INTO reservations (listing_id, recipient_id) VALUES (?, 3)",
                 (listing,))
    conn.commit()
    conn.close()
    assert len(rows("SELECT * FROM reservations")) == 2