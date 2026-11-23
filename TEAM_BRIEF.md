# Team brief: FoodBridge

A short read before we start. It covers what we are building and which part is yours.

## What we're building

FoodBridge lets a donor (a shop, café or restaurant) list surplus food, lets a recipient
(a charity) reserve it for collection, and gives an admin an overview of everything.
Every listing has a collection deadline, so expired listings need to drop out
automatically. The app runs locally and we demo it by sharing a screen.

## Stack

Python 3.11+, Flask, SQLite, Flask-Login for sessions, Werkzeug for password hashing
and Bootstrap 5 from a CDN for the interface. Tests run with pytest. The only install
is on the Python side (`pip install -r requirements.txt`).

## Sprints

These match the FOOD board.

| Sprint | Theme | Main work |
| --- | --- | --- |
| 1 | Foundation | Accounts (FB-E1), Listings (FB-E2) |
| 2 | Core functionality | Discovery (FB-E3), Reservations (FB-E4) |
| 3 | Safety and oversight | Integrity (FB-E5), Dashboards (FB-E6), Admin (FB-E7) |
| 4 | Polish | FB-E8: usability fixes, collection reminders, donor impact statistics |

Every sprint also has an evidence task (FB-E0) for the screenshots and notes we need for
the reports. Take them during the sprint, as they cannot be recreated afterwards.

## Who's doing what

The owners match the Jira board.

**Abdalla (Scrum Master)**
- Accounts: sign up, log in, log out (FB-E1, FOOD-2). Built.
- Dashboards: the donor and recipient views (FB-E6, FOOD-18). Built.
- Collection reminders by email (FOOD-26, Sprint 4)
- Repo setup, the base layout and pull request reviews

**Petru (Product Owner)**
- Listings: create, edit and delete (FB-E2, FOOD-5)
- Discovery: browse and search (FB-E3, FOOD-8)
- Integrity: block double booking and expire old listings (FB-E5, FOOD-15)
- Donor impact statistics (FOOD-27, Sprint 4)

**Devidas**
- Reservations: reserve, cancel and mark as collected (FB-E4, FOOD-11)
- Admin: the view of all users and donations, and the totals report (FB-E7, FOOD-21)
- Usability fixes from pilot feedback (FOOD-25, Sprint 4)

## How to add your feature

Accounts in `app.py` is the worked example, so copy its shape:

1. Add your route under your section heading in `app.py`. Use parameterised SQL and filter by the logged-in user wherever the data belongs to them.
2. Add the template under `templates/<your-area>/`. Extend `base.html` and use Bootstrap classes.
3. Add a test in `tests/`. `test_accounts.py` shows how, and `tests/helpers.py` has shortcuts for signing up, logging in and adding rows.
4. Try it yourself in the browser: add, edit, delete and one case that should fail.
5. Commit with the ticket number in the message, push, open a pull request and get it reviewed.

## Definition of done

- It runs locally with no errors.
- It has a test and `pytest` passes.
- You have used it yourself in the browser.
- The pull request has been reviewed and merged into `main`.
- The Jira ticket has been moved to Done.

## House rules

1. Parameterised SQL every time.
2. Hashed passwords only.
3. Pull `main` before you start a branch.
4. Nobody pushes straight to `main`. Open a pull request.
5. `foodbridge.db` is never committed.
