"""Give an existing account the admin role. Register on the site first, then:

    python make_admin.py someone@example.com
"""
import os
import sqlite3
import sys

DB_PATH = "foodbridge.db"


def make_admin(email):
    if not os.path.exists(DB_PATH):
        print(f"{DB_PATH} not found. Run python init_db.py first.")
        return
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute(
        "UPDATE users SET role = 'admin' WHERE email = ?", (email.strip().lower(),)
    )
    conn.commit()
    conn.close()
    if cur.rowcount:
        print(f"{email} is now an admin.")
    else:
        print(f"No account found for {email}. Register it on the site first.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python make_admin.py someone@example.com")
    else:
        make_admin(sys.argv[1])
