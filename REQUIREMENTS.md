# Requirements

What FoodBridge has to do. Use this as the checklist while building and while writing
the report. The epics line up with the FOOD board.

## Functional

| ID | Epic | Requirement |
| --- | --- | --- |
| FR-01 | FB-E1 | Users register with name, email and password as a donor or recipient. Admin accounts are set up separately. |
| FR-02 | FB-E1 | Users log in and out, and a session is kept while they are logged in. |
| FR-03 | FB-E2 | Donors create, edit and delete their own food listings (title, category, quantity, location, collection deadline). |
| FR-04 | FB-E3 | Anyone can browse available listings and filter them by category and location. |
| FR-05 | FB-E4 | Recipients reserve an available listing for collection and can cancel it. |
| FR-06 | FB-E4 | Every listing has a status: available, reserved, collected or expired. |
| FR-07 | FB-E5 | A listing cannot be reserved twice at once, and listings past their deadline expire automatically. |
| FR-08 | FB-E6 | A donor sees their own listings and a recipient sees their scheduled collections. |
| FR-09 | FB-E7 | Admins see all users and donations, and a totals report. |
| FR-10 | all | Users only see and change their own data, and every action gives feedback with a message. |

## Optional (Sprint 4)

| ID | Epic | Requirement |
| --- | --- | --- |
| FR-11 | FB-E8 | Recipients get an email reminder before a collection is due. |
| FR-12 | FB-E8 | Donors see simple impact statistics for what they have donated. |

## Non-functional

**Security**
- Passwords are hashed with Werkzeug and are never stored or logged as plain text.
- All SQL uses parameterised `?` placeholders, with no string building on user input.
- Routes that touch a user's data check who is logged in.

**Usability**
- The Bootstrap layout works from mobile to desktop.
- Inputs have clear labels and HTML5 validation (`required`, `minlength`).
- Messages separate success, warning and error.

**Reliability**
- Writes are committed in one go, and foreign keys (`PRAGMA foreign_keys = ON`) stop orphaned rows.
- Bad input or a missing record leads to a message, not a crash.

**Testing**
- Every epic has tests in `tests/` that run with `pytest` against a temporary database.

**Maintainability**
- `app.py` is split into one section per epic, each with its owner in the heading.
- Names are descriptive, comments are short and every query is parameterised.

**Portability**
- It runs on Python 3.11+ on Windows, macOS and Linux. The database is a single SQLite file.
