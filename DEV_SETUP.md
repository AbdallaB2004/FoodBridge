# Developer setup

Follow this once when you first clone the repo.

## 1. Clone and enter

```bash
git clone https://github.com/AbdallaB2004/foodbridge.git
cd foodbridge
```

## 2. Virtual environment

This keeps the project's packages separate from everything else on your machine.

```bash
python -m venv .venv
.venv\Scripts\activate         # Windows (PowerShell: .venv\Scripts\Activate.ps1)
# source .venv/bin/activate    # macOS / Linux
```

You should see `(.venv)` at the start of your prompt. Activate it every time you open a
new terminal for this project, as this is the step people forget most often.

## 3. Install and build

```bash
pip install -r requirements.txt
python init_db.py
```

`init_db.py` creates `foodbridge.db`, which is a local SQLite file. It is ignored by
Git, so everyone has their own copy. To wipe your data, run it again.

## 4. Run

```bash
python app.py
```

Open http://127.0.0.1:5000. Stop it with Ctrl+C.

## 5. Test accounts

Sign up on the site as a donor or a recipient to try each side. There is no admin sign
up on purpose. To get an admin account, register normally and then run:

```bash
python make_admin.py you@example.com
```

## 6. Tests

```bash
pytest            # runs everything in tests/
ruff check .      # style check
```

The tests use their own temporary database, so they never touch your `foodbridge.db`.
When you build a feature, add a test file for it. A good way to work is to write the
test first, watch it fail, then write the code until it passes. Take a screenshot of
the failing run and the passing run, as we need those for the report.

## Every time you sit down

```bash
git checkout main
git pull
git checkout -b feature/your-task        # for example feature/listings-form
# work, then:
pytest
git add .
git commit -m "FB-E2 Listings: add listing form (FOOD-5)"
git push -u origin feature/your-task
```

Open a pull request on GitHub, get it reviewed and then merge it. Delete the branch
afterwards. Start each commit message with the epic and end it with the ticket number,
so the history lines up with the Jira board.

## Code rules worth remembering

Parameterised SQL:

```python
query_db("SELECT * FROM users WHERE email = ?", (email,))     # right
query_db(f"SELECT * FROM users WHERE email = '{email}'")      # wrong, injection risk
```

Hashed passwords:

```python
from werkzeug.security import generate_password_hash, check_password_hash
password_hash = generate_password_hash(password)
```

`execute_db` already commits for you after a write.

## Common errors

| Error | Fix |
| --- | --- |
| `ModuleNotFoundError: flask` | Activate the venv, then `pip install -r requirements.txt` |
| `no such table` | You have not run `python init_db.py` yet |
| `TemplateNotFound` | The path must match `render_template`, for example `'listings/list.html'` |
| `BuildError` on `url_for` | The name is the function name, for example `'listings_list'` |
| Port 5000 in use | Close the other run, or change the port at the bottom of `app.py` |
