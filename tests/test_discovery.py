"""Tests for FB-E3 Discovery and search (Petru, FOOD-8).

Each test gets a brand new temporary database. Run with:  pytest
"""
import sqlite3
from datetime import date, timedelta

import pytest

from app import app

FUTURE = (date.today() + timedelta(days=7)).isoformat()
PAST = (date.today() - timedelta(days=1)).isoformat()


@pytest.fixture
def client(tmp_path):
    """A test browser pointed at a fresh database with one donor in it."""
    db_path = tmp_path / "test.db"
    conn = sqlite3.connect(db_path)
    with open("schema.sql") as f:
        conn.executescript(f.read())
    # A donor to own the listings. The password doesn't matter here,
    # because these tests never log in: browsing is public.
    conn.execute(
        "INSERT INTO users (name, email, password_hash, role) "
        "VALUES ('Shop', 'shop@test.com', 'x', 'donor')"
    )
    conn.commit()
    conn.close()
    app.config.update(TESTING=True, DATABASE=str(db_path))
    with app.test_client() as test_client:
        yield test_client


def add_listing(title, category="Bakery", location="Leeds Centre",
                deadline=FUTURE, status="available"):
    """Puts a listing straight into the test database."""
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.execute(
        """INSERT INTO listings
           (donor_id, title, category, quantity, location, collection_deadline, status)
           VALUES (1, ?, ?, 5, ?, ?, ?)""",
        (title, category, location, deadline, status),
    )
    conn.commit()
    conn.close()


def test_anyone_can_browse_without_logging_in(client):
    add_listing("Bread rolls")
    response = client.get("/listings")
    assert response.status_code == 200
    assert b"Bread rolls" in response.data


def test_only_available_listings_are_shown(client):
    add_listing("Still here")
    add_listing("Already reserved", status="reserved")
    add_listing("Already collected", status="collected")
    response = client.get("/listings")
    assert b"Still here" in response.data
    assert b"Already reserved" not in response.data
    assert b"Already collected" not in response.data


def test_past_deadline_listings_are_hidden(client):
    add_listing("Fresh", deadline=FUTURE)
    add_listing("Too late", deadline=PAST)
    response = client.get("/listings")
    assert b"Fresh" in response.data
    assert b"Too late" not in response.data


def test_filter_by_category(client):
    add_listing("Bread rolls", category="Bakery")
    add_listing("Apples", category="Fruit")
    response = client.get("/listings?category=Fruit")
    assert b"Apples" in response.data
    assert b"Bread rolls" not in response.data


def test_filter_by_location_is_partial_and_ignores_case(client):
    add_listing("Bread rolls", location="Leeds City Centre")
    add_listing("Apples", location="York")
    response = client.get("/listings?location=leeds")
    assert b"Bread rolls" in response.data
    assert b"Apples" not in response.data


def test_both_filters_together(client):
    add_listing("Leeds bread", category="Bakery", location="Leeds")
    add_listing("Leeds apples", category="Fruit", location="Leeds")
    add_listing("York bread", category="Bakery", location="York")
    response = client.get("/listings?category=Bakery&location=leeds")
    assert b"Leeds bread" in response.data
    assert b"Leeds apples" not in response.data
    assert b"York bread" not in response.data


def test_no_matches_gives_a_message(client):
    add_listing("Bread rolls", category="Bakery")
    response = client.get("/listings?category=Fish")
    assert b"No listings match those filters." in response.data


def test_sql_injection_attempt_is_treated_as_plain_text(client):
    add_listing("Bread rolls")
    response = client.get("/listings?location=' OR '1'='1")
    assert response.status_code == 200
    assert b"Bread rolls" not in response.data