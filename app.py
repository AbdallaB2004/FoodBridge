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
from datetime import date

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

def donor_only():
    """Checks the logged-in user is a donor.

    Returns None if they are, so the route can carry on. If they are not,
    it returns a redirect to the dashboard with a warning, and the route
    should send that straight back. @login_required has already made sure
    someone is logged in before this runs.
    """
    if current_user.role != "donor":
        flash("Only donors can manage listings.", "warning")
        return redirect(url_for("dashboard"))
    return None


def get_own_listing(listing_id):
    """Fetches one listing, but only if it belongs to the logged-in donor.

    Filtering on donor_id inside the SQL means another donor's listing
    simply comes back as None, the same as a listing that doesn't exist.
    That way we never reveal whether someone else's listing ID is real.
    """
    return query_db(
        "SELECT * FROM listings WHERE id = ? AND donor_id = ?",
        (listing_id, current_user.id),
        one=True,
    )


def read_listing_form():
    """Reads the listing form and checks every field.

    Returns two things:
      - data:   a dict of the cleaned-up values (so the form can be refilled
                if something is wrong and the donor doesn't lose their typing)
      - errors: a list of plain-English problems. Empty means all good.
    """
    data = {
        "title": request.form.get("title", "").strip(),
        "category": request.form.get("category", "").strip(),
        "quantity": request.form.get("quantity", "").strip(),
        "location": request.form.get("location", "").strip(),
        "collection_deadline": request.form.get("collection_deadline", "").strip(),
    }
    errors = []

    # Text fields just need to be filled in.
    if not data["title"]:
        errors.append("Give the listing a title.")
    if not data["category"]:
        errors.append("Pick a category.")
    if not data["location"]:
        errors.append("Say where the food can be collected from.")

    # Quantity has to be a whole number above zero. int() fails on things
    # like "abc" or "2.5", so we catch that rather than letting it crash.
    try:
        quantity = int(data["quantity"])
        if quantity < 1:
            errors.append("Quantity must be at least 1.")
        else:
            data["quantity"] = quantity
    except ValueError:
        errors.append("Quantity must be a whole number.")

    # The deadline must be a real date (YYYY-MM-DD, which is what an HTML
    # date input sends) and can't already be in the past. Today is allowed.
    try:
        deadline = date.fromisoformat(data["collection_deadline"])
        if deadline < date.today():
            errors.append("The collection deadline can't be in the past.")
    except ValueError:
        errors.append("Enter the collection deadline as a date.")

    return data, errors


@app.route("/listings/add", methods=["GET", "POST"])
@login_required
def listings_add():
    # FB-E2 (Petru, FOOD-5). A donor creates a new listing.
    not_allowed = donor_only()
    if not_allowed:
        return not_allowed

    if request.method == "POST":
        data, errors = read_listing_form()
        if errors:
            # Show every problem at once, then refill the form with what
            # they typed so they only have to fix the wrong bits.
            for error in errors:
                flash(error, "danger")
            return render_template("listings/form.html", listing=data)

        # donor_id comes from the session, never from the form, so nobody
        # can create a listing in someone else's name. status and
        # created_at fill themselves in from the schema defaults.
        execute_db(
            """
            INSERT INTO listings
                (donor_id, title, category, quantity, location, collection_deadline)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (current_user.id, data["title"], data["category"], data["quantity"],
             data["location"], data["collection_deadline"]),
        )
        flash("Listing added.", "success")
        return redirect(url_for("dashboard"))

    # GET: show an empty form.
    return render_template("listings/form.html", listing=None)


@app.route("/listings/<int:listing_id>/edit", methods=["GET", "POST"])
@login_required
def listings_edit(listing_id):
    # FB-E2 (Petru, FOOD-5). A donor changes one of their own listings.
    not_allowed = donor_only()
    if not_allowed:
        return not_allowed

    listing = get_own_listing(listing_id)
    if listing is None:
        flash("That listing wasn't found.", "danger")
        return redirect(url_for("dashboard"))

    # Once a charity has reserved it (or it's collected or expired), the
    # details are locked, so the charity doesn't turn up for something
    # that changed under them.
    if listing["status"] != "available":
        flash("Only available listings can be edited.", "warning")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        data, errors = read_listing_form()
        if errors:
            for error in errors:
                flash(error, "danger")
            # Keep the id in the dict so the form posts back to this listing.
            data["id"] = listing_id
            return render_template("listings/form.html", listing=data)

        # The "AND donor_id = ?" is a second safety net on top of the
        # ownership check above.
        execute_db(
            """
            UPDATE listings
            SET title = ?, category = ?, quantity = ?, location = ?,
                collection_deadline = ?
            WHERE id = ? AND donor_id = ?
            """,
            (data["title"], data["category"], data["quantity"], data["location"],
             data["collection_deadline"], listing_id, current_user.id),
        )
        flash("Listing updated.", "success")
        return redirect(url_for("dashboard"))

    # GET: show the form already filled in with the current values.
    return render_template("listings/form.html", listing=listing)


@app.route("/listings/<int:listing_id>/delete", methods=["POST"])
@login_required
def listings_delete(listing_id):
    # FB-E2 (Petru, FOOD-5). A donor removes one of their own listings.
    # This is POST-only, so a stray link or page preload can't delete anything.
    not_allowed = donor_only()
    if not_allowed:
        return not_allowed

    listing = get_own_listing(listing_id)
    if listing is None:
        flash("That listing wasn't found.", "danger")
        return redirect(url_for("dashboard"))

    # If any reservation has ever pointed at this listing (even a cancelled
    # one), deleting it would break the foreign key and crash. It would
    # also wipe the history the admin report needs. So we refuse instead.
    has_reservations = query_db(
        "SELECT 1 FROM reservations WHERE listing_id = ? LIMIT 1",
        (listing_id,),
        one=True,
    )
    if has_reservations:
        flash("This listing has reservations, so it can't be deleted.", "warning")
        return redirect(url_for("dashboard"))

    execute_db(
        "DELETE FROM listings WHERE id = ? AND donor_id = ?",
        (listing_id, current_user.id),
    )
    flash("Listing deleted.", "success")
    return redirect(url_for("dashboard"))

# ============================================================================
# 4. DISCOVERY / SEARCH  (Petru, FB-E3 / FOOD-8)
# ============================================================================
# Browsing and filtering what's available.

# Rules this section follows:
#   - Anyone can browse, even without logging in (FR-04).
#   - Only listings that can still be collected are shown: status is
#     'available' AND the deadline hasn't passed yet.
#   - Filters come from the address bar, e.g. /listings?category=Bakery&location=leeds
#     so a filtered page can be bookmarked or shared.

@app.route("/listings")
def listings_list():
    # FB-E3 (Petru, FOOD-8). Browse available listings, with optional filters.

    # Read the filters from the address bar. If they aren't there, they
    # come back as empty strings, which means "don't filter on this".
    category = request.args.get("category", "").strip()
    location = request.args.get("location", "").strip()

    # Start with the conditions that always apply, then add the filters
    # the user picked. Only fixed bits of SQL go into the conditions list;
    # anything the user typed goes into params and is passed through a ?
    # placeholder, so this is still fully parameterised (house rule 1).
    conditions = ["status = 'available'", "collection_deadline >= ?"]
    params = [date.today().isoformat()]

    if category:
        # Category is an exact match, because it comes from a dropdown.
        conditions.append("category = ?")
        params.append(category)

    if location:
        # Location is a partial match that ignores upper/lower case, so
        # typing "leeds" also finds "Leeds City Centre".
        conditions.append("LOWER(location) LIKE ?")
        params.append(f"%{location.lower()}%")

    listings = query_db(
        "SELECT * FROM listings WHERE " + " AND ".join(conditions)
        + " ORDER BY collection_deadline, created_at",  # soonest deadline first
        params,
    )

    # The category dropdown is built from what's actually available right
    # now, so nobody picks a category that has nothing in it.
    categories = [
        row["category"]
        for row in query_db(
            """
            SELECT DISTINCT category FROM listings
            WHERE status = 'available' AND collection_deadline >= ?
            ORDER BY category
            """,
            (date.today().isoformat(),),
        )
    ]

    # Tell the user when their filters found nothing, rather than just
    # showing an empty page.
    if not listings and (category or location):
        flash("No listings match those filters.", "warning")

    # The chosen filters are sent back too, so the form can keep them
    # filled in after the page reloads.
    return render_template(
        "listings/list.html",
        listings=listings,
        categories=categories,
        category=category,
        location=location,
    )


# ============================================================================
# 5. RESERVATIONS  (Devidas, FB-E4 / FOOD-11)
# ============================================================================
# A recipient claims a listing to collect, and can cancel it.

@app.route("/listings/<int:listing_id>/reserve", methods=["POST"])
def reserve(listing_id):
    # FB-E4 (Devidas, FOOD-11). Not built yet. Needs the FB-E5 guards first:
    # no double-booking (FOOD-16) and not past its deadline (FOOD-17).
    flash("Reservations aren't built yet.", "warning")
    return redirect(url_for("listings_list"))


@app.route("/reservations/<int:reservation_id>/cancel", methods=["POST"])
def cancel_reservation(reservation_id):
    # FB-E4 (Devidas, FOOD-11). Not built yet.
    flash("Cancelling isn't built yet.", "warning")
    return redirect(url_for("dashboard"))


@app.route("/reservations/<int:reservation_id>/collect", methods=["POST"])
def mark_collected(reservation_id):
    # FB-E4 (Devidas, FOOD-11). Not built yet.
    flash("Marking collected isn't built yet.", "warning")
    return redirect(url_for("dashboard"))


# ============================================================================
# 6. INTEGRITY GUARDS  (Petru, FB-E5 / FOOD-15)
# ============================================================================
# Two guards live here:
#   - mark_expired() turns old 'available' listings into 'expired'. It runs
#     by itself before every page load, so nobody has to remember to call it.
#   - claim_listing() is the ONLY safe way to reserve a listing. Devidas's
#     reserve route (FB-E4) should call it instead of writing its own SQL.
# Behind both, a unique index in schema.sql stops the database ever holding
# two active reservations for one listing, even if the code gets it wrong.


def mark_expired():
    # FB-E5 (Petru, FOOD-17). Expires every available listing whose
    # collection deadline has already passed. Returns how many changed.
    #
    # Only 'available' listings expire. A 'reserved' one is left alone,
    # because a charity has already claimed it and may still be collecting.
    # Deadlines are saved as YYYY-MM-DD text, and text in that format sorts
    # in date order, so "< today" works directly in SQL.
    conn = get_db()
    cur = conn.execute(
        """
        UPDATE listings SET status = 'expired'
        WHERE status = 'available' AND collection_deadline < ?
        """,
        (date.today().isoformat(),),
    )
    conn.commit()
    return cur.rowcount


@app.before_request
def expire_old_listings():
    # FB-E5 (Petru, FOOD-17). Runs before every request, which is what makes
    # expiry automatic (FR-07). It's one quick UPDATE, so it's cheap.
    # CSS and other static files don't need it, so they're skipped.
    if request.endpoint != "static":
        mark_expired()


def claim_listing(listing_id, recipient_id):
    # FB-E5 (Petru, FOOD-16). Reserves a listing for a recipient, but only if
    # it's still available and not past its deadline.
    #
    # Returns the new reservation's id if it worked, or None if the listing
    # was already taken, expired, or doesn't exist. The caller (the reserve
    # route) then shows the right message.
    #
    # Why it's safe: the UPDATE only changes the listing if it is STILL
    # 'available' at that exact moment. If two people click Reserve at the
    # same time, only the first UPDATE matches; the second finds the status
    # already 'reserved', changes nothing, and gets None back.
    conn = get_db()
    try:
        cur = conn.execute(
            """
            UPDATE listings SET status = 'reserved'
            WHERE id = ? AND status = 'available' AND collection_deadline >= ?
            """,
            (listing_id, date.today().isoformat()),
        )
        if cur.rowcount != 1:
            # Nothing changed, so someone else got it first (or it's expired
            # or missing). Undo and report failure.
            conn.rollback()
            return None

        cur = conn.execute(
            "INSERT INTO reservations (listing_id, recipient_id) VALUES (?, ?)",
            (listing_id, recipient_id),
        )
        # Both changes are saved together in one go, or not at all.
        conn.commit()
        return cur.lastrowid
    except sqlite3.IntegrityError:
        # The unique index in schema.sql caught a second active reservation.
        # This is the last safety net; undo everything and report failure.
        conn.rollback()
        return None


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
