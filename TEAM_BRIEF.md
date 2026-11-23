# Team brief: FoodBridge

Short read before we start. It says what we're building and which bit is yours.

## What we're building

FoodBridge lets a donor (shop, café, restaurant) list surplus food, a recipient
(charity) reserve it to collect, and an admin keep an eye on things. Food has a
collection deadline, so expired listings drop out automatically. It runs locally
and we demo it by screen sharing.

## Stack

Python 3.11+, Flask, SQLite, Flask-Login for sessions, Werkzeug for password
hashing, Bootstrap 5 from a CDN for the UI. The only thing you install is on the
Python side (`pip install -r requirements.txt`).

## Sprints (from the FOOD board)

| Sprint | Theme | Main work |
| --- | --- | --- |
| 1 | Foundation | Accounts (FB-E1), Listings (FB-E2) |
| 2 | Core functionality | Discovery (FB-E3), Reservations (FB-E4) |
| 3 | Safety and oversight | Integrity (FB-E5), Dashboards (FB-E6), Admin (FB-E7) |

Each sprint also has an evidence task (FB-E0) for screenshots and notes for the report.

## Who's doing what

Owners match the Jira board.

**Abdalla (Scrum Master)**
- Accounts: register, log in, log out (FB-E1, FOOD-2)
- Dashboards: donor and recipient views (FB-E6, FOOD-18)
- Repo setup, base layout, PR reviews

**Petru**
- Listings: create, edit, delete (FB-E2, FOOD-5)
- Discovery: browse and search (FB-E3, FOOD-8)
- Integrity: block double-booking and expire old listings (FB-E5, FOOD-15)

**Devidas**
- Reservations: reserve and cancel (FB-E4, FOOD-11)
- Admin: view users and donations, totals report (FB-E7, FOOD-21)

## How to add your feature

Accounts in `app.py` is the worked example. Copy that shape:

1. Add your route under your section heading in `app.py`. Parameterised SQL. Filter by the logged-in user where it's their data.
2. Add the template under `templates/<your-area>/`. Extend `base.html`, use Bootstrap classes.
3. Try it yourself: add, edit, delete, and an error case.
4. Commit, push, open a PR, get it reviewed, merge.

## Definition of done

- Runs with no errors locally.
- You've actually used it (added, edited, deleted).
- PR reviewed and merged into `main`.

## House rules

1. Parameterised SQL always.
2. Hashed passwords only.
3. Pull `main` before branching.
4. No pushing straight to `main`, open a PR.
5. No `foodbridge.db` committed.
