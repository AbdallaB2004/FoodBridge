# Requirements

What FoodBridge has to do. Use this as the checklist when building and when
writing the report. IDs line up with the epics on the FOOD board.

## Functional

| ID | Epic | Requirement |
| --- | --- | --- |
| FR-01 | FB-E1 | Users register with name, email and password as a donor or recipient. Admin accounts are set up separately. |
| FR-02 | FB-E1 | Users log in and out, with a session kept on success. |
| FR-03 | FB-E2 | Donors create, edit and delete their own food listings (title, category, quantity, location, collection deadline). |
| FR-04 | FB-E3 | Anyone can browse available listings and filter by category and location. |
| FR-05 | FB-E4 | Recipients reserve an available listing to collect, and can cancel it. |
| FR-06 | FB-E5 | A listing cannot be reserved twice at once, and listings past their deadline expire automatically. |
| FR-07 | FB-E6 | A donor sees their listings by status; a recipient sees their scheduled collections. |
| FR-08 | FB-E7 | Admins see all users and donations, and a totals report. |
| FR-09 | FB-E1 | Users only see and change their own data. |
| FR-10 | all | Every action gives feedback with a flash message. |

## Non-functional

**Security**
- Passwords are hashed with Werkzeug, never stored or logged in plain text.
- All SQL uses parameterised `?` placeholders, no string building on user input.
- Routes that touch a user's data check the logged-in user.

**Usability**
- Responsive Bootstrap layout from mobile to desktop.
- Clear labels on inputs, and HTML5 validation (`required`, `minlength`).
- Flash messages separate success, warning and error.

**Reliability**
- Writes commit atomically; foreign keys (`PRAGMA foreign_keys = ON`) stop orphaned rows.
- Bad input or missing records redirect with a message instead of a crash.

**Maintainability**
- `app.py` is split into one section per epic, each headed with its owner.
- Descriptive names, short comments, parameterised queries throughout.

**Portability**
- Runs on Python 3.11+ on Windows, macOS and Linux. The database is one SQLite file.
