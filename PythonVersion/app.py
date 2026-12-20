import os
import sqlite3
from datetime import date, datetime, timedelta
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash, session, g, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.environ.get("EXPIRYALERT_DB", os.path.join(BASE_DIR, "expiryalert.db"))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)
# Use a fresh unpredictable key unless the operator supplies one.
# Sessions will reset when the app restarts if no SECRET_KEY is configured.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or os.urandom(32)
app.config["DATABASE"] = DB_PATH


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(app.config["DATABASE"])
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        category TEXT NOT NULL CHECK(category IN ('Medicine','Grocery')),
        quantity INTEGER NOT NULL CHECK(quantity > 0),
        purchase_date TEXT NOT NULL,
        expiry_date TEXT NOT NULL,
        notes TEXT DEFAULT '',
        consumed INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    CREATE INDEX IF NOT EXISTS idx_products_user_expiry ON products(user_id, expiry_date);
    CREATE TABLE IF NOT EXISTS activity (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        action TEXT NOT NULL,
        product_name TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)
    db.commit()
    db.close()


@app.before_request
def load_user():
    g.user = None
    if session.get("user_id"):
        g.user = get_db().execute("SELECT id, name, email FROM users WHERE id = ?", (session["user_id"],)).fetchone()


@app.context_processor
def inject_globals():
    return {"current_user": getattr(g, "user", None), "today": date.today().isoformat()}


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not g.user:
            flash("Please log in to continue.", "info")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def log_activity(action, product_name):
    get_db().execute(
        "INSERT INTO activity(user_id, action, product_name) VALUES (?, ?, ?)",
        (g.user["id"], action, product_name)
    )
    get_db().commit()


def product_status(product):
    if product["consumed"]:
        return "Consumed"
    days = (date.fromisoformat(product["expiry_date"]) - date.today()).days
    if days < 0:
        return "Expired"
    if days <= 7:
        return "Expiring Soon"
    if days <= 30:
        return "Upcoming"
    return "Active"


def get_products():
    rows = get_db().execute(
        "SELECT * FROM products WHERE user_id = ? ORDER BY expiry_date ASC, name ASC",
        (g.user["id"],)
    ).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["status"] = product_status(item)
        item["days_left"] = (date.fromisoformat(item["expiry_date"]) - date.today()).days
        result.append(item)
    return result


@app.route("/")
def index():
    return redirect(url_for("dashboard") if g.user else url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if not name or not email or not password:
            flash("Please complete all required fields.", "error")
        elif len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
        elif password != confirm:
            flash("Passwords do not match.", "error")
        else:
            try:
                db = get_db()
                cur = db.execute(
                    "INSERT INTO users(name, email, password_hash) VALUES (?, ?, ?)",
                    (name, email, generate_password_hash(password))
                )
                db.commit()
                session.clear()
                session["user_id"] = cur.lastrowid
                flash("Your account has been created.", "success")
                return redirect(url_for("dashboard"))
            except sqlite3.IntegrityError:
                flash("An account with that email already exists.", "error")
    return render_template("auth.html", mode="register")


@app.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))
        flash("Email or password is incorrect.", "error")
    return render_template("auth.html", mode="login")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    products = get_products()
    active = [p for p in products if p["status"] != "Consumed"]
    stats = {
        "total": len(products),
        "active": len(active),
        "expired": sum(p["status"] == "Expired" for p in active),
        "soon": sum(p["status"] == "Expiring Soon" for p in active),
        "medicine": sum(p["category"] == "Medicine" and p["status"] != "Consumed" for p in products),
        "grocery": sum(p["category"] == "Grocery" and p["status"] != "Consumed" for p in products),
    }
    alerts = [p for p in active if p["status"] in ("Expired", "Expiring Soon", "Upcoming")][:6]
    recent = get_db().execute(
        "SELECT * FROM activity WHERE user_id = ? ORDER BY id DESC LIMIT 5", (g.user["id"],)
    ).fetchall()
    return render_template("dashboard.html", stats=stats, alerts=alerts, recent=recent)


def validate_product_form():
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "")
    quantity_raw = request.form.get("quantity", "")
    purchase_date = request.form.get("purchase_date", "")
    expiry_date = request.form.get("expiry_date", "")
    notes = request.form.get("notes", "").strip()
    try:
        quantity = int(quantity_raw)
    except (TypeError, ValueError):
        quantity = 0
    try:
        pdate = date.fromisoformat(purchase_date)
        edate = date.fromisoformat(expiry_date)
    except ValueError:
        pdate = edate = None
    if not name:
        return None, "Product name is required."
    if category not in ("Medicine", "Grocery"):
        return None, "Choose a valid category."
    if quantity < 1:
        return None, "Quantity must be at least 1."
    if not pdate or not edate:
        return None, "Enter valid purchase and expiry dates."
    if pdate > date.today():
        return None, "Purchase date cannot be in the future."
    if edate < pdate:
        return None, "Expiry date cannot be before purchase date."
    return (name, category, quantity, purchase_date, expiry_date, notes), None


@app.route("/inventory")
@login_required
def inventory():
    products = get_products()
    selected = request.args.get("filter", "All")
    query = request.args.get("q", "").strip().lower()
    if query:
        products = [p for p in products if query in p["name"].lower() or query in p["category"].lower()]
    return render_template("inventory.html", products=products, selected=selected, query=query)


@app.route("/products/add", methods=["GET", "POST"])
@login_required
def add_product():
    if request.method == "POST":
        data, error = validate_product_form()
        if error:
            flash(error, "error")
        else:
            name, category, quantity, pdate, edate, notes = data
            db = get_db()
            db.execute("""INSERT INTO products(user_id,name,category,quantity,purchase_date,expiry_date,notes)
                          VALUES(?,?,?,?,?,?,?)""",
                       (g.user["id"], name, category, quantity, pdate, edate, notes))
            db.commit()
            log_activity("Added product", name)
            flash(f"{name} was added to your inventory.", "success")
            return redirect(url_for("inventory"))
    return render_template("product_form.html", product=None)


@app.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
@login_required
def edit_product(product_id):
    product = get_db().execute(
        "SELECT * FROM products WHERE id = ? AND user_id = ?", (product_id, g.user["id"])
    ).fetchone()
    if not product:
        flash("Product not found.", "error")
        return redirect(url_for("inventory"))
    if request.method == "POST":
        data, error = validate_product_form()
        if error:
            flash(error, "error")
        else:
            name, category, quantity, pdate, edate, notes = data
            db = get_db()
            db.execute("""UPDATE products SET name=?,category=?,quantity=?,purchase_date=?,
                          expiry_date=?,notes=?,consumed=0,updated_at=CURRENT_TIMESTAMP
                          WHERE id=? AND user_id=?""",
                       (name, category, quantity, pdate, edate, notes, product_id, g.user["id"]))
            db.commit()
            log_activity("Updated product", name)
            flash(f"{name} was updated.", "success")
            return redirect(url_for("inventory"))
    return render_template("product_form.html", product=product)


@app.route("/products/<int:product_id>/delete", methods=["POST"])
@login_required
def delete_product(product_id):
    db = get_db()
    product = db.execute("SELECT * FROM products WHERE id=? AND user_id=?",
                         (product_id, g.user["id"])).fetchone()
    if product:
        db.execute("DELETE FROM products WHERE id=? AND user_id=?", (product_id, g.user["id"]))
        db.commit()
        log_activity("Deleted product", product["name"])
        flash(f"{product['name']} was deleted.", "success")
    return redirect(url_for("inventory"))


@app.route("/products/<int:product_id>/consume", methods=["POST"])
@login_required
def consume_product(product_id):
    db = get_db()
    product = db.execute("SELECT * FROM products WHERE id=? AND user_id=?",
                         (product_id, g.user["id"])).fetchone()
    if product:
        db.execute("UPDATE products SET consumed=1, updated_at=CURRENT_TIMESTAMP WHERE id=? AND user_id=?",
                   (product_id, g.user["id"]))
        db.commit()
        log_activity("Marked as consumed", product["name"])
        flash(f"{product['name']} was marked as consumed.", "success")
    return redirect(request.referrer or url_for("inventory"))


@app.route("/alerts")
@login_required
def alerts():
    products = [p for p in get_products() if p["status"] != "Consumed"]
    return render_template(
        "alerts.html",
        expired=[p for p in products if p["status"] == "Expired"],
        soon=[p for p in products if p["status"] == "Expiring Soon"],
        upcoming=[p for p in products if p["status"] == "Upcoming"]
    )


@app.route("/analytics")
@login_required
def analytics():
    products = get_products()
    active = [p for p in products if p["status"] != "Consumed"]
    counts = {
        "medicine": sum(p["category"] == "Medicine" for p in active),
        "grocery": sum(p["category"] == "Grocery" for p in active),
        "expired": sum(p["status"] == "Expired" for p in active),
        "soon": sum(p["status"] == "Expiring Soon" for p in active),
        "upcoming": sum(p["status"] == "Upcoming" for p in active),
        "active": sum(p["status"] == "Active" for p in active),
        "consumed": sum(p["status"] == "Consumed" for p in products),
    }
    return render_template("analytics.html", counts=counts, total=len(products))


@app.route("/history")
@login_required
def history():
    items = get_db().execute(
        "SELECT * FROM activity WHERE user_id=? ORDER BY id DESC LIMIT 200", (g.user["id"],)
    ).fetchall()
    return render_template("history.html", items=items)


@app.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            flash("Name cannot be empty.", "error")
        else:
            get_db().execute("UPDATE users SET name=? WHERE id=?", (name, g.user["id"]))
            get_db().commit()
            flash("Profile updated.", "success")
            return redirect(url_for("settings"))
    return render_template("settings.html")


@app.route("/api/products")
@login_required
def api_products():
    return jsonify(get_products())


@app.route("/api/summary")
@login_required
def api_summary():
    products = get_products()
    active = [p for p in products if p["status"] != "Consumed"]
    return jsonify({
        "total": len(products),
        "active": len(active),
        "expired": sum(p["status"] == "Expired" for p in active),
        "expiring_soon": sum(p["status"] == "Expiring Soon" for p in active)
    })


@app.cli.command("init-db")
def init_db_command():
    init_db()
    print("Initialized ExpiryAlert database.")


init_db()

if __name__ == "__main__":
    # 0.0.0.0 allows other devices on the same Wi-Fi/LAN to connect.
    # Keep debug=False: the interactive debugger must not be exposed on a network.
    print("\\nExpiryAlert is running.")
    print("On this phone: http://127.0.0.1:5000")
    print("On another device: http://<THIS-PHONE-WIFI-IP>:5000")
    print("Find this phone's Wi-Fi IP in Android Settings > Wi-Fi > connected network details.")
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
