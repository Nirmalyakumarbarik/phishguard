from flask import Flask, render_template, request, jsonify, redirect, url_for, send_file
import json, os, time, hashlib, sqlite3
from datetime import datetime
from osint import scrape_osint
from ai_engine import generate_phishing_email, generate_awareness_report
from pdf_report import create_pdf_report

app = Flask(__name__)
DB = "data/lab.db"

def init_db():
    os.makedirs("data", exist_ok=True)
    os.makedirs("reports", exist_ok=True)
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS campaigns (
        id TEXT PRIMARY KEY, name TEXT, email TEXT, company TEXT,
        osint_data TEXT, phishing_email TEXT, created_at TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        campaign_id TEXT, event TEXT, ip TEXT,
        user_agent TEXT, timestamp TEXT, extra TEXT
    )""")
    conn.commit(); conn.close()

def db():
    return sqlite3.connect(DB)

def log_event(campaign_id, event, extra=""):
    conn = db()
    conn.execute("INSERT INTO events (campaign_id, event, ip, user_agent, timestamp, extra) VALUES (?,?,?,?,?,?)",
        (campaign_id, event, request.remote_addr,
         request.headers.get("User-Agent",""), datetime.now().strftime("%Y-%m-%d %H:%M:%S"), extra))
    conn.commit(); conn.close()

# ── Routes ─────────────────────────────────────────────────────────────────

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/dashboard")
def dashboard():
    conn = db()
    campaigns = conn.execute("SELECT * FROM campaigns ORDER BY created_at DESC").fetchall()
    events    = conn.execute("SELECT * FROM events ORDER BY timestamp DESC LIMIT 50").fetchall()
    stats = {
        "total":     conn.execute("SELECT COUNT(*) FROM campaigns").fetchone()[0],
        "clicked":   conn.execute("SELECT COUNT(DISTINCT campaign_id) FROM events WHERE event='link_clicked'").fetchone()[0],
        "submitted": conn.execute("SELECT COUNT(DISTINCT campaign_id) FROM events WHERE event='credentials_submitted'").fetchone()[0],
    }
    conn.close()
    return render_template("dashboard.html", campaigns=campaigns, events=events, stats=stats)

@app.route("/simulate")
def simulate():
    return render_template("simulate.html")

# Step 1 – OSINT + generate campaign
@app.route("/api/create-campaign", methods=["POST"])
def create_campaign():
    data    = request.json
    name    = data.get("name","").strip()
    email   = data.get("email","").strip()
    company = data.get("company","").strip()
    if not name:
        return jsonify({"error": "Name is required"}), 400

    cid        = hashlib.md5(f"{name}{email}{time.time()}".encode()).hexdigest()[:10]
    osint_data = scrape_osint(name, company)
    phish_html = generate_phishing_email(name, company, osint_data)
    phish_link = f"{request.host_url}phish/{cid}"

    conn = db()
    conn.execute("INSERT INTO campaigns VALUES (?,?,?,?,?,?,?)",
        (cid, name, email, company,
         json.dumps(osint_data), phish_html,
         datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit(); conn.close()

    return jsonify({
        "campaign_id": cid,
        "phish_link":  phish_link,
        "osint":       osint_data,
        "email_preview": phish_html
    })

# Step 2 – Target clicks the phishing link
@app.route("/phish/<cid>")
def phish(cid):
    conn = db()
    row  = conn.execute("SELECT * FROM campaigns WHERE id=?", (cid,)).fetchone()
    conn.close()
    if not row:
        return "Link not found", 404
    log_event(cid, "link_clicked")
    name    = row[1]
    company = row[3]
    return render_template("fake_login.html", cid=cid, name=name, company=company)

# Step 3 – Target submits fake credentials
@app.route("/submit/<cid>", methods=["POST"])
def submit_creds(cid):
    log_event(cid, "credentials_submitted",
              extra=f"user={request.form.get('username','')}")
    return redirect(url_for("reveal", cid=cid, caught="1"))

# Step 4 – Reveal page (also reached if they back-navigate)
@app.route("/reveal/<cid>")
def reveal(cid):
    caught = request.args.get("caught","0") == "1"
    conn   = db()
    row    = conn.execute("SELECT * FROM campaigns WHERE id=?", (cid,)).fetchone()
    conn.close()
    if not row:
        return "Not found", 404
    osint = json.loads(row[4])
    return render_template("reveal.html", cid=cid, caught=caught,
                           name=row[1], company=row[3], osint=osint)

# Step 5 – Generate PDF awareness report
@app.route("/report/<cid>")
def get_report(cid):
    conn   = db()
    row    = conn.execute("SELECT * FROM campaigns WHERE id=?", (cid,)).fetchone()
    events = conn.execute("SELECT * FROM events WHERE campaign_id=?", (cid,)).fetchall()
    conn.close()
    if not row:
        return "Not found", 404
    osint    = json.loads(row[4])
    tips     = generate_awareness_report(row[1], row[3], osint, events)
    pdf_path = create_pdf_report(cid, row[1], row[3], osint, events, tips)
    return send_file(pdf_path, as_attachment=True,
                     download_name=f"awareness_report_{row[1].replace(' ','_')}.pdf")

# Live stats API for dashboard
@app.route("/api/stats")
def api_stats():
    conn = db()
    campaigns = conn.execute("SELECT * FROM campaigns ORDER BY created_at DESC LIMIT 20").fetchall()
    events    = conn.execute("SELECT * FROM events ORDER BY timestamp DESC LIMIT 30").fetchall()
    conn.close()
    return jsonify({
        "campaigns": [{"id":r[0],"name":r[1],"company":r[3],"created":r[6]} for r in campaigns],
        "events":    [{"id":r[0],"campaign":r[1],"event":r[2],"time":r[5]} for r in events]
    })

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
