-- FoodBridge database. `python init_db.py` runs this to build foodbridge.db.
-- Need a new column or table? Add it here and re-run init_db.

DROP TABLE IF EXISTS reservations;
DROP TABLE IF EXISTS listings;
DROP TABLE IF EXISTS users;

-- app users. role decides what they can do: donor / recipient / admin
CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('donor', 'recipient', 'admin')),
    created_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- surplus food a donor lists. status: available -> reserved -> collected, or expired
CREATE TABLE listings (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_id            INTEGER NOT NULL REFERENCES users(id),
    title               TEXT NOT NULL,
    category            TEXT NOT NULL,
    quantity            INTEGER NOT NULL,
    location            TEXT NOT NULL,
    collection_deadline TEXT NOT NULL,                 -- ISO date, e.g. 2026-12-01
    status              TEXT NOT NULL DEFAULT 'available'
                        CHECK (status IN ('available', 'reserved', 'collected', 'expired')),
    created_at          TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- a recipient claiming a listing to collect
CREATE TABLE reservations (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    listing_id   INTEGER NOT NULL REFERENCES listings(id),
    recipient_id INTEGER NOT NULL REFERENCES users(id),
    status       TEXT NOT NULL DEFAULT 'reserved'
                 CHECK (status IN ('reserved', 'collected', 'cancelled')),
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- TODO Petru (FB-E5 Integrity, FOOD-16): uncomment when you build the guards -
-- this stops a listing ever having two active reservations at once, as a
-- database-level safety net on top of the check in the reserve route.
-- CREATE UNIQUE INDEX ux_one_active_reservation
--     ON reservations (listing_id)
--     WHERE status = 'reserved';
