# Developer setup

Do this once when you first clone the repo.

## 1. Clone and enter

```bash
git clone https://github.com/AbdallaB2004/foodbridge.git
cd foodbridge
```

## 2. Virtual environment

Keeps this project's packages separate from everything else.

```bash
python -m venv .venv
.venv\Scripts\activate         # Windows (PowerShell: .venv\Scripts\Activate.ps1)
# source .venv/bin/activate    # macOS / Linux
```

You should see `(.venv)` at the start of your prompt. Activate it every time you
open a new terminal for this project. It's the most common thing people forget.

## 3. Install and build

```bash
pip install -r requirements.txt
python init_db.py
```

`init_db.py` creates `foodbridge.db`, a local SQLite file. It's git-ignored, so
everyone has their own. To wipe your data, run it again.

## 4. Run

```bash
python app.py
```

Open http://127.0.0.1:5000. Stop it with Ctrl+C.

## 5. Test accounts

Sign up on the site as a donor or a recipient to try each side. There's no admin
sign up on purpose. To get an admin account, register normally and then run:

```bash
python make_admin.py you@example.com
```

## Every time you sit down

```bash
git checkout main
git pull
git checkout -b feature/your-task        # e.g. feature/listings-form
# work, then:
git add .
git commit -m "add listings form"
git push -u origin feature/your-task
```

Open a pull request on the repo, get it reviewed, then merge. Delete the branch
after. Branch names: `feature/<short-name>`. Commit messages: lowercase, present
tense, short.

## Code rules worth remembering

Parameterised SQL:

```python
query_db("SELECT * FROM users WHERE email = ?", (email,))     # right
query_db(f"SELECT * FROM users WHERE email = '{email}'")      # wrong, injection risk
```

Hash passwords:

```python
from werkzeug.security import generate_password_hash, check_password_hash
password_hash = generate_password_hash(password)
```

Commit after any write (`execute_db` already commits for you).

## Common errors

| Error | Fix |
| --- | --- |
| `ModuleNotFoundError: flask` | Activate the venv, then `pip install -r requirements.txt` |
| `no such table` | You forgot `python init_db.py` |
| `TemplateNotFound` | Path must match `render_template`, e.g. `'listings/list.html'` |
| `BuildError` on `url_for` | The name is the function name, e.g. `'listings_list'` |
| Port 5000 in use | Close the other run, or change the port in `app.py` |
