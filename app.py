"""
Gym Billing System — Flask Web App
===================================
Tech stack explained:
- Flask      : Python web framework. Turns your PC into a web server.
               Any device on your WiFi opens the app in their browser.
- SQLite     : Built-in Python database. Saves all data to gym_data.db
- Jinja2     : Template engine built into Flask. Lets Python data show in HTML.
- Sessions   : Flask keeps track of who is logged in using browser cookies.

Run this file → open http://localhost:5000 on any device on your WiFi.
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import os
from datetime import datetime, date
from functools import wraps

# ── CONFIG ───────────────────────────────────────────────────
GYM_NAME   = "FitZone Gym"      # ← Change to your gym name
SECRET_KEY = "gym-secret-2024"  # ← Change to any random string

# Staff login credentials — add/remove as needed
STAFF_USERS = {
    "admin":  "admin123",   # username: password
    "staff1": "staff123",
    "staff2": "staff123",
}

app = Flask(__name__)
app.secret_key = SECRET_KEY
DB_FILE = "gym_data.db"

# ── DATABASE ─────────────────────────────────────────────────
def get_db():
    """
    Opens a connection to the SQLite database file.
    sqlite3.Row makes rows behave like dictionaries — row["name"] works.
    """
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Creates all tables on first run. Safe to call multiple times."""
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id          TEXT PRIMARY KEY,
            name        TEXT NOT NULL,
            phone       TEXT NOT NULL,
            email       TEXT,
            address     TEXT,
            plan        TEXT,
            join_date   TEXT,
            expiry_date TEXT,
            status      TEXT DEFAULT 'active'
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS plans (
            id          TEXT PRIMARY KEY,
            name        TEXT NOT NULL,
            duration    INTEGER NOT NULL,
            price       REAL NOT NULL,
            benefits    TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id          TEXT PRIMARY KEY,
            member_id   TEXT,
            member_name TEXT,
            plan        TEXT,
            amount      REAL,
            method      TEXT,
            pay_date    TEXT,
            pay_time    TEXT
        )
    """)
    # Default plans
    c.execute("SELECT COUNT(*) FROM plans")
    if c.fetchone()[0] == 0:
        c.executemany("INSERT INTO plans VALUES (?,?,?,?,?)", [
            ("P1", "Monthly Plan",   1,  1500, "All equipment, Locker"),
            ("P2", "Quarterly Plan", 3,  4000, "All equipment, Locker, Personal trainer 2x"),
            ("P3", "Annual Plan",   12, 12000, "All equipment, Locker, Unlimited trainer, Diet plan"),
        ])
    conn.commit()
    conn.close()

# ── HELPERS ──────────────────────────────────────────────────
def new_id(prefix, table):
    conn = get_db()
    count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    conn.close()
    return f"{prefix}{count+1:03d}"

def add_months(date_str, months):
    from dateutil.relativedelta import relativedelta
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    return (dt + relativedelta(months=months)).strftime("%Y-%m-%d")

def fmt_date(d):
    if not d: return "-"
    try: return datetime.strptime(d, "%Y-%m-%d").strftime("%d/%m/%Y")
    except: return d

def days_left(expiry_str):
    if not expiry_str: return -999
    exp = datetime.strptime(expiry_str, "%Y-%m-%d").date()
    return (exp - date.today()).days

# ── LOGIN DECORATOR ──────────────────────────────────────────
def login_required(f):
    """
    A decorator — wraps any route function to check login first.
    If not logged in → redirect to login page.
    Usage: @login_required above any route.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

# ── INJECT GYM NAME INTO ALL TEMPLATES ──────────────────────
@app.context_processor
def inject_globals():
    """Makes GYM_NAME available in every HTML template automatically."""
    return dict(gym_name=GYM_NAME, today=date.today().strftime("%d %b %Y"))

# ════════════════════════════════════════════════════════════
# ROUTES
# In Flask, @app.route("/path") links a URL to a Python function.
# The function returns HTML (via render_template) or a redirect.
# ════════════════════════════════════════════════════════════

# ── AUTH ─────────────────────────────────────────────────────
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if "user" in session:
        return redirect(url_for("dashboard"))
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if STAFF_USERS.get(username) == password:
            session["user"] = username
            return redirect(url_for("dashboard"))
        error = "Invalid username or password"
    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

# ── DASHBOARD ────────────────────────────────────────────────
@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db()
    today_str = date.today().strftime("%Y-%m-%d")
    month_str = date.today().strftime("%Y-%m")
    stats = {
        "total":     conn.execute("SELECT COUNT(*) FROM members").fetchone()[0],
        "active":    conn.execute("SELECT COUNT(*) FROM members WHERE status='active'").fetchone()[0],
        "expired":   conn.execute("SELECT COUNT(*) FROM members WHERE status='expired'").fetchone()[0],
        "today_rev": conn.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE pay_date=?", (today_str,)).fetchone()[0],
        "month_rev": conn.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE pay_date LIKE ?", (month_str+"%",)).fetchone()[0],
        "expiring":  conn.execute("SELECT COUNT(*) FROM members WHERE status='active' AND julianday(expiry_date)-julianday('now') BETWEEN 0 AND 7").fetchone()[0],
    }
    recent_payments = conn.execute("SELECT * FROM payments ORDER BY rowid DESC LIMIT 8").fetchall()
    expiring_soon   = conn.execute("""
        SELECT * FROM members WHERE status='active'
        AND julianday(expiry_date)-julianday('now') BETWEEN 0 AND 7
        ORDER BY expiry_date ASC
    """).fetchall()
    conn.close()
    return render_template("dashboard.html", stats=stats,
        recent_payments=recent_payments, expiring_soon=expiring_soon, fmt_date=fmt_date)

# ── MEMBERS ──────────────────────────────────────────────────
@app.route("/members")
@login_required
def members():
    q = request.args.get("q", "").strip()
    conn = get_db()
    if q:
        rows = conn.execute("""
            SELECT * FROM members
            WHERE name LIKE ? OR phone LIKE ? OR id LIKE ?
            ORDER BY rowid DESC
        """, (f"%{q}%", f"%{q}%", f"%{q}%")).fetchall()
    else:
        rows = conn.execute("SELECT * FROM members ORDER BY rowid DESC").fetchall()
    conn.close()
    members_data = [dict(m) | {"days_left": days_left(m["expiry_date"]), "expiry_fmt": fmt_date(m["expiry_date"])} for m in rows]
    return render_template("members.html", members=members_data, q=q)

@app.route("/members/add", methods=["GET", "POST"])
@login_required
def add_member():
    conn = get_db()
    plans = conn.execute("SELECT * FROM plans").fetchall()
    if request.method == "POST":
        name      = request.form["name"].strip()
        phone     = request.form["phone"].strip()
        email     = request.form.get("email", "").strip()
        address   = request.form.get("address", "").strip()
        plan_name = request.form["plan"]
        join_date = request.form.get("join_date") or date.today().strftime("%Y-%m-%d")
        plan = conn.execute("SELECT * FROM plans WHERE name=?", (plan_name,)).fetchone()
        expiry = add_months(join_date, plan["duration"] if plan else 1)
        mid = new_id("MEM", "members")
        conn.execute("INSERT INTO members VALUES (?,?,?,?,?,?,?,?,'active')",
            (mid, name, phone, email, address, plan_name, join_date, expiry))
        conn.commit()
        conn.close()
        flash(f"Member {name} added successfully!", "success")
        return redirect(url_for("members"))
    conn.close()
    return render_template("member_form.html", plans=plans, member=None,
        today=date.today().strftime("%Y-%m-%d"))

@app.route("/members/edit/<mid>", methods=["GET", "POST"])
@login_required
def edit_member(mid):
    conn = get_db()
    member = conn.execute("SELECT * FROM members WHERE id=?", (mid,)).fetchone()
    if request.method == "POST":
        conn.execute("""
            UPDATE members SET name=?, phone=?, email=?, address=?, status=? WHERE id=?
        """, (request.form["name"], request.form["phone"],
              request.form.get("email",""), request.form.get("address",""),
              request.form["status"], mid))
        conn.commit()
        conn.close()
        flash("Member updated.", "success")
        return redirect(url_for("members"))
    conn.close()
    return render_template("member_form.html", member=dict(member), plans=[], today=None)

@app.route("/members/delete/<mid>", methods=["POST"])
@login_required
def delete_member(mid):
    conn = get_db()
    conn.execute("DELETE FROM members WHERE id=?", (mid,))
    conn.commit()
    conn.close()
    flash("Member deleted.", "info")
    return redirect(url_for("members"))

# ── PLANS ────────────────────────────────────────────────────
@app.route("/plans")
@login_required
def plans():
    conn = get_db()
    rows = conn.execute("SELECT * FROM plans").fetchall()
    conn.close()
    return render_template("plans.html", plans=rows)

@app.route("/plans/add", methods=["POST"])
@login_required
def add_plan():
    conn = get_db()
    pid = f"P{int(datetime.now().timestamp())}"
    conn.execute("INSERT INTO plans VALUES (?,?,?,?,?)",
        (pid, request.form["name"], int(request.form["duration"]),
         float(request.form["price"]), request.form.get("benefits","")))
    conn.commit(); conn.close()
    flash("Plan added.", "success")
    return redirect(url_for("plans"))

@app.route("/plans/delete/<pid>", methods=["POST"])
@login_required
def delete_plan(pid):
    conn = get_db()
    conn.execute("DELETE FROM plans WHERE id=?", (pid,))
    conn.commit(); conn.close()
    flash("Plan deleted.", "info")
    return redirect(url_for("plans"))

# ── BILLING ──────────────────────────────────────────────────
@app.route("/billing")
@login_required
def billing():
    conn = get_db()
    payments = conn.execute("SELECT * FROM payments ORDER BY rowid DESC").fetchall()
    pending  = conn.execute("SELECT * FROM members WHERE status='expired'").fetchall()
    conn.close()
    payments_data = [dict(p) | {"pay_date_fmt": fmt_date(p["pay_date"])} for p in payments]
    return render_template("billing.html", payments=payments_data,
        pending=pending, fmt_date=fmt_date)

@app.route("/billing/generate/<mid>", methods=["GET", "POST"])
@login_required
def generate_bill(mid):
    conn = get_db()
    member = conn.execute("SELECT * FROM members WHERE id=?", (mid,)).fetchone()
    plans  = conn.execute("SELECT * FROM plans").fetchall()
    if request.method == "POST":
        plan_name = request.form["plan"]
        method    = request.form["method"]
        plan = conn.execute("SELECT * FROM plans WHERE name=?", (plan_name,)).fetchone()
        rec_id    = new_id("REC", "payments")
        today_str = date.today().strftime("%Y-%m-%d")
        time_str  = datetime.now().strftime("%I:%M %p")
        new_expiry = add_months(today_str, plan["duration"])
        conn.execute("INSERT INTO payments VALUES (?,?,?,?,?,?,?,?)",
            (rec_id, mid, member["name"], plan_name, plan["price"],
             method, today_str, time_str))
        conn.execute("UPDATE members SET plan=?, expiry_date=?, status='active' WHERE id=?",
            (plan_name, new_expiry, mid))
        conn.commit(); conn.close()
        flash("Payment recorded!", "success")
        return redirect(url_for("receipt", rid=rec_id))
    conn.close()
    return render_template("generate_bill.html", member=dict(member),
        plans=plans, fmt_date=fmt_date)

@app.route("/receipt/<rid>")
@login_required
def receipt(rid):
    conn = get_db()
    pay    = conn.execute("SELECT * FROM payments WHERE id=?", (rid,)).fetchone()
    member = conn.execute("SELECT * FROM members WHERE id=?", (pay["member_id"],)).fetchone()
    plan   = conn.execute("SELECT * FROM plans WHERE name=?", (pay["plan"],)).fetchone()
    conn.close()
    return render_template("receipt.html", pay=dict(pay), member=dict(member),
        plan=dict(plan) if plan else {}, fmt_date=fmt_date)

# ── EXPIRY ───────────────────────────────────────────────────
@app.route("/expiry")
@login_required
def expiry():
    conn = get_db()
    rows = conn.execute("SELECT * FROM members ORDER BY expiry_date ASC").fetchall()
    conn.close()
    data = [dict(m) | {"days_left": days_left(m["expiry_date"]), "expiry_fmt": fmt_date(m["expiry_date"])} for m in rows]
    return render_template("expiry.html", members=data)

# ── REPORTS ──────────────────────────────────────────────────
@app.route("/reports")
@login_required
def reports():
    conn = get_db()
    today_str = date.today().strftime("%Y-%m-%d")
    month_str = date.today().strftime("%Y-%m")
    stats = {
        "total_rev":  conn.execute("SELECT COALESCE(SUM(amount),0) FROM payments").fetchone()[0],
        "today_rev":  conn.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE pay_date=?", (today_str,)).fetchone()[0],
        "month_rev":  conn.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE pay_date LIKE ?", (month_str+"%",)).fetchone()[0],
        "total_mem":  conn.execute("SELECT COUNT(*) FROM members").fetchone()[0],
        "active_mem": conn.execute("SELECT COUNT(*) FROM members WHERE status='active'").fetchone()[0],
        "pending":    conn.execute("SELECT COUNT(*) FROM members WHERE status='expired'").fetchone()[0],
    }
    by_method = []
    for m in ["Cash", "UPI", "Card", "Net Banking"]:
        row = conn.execute("SELECT COUNT(*), COALESCE(SUM(amount),0) FROM payments WHERE method=?", (m,)).fetchone()
        by_method.append({"method": m, "count": row[0], "total": row[1]})
    by_plan = conn.execute("SELECT plan, COUNT(*) as cnt FROM members GROUP BY plan").fetchall()
    all_payments = conn.execute("SELECT * FROM payments ORDER BY rowid DESC").fetchall()
    conn.close()
    payments_data = [dict(p) | {"pay_date_fmt": fmt_date(p["pay_date"])} for p in all_payments]
    return render_template("reports.html", stats=stats, by_method=by_method,
        by_plan=by_plan, payments=payments_data)

# ── WHATSAPP REMINDERS ───────────────────────────────────────
"""
pywhatkit explained:
- Opens WhatsApp Web in your browser with a pre-filled message
- You just click Send — completely free, uses your own WhatsApp
- Requires: pip install pywhatkit
- Requires: WhatsApp Web logged in on your browser
"""

DEFAULT_TEMPLATE = "Hi {name}! Your {plan} membership at {gym} expires in {days} days. Please renew to continue your fitness journey. Thank you!"

def get_template():
    """Read saved template from a file, or return default."""
    try:
        with open("whatsapp_template.txt", "r") as f:
            return f.read().strip()
    except:
        return DEFAULT_TEMPLATE

def build_message(template, member, days_left_val):
    """Replace placeholders with real member data."""
    return template.replace("{name}", member["name"]) \
                   .replace("{plan}", member["plan"] or "") \
                   .replace("{days}", str(days_left_val) if days_left_val >= 0 else "already") \
                   .replace("{gym}", GYM_NAME)

def send_whatsapp(phone, message):
    """
    Sends WhatsApp message via pywhatkit.
    Opens WhatsApp Web in browser with message pre-filled.
    Returns (success, error_message)
    """
    try:
        import pywhatkit
        # Clean phone number — remove spaces, dashes, brackets
        phone = phone.strip().replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
        # Add India country code if not present
        if not phone.startswith("+"):
            phone = "+91" + phone
        # Send now — opens WhatsApp Web tab in browser
        # wait_time=15 gives 15 seconds to load before sending
        pywhatkit.sendwhatmsg_instantly(phone, message, wait_time=15, tab_close=False)
        return True, None
    except ImportError:
        return False, "pywhatkit not installed. Run: pip install pywhatkit"
    except Exception as e:
        return False, str(e)

@app.route("/reminders")
@login_required
def reminders():
    conn = get_db()
    all_members = conn.execute("SELECT * FROM members ORDER BY expiry_date ASC").fetchall()
    conn.close()

    members_3, members_7, members_expired = [], [], []
    for m in all_members:
        d = days_left(m["expiry_date"])
        row = dict(m) | {"days_left": d, "expiry_fmt": fmt_date(m["expiry_date"])}
        if d < 0:
            members_expired.append(row)
        elif d <= 3:
            members_3.append(row)
        elif d <= 7:
            members_7.append(row)

    template = get_template()
    # Preview using a sample member
    sample = {"name": "Rahul", "plan": "Monthly Plan"}
    preview = build_message(template, sample, 3)

    return render_template("reminders.html",
        members_3=members_3, members_7=members_7, members_expired=members_expired,
        template=template, preview=preview)

@app.route("/reminders/save-template", methods=["POST"])
@login_required
def save_template():
    template = request.form.get("template", DEFAULT_TEMPLATE)
    with open("whatsapp_template.txt", "w") as f:
        f.write(template)
    flash("Message template saved!", "success")
    return redirect(url_for("reminders"))

@app.route("/reminders/send/<mid>", methods=["POST"])
@login_required
def send_reminder(mid):
    conn = get_db()
    m = conn.execute("SELECT * FROM members WHERE id=?", (mid,)).fetchone()
    conn.close()
    if not m:
        flash("Member not found.", "error")
        return redirect(url_for("reminders"))

    d = days_left(m["expiry_date"])
    template = get_template()
    message = build_message(template, m, d)
    success, error = send_whatsapp(m["phone"], message)

    if success:
        flash(f"WhatsApp opened for {m['name']} ({m['phone']}) — check your browser!", "success")
    else:
        # Fallback: show a wa.me link the staff can click manually
        import urllib.parse
        wa_link = f"https://wa.me/91{m['phone'].replace(' ','')}?text={urllib.parse.quote(message)}"
        flash(f"Could not auto-open WhatsApp ({error}). <a href='{wa_link}' target='_blank' style='color:#185FA5;font-weight:600'>Click here to send manually →</a>", "info")

    return redirect(url_for("reminders"))

@app.route("/reminders/send-all", methods=["POST"])
@login_required
def send_all_reminders():
    member_ids = request.form.get("member_ids", "").split(",")
    conn = get_db()
    sent, failed = 0, 0
    template = get_template()
    for mid in member_ids:
        mid = mid.strip()
        if not mid:
            continue
        m = conn.execute("SELECT * FROM members WHERE id=?", (mid,)).fetchone()
        if m:
            d = days_left(m["expiry_date"])
            message = build_message(template, m, d)
            success, _ = send_whatsapp(m["phone"], message)
            if success:
                sent += 1
            else:
                failed += 1
    conn.close()
    if sent:
        flash(f"WhatsApp opened for {sent} member(s) — check your browser tabs!", "success")
    if failed:
        flash(f"{failed} message(s) failed — make sure pywhatkit is installed and WhatsApp Web is open.", "info")
    return redirect(url_for("reminders"))

# ── START ─────────────────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    print(f"\n{'='*50}")
    print(f"  {GYM_NAME} — Billing System")
    print(f"{'='*50}")
    print(f"  Open in browser:  http://localhost:5000")
    print(f"  Other devices:    http://<your-ip>:5000")
    print(f"  Default login:    admin / admin123")
    print(f"{'='*50}\n")
    # host="0.0.0.0" makes it accessible from other devices on same WiFi
    app.run(host="0.0.0.0", port=5000, debug=True)
