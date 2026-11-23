"""Build the SQLite database. Run once before starting the app:

    python init_db.py
"""
import os
import sqlite3

DB_PATH = "foodbridge.db"
SCHEMA_PATH = "schema.sql"


def init_db():
    if os.path.exists(DB_PATH):
        if input(f"{DB_PATH} already exists. Recreate and wipe it? (y/N): ").lower() != "y":
            print("Left as is.")
            return
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    with open(SCHEMA_PATH) as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()
    print(f"Created {DB_PATH}.")


if __name__ == "__main__":
    init_db()
