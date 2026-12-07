"""Tests for FB-E2 Listings (Petru, FOOD-5).

Each test gets a brand new temporary database, so they never touch
foodbridge.db and never affect each other. Run with:  pytest
"""
import sqlite3
from datetime import date, timedelta

import pytest

from app import app

# A deadline a week from now, so it always counts as "in the future".
FUTURE = (date.today() + timedelta(days=7)).isoformat()
PAST = (date.today() - timedelta(days=1)).isoformat()


@pytest.fixture
def client(tmp_path):
    """A test browser pointed at a fresh, empty database."""
    db_path = tmp_path / "test.db"
    with open("schema.sql") as f:
        conn = sqlite3.connect(db_path)
        conn.executescript(f.read())
        conn.close()
    app.config.update(TESTING=True, DATABASE=str(db_path))
    with app.test_client() as test_client:
        yield test_client


# ---------- small helpers so the tests read clearly ----------

def sign_up_and_log_in(client, email, role="donor"):
    client.post("/register", data={
        "name": "Test", "email": email, "password": "password123", "role": role,
    })
    client.post("/login", data={"email": email, "password": "password123"})


def log_out(client):
    client.get("/logout")


def listing_form(**changes):
    """A valid form, with any field overridable, e.g. listing_form(quantity=0)."""
    form = {
        "title": "Bread rolls", "category": "Bakery", "quantity": "20",
        "location": "High St", "collection_deadline": FUTURE,
    }
    form.update(changes)
    return form


def rows(sql, args=()):
    """Reads straight from the test database to check what really got saved."""
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    result = conn.execute(sql, args).fetchall()
    conn.close()
    return result


# ---------- adding ----------

def test_donor_can_add_listing(client):
    sign_up_and_log_in(client, "shop@test.com")
    response = client.post("/listings/add", data=listing_form(), follow_redirects=True)
    assert b"Listing added." in response.data
    saved = rows("SELECT * FROM listings")
    assert len(saved) == 1
    assert saved[0]["title"] == "Bread rolls"
    assert saved[0]["status"] == "available"


def test_bad_input_is_rejected_with_messages(client):
    sign_up_and_log_in(client, "shop@test.com")
    response = client.post("/listings/add", data=listing_form(
        title="", quantity="abc", collection_deadline=PAST,
    ))
    assert b"Give the listing a title." in response.data
    assert b"Quantity must be a whole number." in response.data
    assert b"can&#39;t be in the past" in response.data
    assert rows("SELECT * FROM listings") == []


def test_zero_quantity_is_rejected(client):
    sign_up_and_log_in(client, "shop@test.com")
    client.post("/listings/add", data=listing_form(quantity="0"))
    assert rows("SELECT * FROM listings") == []


def test_recipient_cannot_add_listing(client):
    sign_up_and_log_in(client, "charity@test.com", role="recipient")
    client.post("/listings/add", data=listing_form())
    assert rows("SELECT * FROM listings") == []


def test_logged_out_user_is_sent_to_login(client):
    response = client.post("/listings/add", data=listing_form())
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


# ---------- editing ----------

def test_donor_can_edit_own_listing(client):
    sign_up_and_log_in(client, "shop@test.com")
    client.post("/listings/add", data=listing_form())
    response = client.post("/listings/1/edit", data=listing_form(title="Croissants"),
                           follow_redirects=True)
    assert b"Listing updated." in response.data
    assert rows("SELECT title FROM listings")[0]["title"] == "Croissants"


def test_donor_cannot_edit_someone_elses_listing(client):
    sign_up_and_log_in(client, "shop@test.com")
    client.post("/listings/add", data=listing_form())
    log_out(client)
    sign_up_and_log_in(client, "other@test.com")
    response = client.post("/listings/1/edit", data=listing_form(title="Hacked"),
                           follow_redirects=True)
    assert b"wasn&#39;t found" in response.data
    assert rows("SELECT title FROM listings")[0]["title"] == "Bread rolls"


def test_reserved_listing_cannot_be_edited(client):
    sign_up_and_log_in(client, "shop@test.com")
    client.post("/listings/add", data=listing_form())
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.execute("UPDATE listings SET status = 'reserved' WHERE id = 1")
    conn.commit()
    conn.close()
    client.post("/listings/1/edit", data=listing_form(title="Changed"))
    assert rows("SELECT title FROM listings")[0]["title"] == "Bread rolls"


# ---------- deleting ----------

def test_donor_can_delete_own_listing(client):
    sign_up_and_log_in(client, "shop@test.com")
    client.post("/listings/add", data=listing_form())
    response = client.post("/listings/1/delete", follow_redirects=True)
    assert b"Listing deleted." in response.data
    assert rows("SELECT * FROM listings") == []


def test_donor_cannot_delete_someone_elses_listing(client):
    sign_up_and_log_in(client, "shop@test.com")
    client.post("/listings/add", data=listing_form())
    log_out(client)
    sign_up_and_log_in(client, "other@test.com")
    client.post("/listings/1/delete")
    assert len(rows("SELECT * FROM listings")) == 1


def test_listing_with_reservation_cannot_be_deleted(client):
    sign_up_and_log_in(client, "shop@test.com")
    client.post("/listings/add", data=listing_form())
    log_out(client)
    sign_up_and_log_in(client, "charity@test.com", role="recipient")
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.execute("INSERT INTO reservations (listing_id, recipient_id) VALUES (1, 2)")
    conn.commit()
    conn.close()
    log_out(client)
    client.post("/login", data={"email": "shop@test.com", "password": "password123"})
    response = client.post("/listings/1/delete", follow_redirects=True)
    assert b"has reservations" in response.data
    assert len(rows("SELECT * FROM listings")) == 1