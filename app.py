from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file, abort
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime
from io import BytesIO
import sqlite3, os, uuid, csv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "wallet.db")
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-this-secret-key")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = db()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'user',
        balance REAL NOT NULL DEFAULT 0 CHECK(balance >= 0),
        status TEXT NOT NULL DEFAULT 'active',
        created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        txn_id TEXT NOT NULL UNIQUE,
        user_id INTEGER NOT NULL,
        counterparty_id INTEGER,
        txn_type TEXT NOT NULL,
        amount REAL NOT NULL CHECK(amount > 0),
        status TEXT NOT NULL DEFAULT 'Success',
        description TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(counterparty_id) REFERENCES users(id)
    );
    """)
    count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if count == 0:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        demo = [
            ("Demo User", "user@demo.com", generate_password_hash("user123"), "user", 12500.00, "active", now),
            ("Admin", "admin@demo.com", generate_password_hash("admin123"), "admin", 0, "active", now),
            ("Aarav Sharma", "aarav@demo.com", generate_password_hash("aarav123"), "user", 8300.00, "active", now),
            ("Priya Das", "priya@demo.com", generate_password_hash("priya123"), "user", 4200.00, "active", now),
            ("Inactive Demo", "inactive@demo.com", generate_password_hash("demo123"), "user", 500, "inactive", now),
        ]
        conn.executemany("INSERT INTO users(name,email,password_hash,role,balance,status,created_at) VALUES(?,?,?,?,?,?,?)", demo)
        ids = {r["email"]: r["id"] for r in conn.execute("SELECT id,email FROM users")}
        samples = [
            (ids["user@demo.com"], None, "Add Money", 10000, "Wallet top-up", "Success"),
            (ids["user@demo.com"], ids["aarav@demo.com"], "Send", 750, "Lunch payment", "Success"),
            (ids["user@demo.com"], None, "Withdraw", 500, "ATM withdrawal", "Success"),
            (ids["user@demo.com"], ids["priya@demo.com"], "Send", 250, "Shared cab", "Success"),
            (ids["user@demo.com"], None, "Add Money", 4000, "Demo top-up", "Success"),
        ]
        for uid, cp, typ, amount, desc, status in samples:
            conn.execute("INSERT INTO transactions(txn_id,user_id,counterparty_id,txn_type,amount,status,description,created_at) VALUES(?,?,?,?,?,?,?,?)",
                         ("TXN-"+uuid.uuid4().hex[:10].upper(), uid, cp, typ, amount, status, desc, now))
    conn.commit()
    conn.close()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        if session.get("role") != "admin":
            abort(403)
        return fn(*args, **kwargs)
    return wrapper

def current_user():
    conn = db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
    conn.close()
    return user

def record_txn(conn, uid, cp, typ, amount, description):
    conn.execute("""INSERT INTO transactions(txn_id,user_id,counterparty_id,txn_type,amount,status,description,created_at)
                    VALUES(?,?,?,?,?,'Success',?,?)""",
                 ("EW-"+uuid.uuid4().hex[:12].upper(), uid, cp, typ, amount, description,
                  datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

@app.context_processor
def inject_globals():
    return {"current_year": datetime.now().year}

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("admin_dashboard" if session.get("role") == "admin" else "dashboard"))
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name, email = request.form.get("name","").strip(), request.form.get("email","").strip().lower()
        password = request.form.get("password","")
        if len(name) < 2 or "@" not in email or len(password) < 8:
            flash("Enter a valid name/email and a password of at least 8 characters.", "error")
        else:
            conn = db()
            try:
                cur = conn.execute("INSERT INTO users(name,email,password_hash,created_at) VALUES(?,?,?,?)",
                    (name, email, generate_password_hash(password), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                conn.commit()
                session.update(user_id=cur.lastrowid, role="user", name=name)
                flash("Account created. Welcome to NovaWallet!", "success")
                return redirect(url_for("dashboard"))
            except sqlite3.IntegrityError:
                flash("An account with this email already exists.", "error")
            finally:
                conn.close()
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email, password = request.form.get("email","").strip().lower(), request.form.get("password","")
        conn = db()
        user = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        conn.close()
        if user and check_password_hash(user["password_hash"], password):
            if user["status"] != "active":
                flash("This account is currently deactivated. Contact the administrator.", "error")
            else:
                session.clear()
                session.update(user_id=user["id"], role=user["role"], name=user["name"])
                return redirect(url_for("admin_dashboard" if user["role"] == "admin" else "dashboard"))
        else:
            flash("Incorrect email or password.", "error")
    return render_template("auth.html", mode="login")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))
    conn = db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
    txns = conn.execute("""SELECT t.*, u.name AS cp_name, u.email AS cp_email
        FROM transactions t LEFT JOIN users u ON t.counterparty_id=u.id
        WHERE t.user_id=? ORDER BY t.id DESC LIMIT 6""", (user["id"],)).fetchall()
    stats = conn.execute("""SELECT
        COALESCE(SUM(CASE WHEN txn_type='Add Money' THEN amount END),0) AS added,
        COALESCE(SUM(CASE WHEN txn_type='Send' THEN amount END),0) AS sent,
        COALESCE(SUM(CASE WHEN txn_type='Withdraw' THEN amount END),0) AS withdrawn
        FROM transactions WHERE user_id=?""", (user["id"],)).fetchone()
    conn.close()
    return render_template("dashboard.html", user=user, txns=txns, stats=stats)

@app.route("/add-money", methods=["POST"])
@login_required
def add_money():
    amount = parse_amount(request.form.get("amount"))
    if not amount:
        flash("Enter an amount between ₹1 and ₹1,00,000.", "error")
        return redirect(url_for("dashboard"))
    conn = db()
    conn.execute("UPDATE users SET balance=balance+? WHERE id=?", (amount, session["user_id"]))
    record_txn(conn, session["user_id"], None, "Add Money", amount, "Simulated payment")
    conn.commit(); conn.close()
    flash(f"₹{amount:,.2f} added successfully (simulation).", "success")
    return redirect(url_for("dashboard"))

def parse_amount(raw):
    try:
        value = round(float(raw), 2)
        return value if 1 <= value <= 100000 else None
    except (TypeError, ValueError):
        return None

@app.route("/send", methods=["GET", "POST"])
@login_required
def send_money():
    if request.method == "POST":
        email = request.form.get("email","").strip().lower()
        amount = parse_amount(request.form.get("amount"))
        desc = request.form.get("description","").strip()[:120] or "Wallet transfer"
        conn = db()
        sender = conn.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
        receiver = conn.execute("SELECT * FROM users WHERE email=? AND role='user'", (email,)).fetchone()
        if not amount:
            flash("Enter a valid amount between ₹1 and ₹1,00,000.", "error")
        elif not receiver or receiver["status"] != "active":
            flash("Recipient not found or account is inactive.", "error")
        elif receiver["id"] == sender["id"]:
            flash("You cannot send money to your own account.", "error")
        elif sender["balance"] < amount:
            flash("Insufficient wallet balance.", "error")
        else:
            conn.execute("UPDATE users SET balance=balance-? WHERE id=?", (amount, sender["id"]))
            conn.execute("UPDATE users SET balance=balance+? WHERE id=?", (amount, receiver["id"]))
            record_txn(conn, sender["id"], receiver["id"], "Send", amount, desc)
            record_txn(conn, receiver["id"], sender["id"], "Received", amount, desc)
            conn.commit()
            conn.close()
            flash(f"₹{amount:,.2f} sent to {receiver['name']}.", "success")
            return redirect(url_for("transactions"))
        conn.close()
    return render_template("send.html", user=current_user())

@app.route("/withdraw", methods=["GET", "POST"])
@login_required
def withdraw():
    if request.method == "POST":
        amount = parse_amount(request.form.get("amount"))
        conn = db()
        user = conn.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
        if not amount:
            flash("Enter a valid amount between ₹1 and ₹1,00,000.", "error")
        elif user["balance"] < amount:
            flash("Insufficient wallet balance.", "error")
        else:
            conn.execute("UPDATE users SET balance=balance-? WHERE id=?", (amount, user["id"]))
            record_txn(conn, user["id"], None, "Withdraw", amount, "Simulated withdrawal")
            conn.commit(); conn.close()
            flash(f"₹{amount:,.2f} withdrawn successfully (simulation).", "success")
            return redirect(url_for("transactions"))
        conn.close()
    return render_template("withdraw.html", user=current_user())

@app.route("/transactions")
@login_required
def transactions():
    q = request.args.get("q","").strip()
    kind = request.args.get("type","")
    status = request.args.get("status","")
    conn = db()
    sql = """SELECT t.*, u.name AS cp_name, u.email AS cp_email FROM transactions t
             LEFT JOIN users u ON t.counterparty_id=u.id WHERE t.user_id=?"""
    args = [session["user_id"]]
    if q:
        sql += " AND (t.txn_id LIKE ? OR t.description LIKE ? OR u.name LIKE ? OR u.email LIKE ?)"
        args += [f"%{q}%"]*4
    if kind in ("Add Money","Send","Received","Withdraw"):
        sql += " AND t.txn_type=?"; args.append(kind)
    if status in ("Success","Failed"):
        sql += " AND t.status=?"; args.append(status)
    sql += " ORDER BY t.id DESC"
    rows = conn.execute(sql, args).fetchall()
    conn.close()
    return render_template("transactions.html", rows=rows, q=q, kind=kind, status=status)

@app.route("/receipt/<int:txn_id>")
@login_required
def receipt(txn_id):
    conn = db()
    txn = conn.execute("""SELECT t.*, u.name AS owner, u.email AS owner_email,
        c.name AS cp_name, c.email AS cp_email FROM transactions t
        JOIN users u ON u.id=t.user_id LEFT JOIN users c ON c.id=t.counterparty_id
        WHERE t.id=? AND t.user_id=?""", (txn_id, session["user_id"])).fetchone()
    conn.close()
    if not txn: abort(404)
    from reportlab.lib.pagesizes import A5
    from reportlab.pdfgen import canvas
    buff = BytesIO()
    c = canvas.Canvas(buff, pagesize=A5)
    width, height = A5
    c.setFillColorRGB(.30,.23,.78); c.rect(0,height-75,width,75,fill=1,stroke=0)
    c.setFillColorRGB(1,1,1); c.setFont("Helvetica-Bold",20); c.drawString(28,height-46,"NovaWallet")
    c.setFillColorRGB(.12,.15,.22); c.setFont("Helvetica-Bold",16); c.drawString(28,height-112,"Transaction receipt")
    lines = [("Transaction ID",txn["txn_id"]),("Date",txn["created_at"]),("Type",txn["txn_type"]),
             ("Amount",f"INR {txn['amount']:,.2f}"),("Status",txn["status"]),("Account",txn["owner"]),
             ("Email",txn["owner_email"]),("Other party",txn["cp_name"] or "—"),("Description",txn["description"] or "—")]
    y=height-145
    for label,value in lines:
        c.setFont("Helvetica-Bold",9); c.setFillColorRGB(.4,.43,.5); c.drawString(28,y,label.upper())
        c.setFont("Helvetica",11); c.setFillColorRGB(.12,.15,.22); c.drawString(150,y,str(value)[:48]); y-=25
    c.setFont("Helvetica-Oblique",8); c.setFillColorRGB(.45,.47,.52)
    c.drawString(28,25,"Demo receipt • Simulated wallet transaction • No real banking involved")
    c.save(); buff.seek(0)
    return send_file(buff, as_attachment=True, download_name=f"{txn['txn_id']}-receipt.pdf", mimetype="application/pdf")

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    conn = db()
    if request.method == "POST":
        name = request.form.get("name","").strip()
        if len(name) < 2:
            flash("Name must contain at least 2 characters.", "error")
        else:
            conn.execute("UPDATE users SET name=? WHERE id=?", (name, session["user_id"]))
            conn.commit(); session["name"] = name
            flash("Profile updated.", "success")
    user = conn.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
    conn.close()
    return render_template("profile.html", user=user)

@app.route("/change-password", methods=["POST"])
@login_required
def change_password():
    old, new = request.form.get("old_password",""), request.form.get("new_password","")
    conn = db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
    if not check_password_hash(user["password_hash"], old):
        flash("Current password is incorrect.", "error")
    elif len(new) < 8:
        flash("New password must be at least 8 characters.", "error")
    else:
        conn.execute("UPDATE users SET password_hash=? WHERE id=?", (generate_password_hash(new), user["id"]))
        conn.commit(); flash("Password changed successfully.", "success")
    conn.close()
    return redirect(url_for("profile"))

@app.route("/admin")
@admin_required
def admin_dashboard():
    conn = db()
    stats = conn.execute("""SELECT COUNT(*) users,
        SUM(CASE WHEN status='active' AND role='user' THEN 1 ELSE 0 END) active,
        (SELECT COUNT(*) FROM transactions) tx_count,
        (SELECT COALESCE(SUM(amount),0) FROM transactions WHERE txn_type IN ('Send','Received')) transfer_volume
        FROM users WHERE role='user'""").fetchone()
    recent = conn.execute("""SELECT t.*, u.name AS owner, c.name AS cp_name FROM transactions t
        JOIN users u ON u.id=t.user_id LEFT JOIN users c ON c.id=t.counterparty_id
        ORDER BY t.id DESC LIMIT 8""").fetchall()
    users = conn.execute("SELECT * FROM users WHERE role='user' ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("admin.html", stats=stats, recent=recent, users=users)

@app.route("/admin/users/<int:user_id>/toggle", methods=["POST"])
@admin_required
def toggle_user(user_id):
    conn = db()
    user = conn.execute("SELECT * FROM users WHERE id=? AND role='user'", (user_id,)).fetchone()
    if user:
        new_status = "inactive" if user["status"] == "active" else "active"
        conn.execute("UPDATE users SET status=? WHERE id=?", (new_status, user_id))
        conn.commit(); flash(f"{user['name']} account is now {new_status}.", "success")
    conn.close()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/transactions")
@admin_required
def admin_transactions():
    conn = db()
    rows = conn.execute("""SELECT t.*, u.name owner, u.email owner_email, c.name cp_name
        FROM transactions t JOIN users u ON u.id=t.user_id LEFT JOIN users c ON c.id=t.counterparty_id
        ORDER BY t.id DESC""").fetchall()
    conn.close()
    return render_template("admin_transactions.html", rows=rows)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
