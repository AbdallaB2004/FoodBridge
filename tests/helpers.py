import app as foodbridge

# Small shortcuts the tests share. Import what you need:
#     from tests.helpers import sign_up, log_in, run_sql


def sign_up(client, name, email, role, password="password123"):
    return client.post(
        "/register",
        data={"name": name, "email": email, "password": password, "role": role},
    )


def log_in(client, email, password="password123"):
    return client.post("/login", data={"email": email, "password": password})


def run_sql(sql, args=()):
    # Sets up a row a test needs (a listing, a reservation) without going
    # through pages that might not be built yet. Returns the new row's id.
    with foodbridge.app.app_context():
        return foodbridge.execute_db(sql, args)


def user_id(email):
    with foodbridge.app.app_context():
        return foodbridge.query_db("SELECT id FROM users WHERE email = ?", (email,), one=True)["id"]
