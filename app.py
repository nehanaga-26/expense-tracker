"""
app.py — Main Flask application.

Routes:
  - Auth: signup, login, logout
  - Pages: dashboard (protected)
  - API: list/add/delete expenses (protected, JSON)
"""

import os
from functools import wraps

from flask import (
    Flask,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

import database as db

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

app = Flask(__name__)

# Secret key signs the session cookie (use env var on Render/production)
app.secret_key = os.environ.get(
    "SECRET_KEY", "dev-only-change-me-in-production-use-a-long-random-string"
)

# Create database tables on startup
db.init_db()

# Expense categories shown in the dropdown
CATEGORIES = [
    "Food",
    "Transport",
    "Shopping",
    "Bills",
    "Entertainment",
    "Health",
    "Other",
]


# ---------------------------------------------------------------------------
# Helpers — login required decorator
# ---------------------------------------------------------------------------

def login_required(view_func):
    """
    Decorator: only allow access if session contains user_id.
    If not logged in, send user to login page.
    """

    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)

    return wrapped


def get_connection():
    """Shortcut for database connection in route handlers."""
    return db.get_db()


# ---------------------------------------------------------------------------
# Public pages
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    """Home: go to dashboard if logged in, otherwise login."""
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/signup", methods=["GET", "POST"])
def signup():
    """Register a new user."""
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")

        # Basic validation 
        if not username or not password:
            error = "Username and password are required."
        elif len(username) < 3:
            error = "Username must be at least 3 characters."
        elif len(password) < 6:
            error = "Password must be at least 6 characters."
        elif password != confirm:
            error = "Passwords do not match."
        elif db.get_user_by_username(username):
            error = "Username already taken."
        else:
            # Hash password — NEVER store plain text passwords
            password_hash = generate_password_hash(password)
            db.create_user(username, password_hash)
            return redirect(url_for("login", message="Account created! Please log in."))

    return render_template("signup.html", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log in and start a session."""
    error = None
    message = request.args.get("message")

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = db.get_user_by_username(username)

        # check_password_hash compares plain password to stored hash
        if user and check_password_hash(user["password_hash"], password):
            # Store user id in session — this is how we "remember" who is logged in
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        else:
            error = "Invalid username or password."

    return render_template("login.html", error=error, message=message)


@app.route("/logout")
def logout():
    """Clear session and log out."""
    session.clear()
    return redirect(url_for("login", message="You have been logged out."))


# ---------------------------------------------------------------------------
# Protected dashboard page
# ---------------------------------------------------------------------------

@app.route("/dashboard")
@login_required
def dashboard():
    """Main expense tracker UI (HTML page)."""
    user = db.get_user_by_id(session["user_id"])
    return render_template(
        "dashboard.html",
        username=user["username"],
        categories=CATEGORIES,
    )


# ---------------------------------------------------------------------------
# Expense API (JSON) — used by dashboard.js with fetch()
# ---------------------------------------------------------------------------

@app.route("/api/expenses", methods=["GET"])
@login_required
def list_expenses():
    """Return all expenses for the logged-in user."""
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT id, title, amount, category, created_at
        FROM expenses
        WHERE user_id = ?
        ORDER BY created_at DESC
        """,
        (session["user_id"],),
    ).fetchall()
    conn.close()

    expenses = [dict(row) for row in rows]
    total = sum(e["amount"] for e in expenses)

    return jsonify({"expenses": expenses, "total": round(total, 2)})


@app.route("/api/expenses", methods=["POST"])
@login_required
def add_expense():
    """Create a new expense for the logged-in user."""
    data = request.get_json() or {}

    title = (data.get("title") or "").strip()
    amount = data.get("amount")
    category = (data.get("category") or "").strip()

    # Validate input
    if not title:
        return jsonify({"error": "Title is required."}), 400
    if category not in CATEGORIES:
        return jsonify({"error": "Invalid category."}), 400
    try:
        amount = float(amount)
        if amount <= 0:
            raise ValueError()
    except (TypeError, ValueError):
        return jsonify({"error": "Amount must be a positive number."}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO expenses (user_id, title, amount, category)
        VALUES (?, ?, ?, ?)
        """,
        (session["user_id"], title, amount, category),
    )
    expense_id = cursor.lastrowid
    conn.commit()

    expense = conn.execute(
        "SELECT id, title, amount, category, created_at FROM expenses WHERE id = ?",
        (expense_id,),
    ).fetchone()
    conn.close()

    return jsonify({"expense": dict(expense)}), 201


@app.route("/api/expenses/<int:expense_id>", methods=["DELETE"])
@login_required
def delete_expense(expense_id):
    """
    Delete an expense — only if it belongs to the logged-in user.
    This prevents users from deleting each other's data.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM expenses WHERE id = ? AND user_id = ?",
        (expense_id, session["user_id"]),
    )
    deleted = cursor.rowcount
    conn.commit()
    conn.close()

    if deleted == 0:
        return jsonify({"error": "Expense not found."}), 404

    return jsonify({"message": "Expense deleted."})


# ---------------------------------------------------------------------------
# Run the development server
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # debug=True auto-reloads on code changes (development only)
    app.run(debug=True, port=5000)
