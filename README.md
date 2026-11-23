# FoodBridge

A web app that lets supermarkets, cafés and restaurants pass surplus food to local
charities before it goes to waste. It is built with Python and Flask, uses SQLite for
the data and Bootstrap for the look. Everything runs locally, so there is nothing to
host and nothing to pay for.

## Quick start

You need Python 3.11 or newer and Git.

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

pip install -r requirements.txt
python init_db.py             # builds foodbridge.db
python app.py                 # http://127.0.0.1:5000
```

There is nothing to configure. If you want a clean database, run `python init_db.py`
again, which wipes it and rebuilds it.

Sign up on the site as a donor or a recipient to try it. For an admin account, sign up
first and then run `python make_admin.py you@example.com`.

Run the tests with `pytest` and the style check with `ruff check .`

## Where to read what

| Doc | What's in it |
| --- | --- |
| `README.md` | This page |
| `TEAM_BRIEF.md` | Who is doing what, the sprints and the ground rules |
| `DEV_SETUP.md` | Setup, tests and the Git workflow, step by step |
| `REQUIREMENTS.md` | What the app has to do |

Our tasks live on the Jira board (project **FOOD**). The ticket numbers in the code
comments and commit messages point back to it.

## How the code is laid out

```
foodbridge/
  app.py            # the whole app, split into sections by owner
  schema.sql        # the 3 tables: users, listings, reservations
  init_db.py        # builds foodbridge.db from schema.sql
  make_admin.py     # turns an existing account into an admin
  templates/        # the pages (base.html is the shared layout)
  static/css/       # styling
  tests/            # pytest tests, one file per area
```

`app.py` is one file split into numbered sections. Each section has a heading with its
owner and Jira epic. Find your section, build your routes there and add your templates
under `templates/`. Accounts and Dashboards are already built, so use them as the
example to copy. The other sections are skeletons waiting for their owner.

## Who's doing what

| Section | Epic | Owner |
| --- | --- | --- |
| Accounts and login | FB-E1 (FOOD-2) | Abdalla |
| Listings | FB-E2 (FOOD-5) | Petru |
| Discovery and search | FB-E3 (FOOD-8) | Petru |
| Reservations | FB-E4 (FOOD-11) | Devidas |
| Integrity guards | FB-E5 (FOOD-15) | Petru |
| Dashboards | FB-E6 (FOOD-18) | Abdalla |
| Admin | FB-E7 (FOOD-21) | Devidas |
| Polish | FB-E8 (FOOD-24) | All three, see `TEAM_BRIEF.md` |

## House rules

- Use parameterised SQL every time (`?` placeholders, never f-strings on user input).
- Hash passwords with Werkzeug and never store the real one.
- Work on a branch per task, open a pull request and get it reviewed before it is merged. Nobody pushes straight to `main`.
- Add a test for what you build and make sure `pytest` passes before you open the pull request.
- Do not commit `foodbridge.db`. It is already in `.gitignore`.
