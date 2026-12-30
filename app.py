from flask import Flask, render_template, request, jsonify
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret")
DB = os.path.join(app.instance_path, "helpdesk.db")
os.makedirs(app.instance_path, exist_ok=True)

def connect():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def initialize():
    with connect() as db:
        db.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            subject TEXT NOT NULL,
            message TEXT NOT NULL,
            priority TEXT DEFAULT 'Medium',
            status TEXT DEFAULT 'Open',
            created_at TEXT NOT NULL
        )
        """)
        db.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """)

def get_stats():
    with connect() as db:
        total = db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
        opened = db.execute("SELECT COUNT(*) FROM tickets WHERE status='Open'").fetchone()[0]
        progress = db.execute("SELECT COUNT(*) FROM tickets WHERE status='In Progress'").fetchone()[0]
        resolved = db.execute("SELECT COUNT(*) FROM tickets WHERE status='Resolved'").fetchone()[0]
    return {"total": total, "open": opened, "progress": progress, "resolved": resolved}

@app.route("/")
def index():
    with connect() as db:
        tickets = db.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()
    return render_template("index.html", tickets=tickets, stats=get_stats())

@app.route("/api/tickets", methods=["GET", "POST"])
def tickets_api():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        name = data.get("name", "").strip()
        email = data.get("email", "").strip()
        subject = data.get("subject", "").strip()
        message = data.get("message", "").strip()
        priority = data.get("priority", "Medium")
        if not all([name, email, subject, message]):
            return jsonify({"success": False, "error": "Please complete all fields."}), 400
        if priority not in ["Low", "Medium", "High"]:
            priority = "Medium"
        with connect() as db:
            cur = db.execute("""
                INSERT INTO tickets(name,email,subject,message,priority,status,created_at)
                VALUES(?,?,?,?,?,'Open',?)
            """, (name,email,subject,message,priority,datetime.now().strftime("%d %b %Y, %I:%M %p")))
            ticket_id = cur.lastrowid
        return jsonify({"success": True, "ticket_id": ticket_id})
    with connect() as db:
        rows = db.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()
    return jsonify([dict(row) for row in rows])

@app.route("/api/tickets/<int:ticket_id>", methods=["PATCH", "DELETE"])
def ticket_detail(ticket_id):
    with connect() as db:
        existing = db.execute("SELECT * FROM tickets WHERE id=?", (ticket_id,)).fetchone()
        if not existing:
            return jsonify({"error": "Ticket not found"}), 404
        if request.method == "DELETE":
            db.execute("DELETE FROM tickets WHERE id=?", (ticket_id,))
            return jsonify({"success": True})
        data = request.get_json(silent=True) or {}
        status = data.get("status")
        if status not in ["Open", "In Progress", "Resolved"]:
            return jsonify({"error": "Invalid status"}), 400
        db.execute("UPDATE tickets SET status=? WHERE id=?", (status, ticket_id))
    return jsonify({"success": True})

def bot_reply(message):
    text = message.lower()
    if any(word in text for word in ["hello", "hi", "hey"]):
        return "Hello! Welcome to NovaDesk Support. How can I help you today?"
    if any(word in text for word in ["password", "login", "account"]):
        return "For account access issues, use the password reset option on your login page. If the issue continues, create a support ticket so our team can help."
    if any(word in text for word in ["payment", "billing", "refund"]):
        return "For billing or payment questions, please share the transaction details in a support ticket. Never share your password or full card number."
    if any(word in text for word in ["ticket", "support", "agent", "human"]):
        return "I can help you create a support ticket. Use the Create Ticket form and our support team can review your request."
    if any(word in text for word in ["technical", "error", "bug", "problem"]):
        return "Please try refreshing the page and checking your internet connection. If the problem continues, create a ticket with the error details."
    if "thank" in text:
        return "You're welcome! I'm happy to help."
    return "Thanks for contacting NovaDesk. I can help with account access, billing, and technical support. For a specific issue, please create a support ticket."

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()
    if not message:
        return jsonify({"error": "Please enter a message."}), 400
    reply = bot_reply(message)
    now = datetime.now().strftime("%d %b %Y, %I:%M %p")
    with connect() as db:
        db.execute("INSERT INTO messages(sender,message,created_at) VALUES(?,?,?)", ("You", message, now))
        db.execute("INSERT INTO messages(sender,message,created_at) VALUES(?,?,?)", ("NovaDesk Bot", reply, now))
    return jsonify({"reply": reply, "mode": "local"})

@app.route("/api/history")
def history():
    with connect() as db:
        rows = db.execute("SELECT * FROM messages ORDER BY id DESC LIMIT 40").fetchall()
    return jsonify([dict(row) for row in reversed(rows)])

@app.route("/api/stats")
def stats():
    return jsonify(get_stats())

initialize()

if __name__ == "__main__":
    app.run(debug=True, port=5001)
