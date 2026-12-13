"""FoodBridge, a surplus food redistribution app.

Run it:
    python init_db.py      first time, builds the database
    python app.py          starts the site at http://127.0.0.1:5000
    pytest                 runs the tests

app.py is split into sections, one per epic, each labelled with its owner and
Jira reference (board project FOOD). Accounts and Dashboards are built; the
rest are skeletons for their owners to fill in.
"""

import sqlite3

from flask import Flask, flash, g, redirect, render_template, request, url_for
from flask_login import (
    LoginManager, UserMixin, current_user, login_required, login_user, logout_user,
)
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)

# Simple config, nothing to set up. Flask needs a SECRET_KEY to sign the login
# cookie; this fixed value is fine for a local demo.
app.config["SECRET_KEY"] = "foodbridge-demo-key"
app.config["DATABASE"] = "foodbridge.db"
# sensible cookie defaults so the login session can't be read by scripts or
# sent from another site
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Please log in first."
login_manager.login_message_category = "warning"


# ============================================================================
# 1. DATABASE HELPERS  (shared)
# ============================================================================
# get_db gives you the connection for this request. query_db reads rows,
# execute_db writes and returns the new row's id.

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row  # rows behave like dicts, e.g. row["title"]
        g.db.execute("PRAGMA foreign_keys = ON;")
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query_db(query, args=(), one=False):
    cur = get_db().execute(query, args)
    rows = cur.fetchall()
    cur.close()
    return (rows[0] if rows else None) if one else rows


def execute_db(query, args=()):
    conn = get_db()
    cur = conn.execute(query, args)
    conn.commit()
    last_id = cur.lastrowid
    cur.close()
    return last_id


# ============================================================================
# 2. ACCOUNTS / AUTH  (Abdalla, FB-E1 / FOOD-2)
# ============================================================================
# Register, log in, log out. Flask-Login keeps track of who's signed in.

class User(UserMixin):
    def __init__(self, row):
        self.id = row["id"]
        self.name = row["name"]
        self.email = row["email"]
        self.role = row["role"]


@login_manager.user_loader
def load_user(user_id):
    row = query_db("SELECT * FROM users WHERE id = ?", (user_id,), one=True)
    return User(row) if row else None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    # FB-E1. Create a user with a hashed password, then send them to log in.
    # People sign up as a donor or recipient; admins are set with make_admin.py.
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "")

        if not name or "@" not in email or len(password) < 8 or role not in ("donor", "recipient"):
            flash("Please fill everything in. Password needs 8+ characters.", "danger")
            return render_template("auth/register.html", name=name, email=email, role=role)

        if query_db("SELECT id FROM users WHERE email = ?", (email,), one=True):
            flash("That email is already registered.", "danger")
            return render_template("auth/register.html", name=name, email=email, role=role)

        execute_db(
            "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
            (name, email, generate_password_hash(password), role),
        )
        flash("Account created. Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("auth/register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    # FB-E1. Check the email and password, then start a session.
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        row = query_db("SELECT * FROM users WHERE email = ?", (email,), one=True)
        if row and check_password_hash(row["password_hash"], password):
            login_user(User(row))
            return redirect(url_for("dashboard"))
        flash("Wrong email or password.", "danger")
        return render_template("auth/login.html", email=email)
    return render_template("auth/login.html")


@app.route("/logout")
@login_required
def logout():
    # FB-E1.
    logout_user()
    flash("Logged out.", "success")
    return redirect(url_for("index"))


# ============================================================================
# 3. LISTINGS  (Petru, FB-E2 / FOOD-5)
# ============================================================================
# Donors post surplus food and manage their own listings.

@app.route("/listings/add", methods=["GET", "POST"])
def listings_add():
    # FB-E2 (Petru, FOOD-5). Not built yet.
    if request.method == "POST":
        flash("Adding listings isn't built yet.", "warning")
    return render_template("listings/form.html", listing=None)


@app.route("/listings/<int:listing_id>/edit", methods=["GET", "POST"])
def listings_edit(listing_id):
    # FB-E2 (Petru, FOOD-5). Not built yet.
    if request.method == "POST":
        flash("Editing listings isn't built yet.", "warning")
    return render_template("listings/form.html", listing=None)


@app.route("/listings/<int:listing_id>/delete", methods=["POST"])
def listings_delete(listing_id):
    # FB-E2 (Petru, FOOD-5). Not built yet.
    flash("Deleting listings isn't built yet.", "warning")
    return redirect(url_for("dashboard"))


# ============================================================================
# 4. DISCOVERY / SEARCH  (Petru, FB-E3 / FOOD-8)
# ============================================================================
# Browsing and filtering what's available.

@app.route("/listings")
def listings_list():
    # FB-E3 (Petru, FOOD-8). Not built yet, so nothing shows here for now.
    listings = []
    return render_template("listings/list.html", listings=listings)


# ============================================================================
# 5. RESERVATIONS  (Devidas, FB-E4 / FOOD-11)
# ============================================================================
# A recipient claims a listing to collect, and can cancel it.

@app.route("/listings/<int:listing_id>/reserve", methods=["POST"])
@login_required
def reserve(listing_id):
    # Only recipients can reserve donations
    if current_user.role != "recipient":
        return "Only recipients can reserve food.", 403

    with get_db() as db:
        # Reserve an available listing before its deadline
        result = db.execute("""
            UPDATE listings SET status = 'reserved'
            WHERE id = ? AND status = 'available'
            AND date(collection_deadline) >= date('now')
        """, (listing_id,))

        # Check whether the listing was available
        if result.rowcount != 1:
            flash("This listing is unavailable or expired.", "warning")
            return redirect(url_for("listings_list"))

        # Save the reservation in the database
        db.execute("""
            INSERT INTO reservations (listing_id, recipient_id)
            VALUES (?, ?)
        """, (listing_id, current_user.id))

    flash("Reservation confirmed.", "success")
    return redirect(url_for("dashboard"))

@app.route("/reservations/<int:reservation_id>/cancel", methods=["POST"])
@login_required
def cancel_reservation(reservation_id):
    # Only recipients can cancel reservations
    if current_user.role != "recipient":
        return "Only recipients can cancel reservations.", 403

    with get_db() as db:
        # Cancel only the recipient's own active reservation
        result = db.execute("""
            UPDATE reservations
            SET status = 'cancelled'
            WHERE id = ? AND recipient_id = ?
            AND status = 'reserved'
        """, (reservation_id, current_user.id))

        # Check whether cancellation was successful
        if result.rowcount != 1:
            flash("Unable to cancel this reservation.", "warning")
            return redirect(url_for("dashboard"))

        # Make the listing available again unless expired
        db.execute("""
            UPDATE listings
            SET status = CASE
                WHEN date(collection_deadline) >= date('now')
                THEN 'available'
                ELSE 'expired'
            END
            WHERE id = (
                SELECT listing_id FROM reservations WHERE id = ?
            )
            AND status = 'reserved'
        """, (reservation_id,))

    flash("Reservation cancelled successfully.", "success")
    return redirect(url_for("dashboard"))

@app.route("/reservations/<int:reservation_id>/collect", methods=["POST"])
@login_required
def mark_collected(reservation_id):
    # Only donors can confirm collection
    if current_user.role != "donor":
        return "Only donors can confirm collection.", 403

    with get_db() as db:
        # Check ownership, reservation status and deadline
        result = db.execute("""
            UPDATE listings SET status = 'collected'
            WHERE donor_id = ? AND status = 'reserved'
              AND date(collection_deadline) >= date('now')
              AND id = (
                  SELECT listing_id FROM reservations
                  WHERE id = ? AND status = 'reserved'
              )
        """, (current_user.id, reservation_id))

        # Check whether collection was successful
        if result.rowcount != 1:
            flash("Unable to confirm this collection.", "warning")
            return redirect(url_for("dashboard"))

        # Update the reservation status
        db.execute("""
            UPDATE reservations SET status = 'collected'
            WHERE id = ?
        """, (reservation_id,))

    flash("Collection confirmed.", "success")
    return redirect(url_for("dashboard"))


# ============================================================================
# 6. INTEGRITY GUARDS  (Petru, FB-E5 / FOOD-15)
# ============================================================================
# No double-booking a listing (FOOD-16), expired food drops out (FOOD-17).

def mark_expired():
    # FB-E5 (Petru, FOOD-17). Not built yet. The no-double-booking rule is
    # FOOD-16, enforced inside the reserve route.
    raise NotImplementedError


# ============================================================================
# 7. DASHBOARDS  (Abdalla, FB-E6 / FOOD-18)
# ============================================================================
# A donor sees their listings (FOOD-19); a recipient sees their collections
# (FOOD-20).

@app.route("/dashboard")
@login_required
def dashboard():
    # FB-E6. Donors see their own listings (FOOD-19); recipients see their
    # collections (FOOD-20); admins go to the admin page.
    if current_user.role == "donor":
        listings = query_db(
            "SELECT * FROM listings WHERE donor_id = ? ORDER BY created_at DESC",
            (current_user.id,),
        )
        return render_template("dashboard_donor.html", listings=listings)
    if current_user.role == "recipient":
        collections = query_db(
            """
            SELECT r.id AS reservation_id, r.status AS reservation_status,
                   l.title, l.category, l.location, l.collection_deadline
            FROM reservations r
            JOIN listings l ON l.id = r.listing_id
            WHERE r.recipient_id = ?
            ORDER BY l.collection_deadline
            """,
            (current_user.id,),
        )
        return render_template("dashboard_recipient.html", collections=collections)
    return redirect(url_for("admin"))


# ============================================================================
# 8. ADMIN  (Devidas, FB-E7 / FOOD-21)
# ============================================================================
# All users and donations (FOOD-22), and a totals report (FOOD-23).

@app.route("/admin")
def admin():
    # FB-E7 (Devidas). Not built yet. Covers the users/donations view (FOOD-22)
    # and the totals report (FOOD-23).
    return render_template("admin.html")


# ============================================================================
# 9. POLISH  (FB-E8 / FOOD-24, Sprint 4)
# ============================================================================
# Optional extras for once the core flow works. Usability fixes from pilot
# feedback (Devidas, FOOD-25) are changes to existing pages, so no stub here.

def send_collection_reminders():
    # FB-E8 (Abdalla, FOOD-26). Not built yet. Emails recipients about
    # collections that are due soon, so it needs reservations (FB-E4) first.
    raise NotImplementedError


def donor_impact_stats(donor_id):
    # FB-E8 (Petru, FOOD-27). Not built yet. Totals for one donor, such as how
    # much of what they listed was collected.
    raise NotImplementedError


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(e):
    return render_template("_error.html", code=404, message="Page not found."), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("_error.html", code=500, message="Something went wrong."), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
