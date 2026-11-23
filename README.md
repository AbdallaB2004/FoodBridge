# FoodBridge

A web app so supermarkets, cafés and restaurants can pass surplus food to local
charities before it gets binned. Plain Python with Flask, SQLite for the data and
Bootstrap for the look. It runs locally, no accounts in the cloud, no cost.

## Quick start

You need Python 3.11+ and Git.

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

pip install -r requirements.txt
python init_db.py             # builds foodbridge.db
python app.py                 # http://127.0.0.1:5000
```

That's it, nothing to configure. If you want a clean database, run `python init_db.py`
again (it wipes and rebuilds).

Sign up on the site as a donor or recipient to try it. For an admin account, sign up
first and then run `python make_admin.py you@example.com`.

## Where to read what

| Doc | What's in it |
| --- | --- |
| `README.md` | This page |
| `TEAM_BRIEF.md` | Who's doing what, sprints, ground rules |
| `DEV_SETUP.md` | Setup and Git workflow, step by step |
| `REQUIREMENTS.md` | What the app has to do |

Jira board (our source of truth for tasks): project **FOOD** on Atlassian.

## How the code is laid out

```
foodbridge/
  app.py            # the whole app, split into sections by owner
  schema.sql        # the 3 tables: users, listings, reservations
  init_db.py        # builds foodbridge.db from schema.sql
  make_admin.py     # turns an existing account into an admin
  templates/        # the pages (base.html is the shared layout)
  static/css/       # styling
```

`app.py` is one file split into numbered sections, each headed with its owner and
Jira epic. Find your section, build your routes there, add your templates under
`templates/`. Accounts and Dashboards are done as worked examples; the rest are
skeletons waiting for their owner.

## Who's doing what

| Section | Epic | Owner |
| --- | --- | --- |
| Accounts / auth | FB-E1 (FOOD-2) | Abdalla |
| Listings | FB-E2 (FOOD-5) | Petru |
| Discovery / search | FB-E3 (FOOD-8) | Petru |
| Reservations | FB-E4 (FOOD-11) | Devidas |
| Integrity guards | FB-E5 (FOOD-15) | Petru |
| Dashboards | FB-E6 (FOOD-18) | Abdalla |
| Admin | FB-E7 (FOOD-21) | Devidas |

## House rules

- Parameterised SQL always (`?` placeholders, never f-strings on user input).
- Hash passwords with Werkzeug, never store the real one.
- Branch per task, open a pull request, someone reviews, then merge. No pushing straight to `main`.
- Don't commit `foodbridge.db`. It's already in `.gitignore`.
