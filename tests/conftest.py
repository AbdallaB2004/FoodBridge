import os
import sqlite3
import tempfile

import pytest

import app as foodbridge

SCHEMA = os.path.join(os.path.dirname(os.path.dirname(__file__)), "schema.sql")


@pytest.fixture
def client():
    # Each test gets its own empty database, deleted afterwards, so the tests
    # never touch your real foodbridge.db. Ask for it by naming `client` as an
    # argument in your test.
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    conn = sqlite3.connect(path)
    with open(SCHEMA) as f:
        conn.executescript(f.read())
    conn.close()

    real_database = foodbridge.app.config["DATABASE"]
    foodbridge.app.config.update(TESTING=True, DATABASE=path)
    with foodbridge.app.test_client() as test_client:
        yield test_client
    foodbridge.app.config["DATABASE"] = real_database
    os.remove(path)
