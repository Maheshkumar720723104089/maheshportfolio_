"""
Maheshkumar K — Personal Portfolio
Backend: Flask + SQLite

Run:
    pip install -r requirements.txt
    python app.py
Then open http://127.0.0.1:5000
"""

from flask import Flask, render_template, request, jsonify
import sqlite3
import os
import re
import json
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "portfolio.db")

app = Flask(__name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ---------------------------------------------------------------------------
# Database setup
# ---------------------------------------------------------------------------
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables and seed project data if the database is new."""
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slug TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            card_summary TEXT NOT NULL,     -- 1-liner shown on the project card
            description TEXT NOT NULL,      -- short paragraph shown in the modal
            tech_stack TEXT NOT NULL,       -- pipe separated, shown as chips on the card
            tech_details TEXT NOT NULL,     -- JSON list of {"name":..,"desc":..}
            modules TEXT,                   -- JSON list of strings, NULL if none
            institution TEXT,               -- optional affiliation note, NULL if none
            certificate_url TEXT,           -- NULL if no certificate for this project
            screenshot_url TEXT             -- pipe separated image paths, NULL = placeholder
        )
        """
    )

    cur.execute("SELECT COUNT(*) AS c FROM projects")
    if cur.fetchone()["c"] == 0:
        emergency_tech = [
            {"name": "HTML5", "desc": "Structure for the reporting and volunteer interfaces."},
            {"name": "CSS3", "desc": "Clean, responsive styling across the app."},
            {"name": "JavaScript", "desc": "Front-end interactivity and form handling."},
            {"name": "Python (Flask)", "desc": "Backend server, routing, and API logic."},
            {"name": "SQLite", "desc": "Stores emergency reports, volunteers, and status updates."},
        ]

        auravision_tech = [
            {"name": "Python", "desc": "Core language for the entire system."},
            {"name": "OpenCV (cv2)", "desc": "Captures video and handles face detection and image preprocessing."},
            {"name": "Haar Cascade Classifier", "desc": "Fast, real-time face detection using a pre-trained model."},
            {"name": "LBPH Face Recognizer", "desc": "Robust face recognition — works well with small datasets and varying light."},
            {"name": "NumPy", "desc": "Array and matrix operations for image data."},
            {"name": "Pandas", "desc": "Builds and updates the CSV attendance records."},
            {"name": "Flask", "desc": "Lightweight web interface and REST API."},
            {"name": "Flask-CORS", "desc": "Enables communication between frontend and backend across origins."},
            {"name": "Docker", "desc": "Packages the app and dependencies for consistent, portable deployment."},
            {"name": "Cross-platform", "desc": "Runs on Windows and other major operating systems."},
        ]

        auravision_modules = [
            "User Registration Module",
            "Training Module",
            "Recognition Module",
            "Attendance Module",
            "API Module",
        ]

        projects = [
            (
                "emergency-response-system",
                "Emergency Response System",
                "A web-based emergency reporting platform that connects people "
                "in need with nearby volunteers who can help until official "
                "services arrive.",
                "In emergencies like road accidents or medical crises, a fast "
                "response can save lives. This web app lets users report an "
                "emergency — location, type, and description — through a "
                "simple interface, and alerts registered volunteers in real "
                "time so they can respond quickly. It's built with Flask on "
                "the backend, HTML/CSS/JavaScript on the frontend, and SQLite "
                "for storing reports, volunteers, and status updates.",
                "HTML|CSS|JavaScript|Python|Flask|SQLite",
                json.dumps(emergency_tech),
                None,
                None,
                "https://drive.google.com/file/d/1rrjGDUK-t7UIslIcsdHYlTRLFzQ6ssek/view?usp=drivesdk",
                "/static/img/projects/emergency-response-output-1.jpg|"
                "/static/img/projects/emergency-response-output-2.jpg",
            ),
            (
                "auravision-smart-attendance",
                "AURAVISION — Smart Attendance System",
                "An automated attendance system using face recognition to "
                "identify students and record attendance with accurate date "
                "and time.",
                "AURAVISION automates attendance in schools — especially "
                "useful in rural or under-resourced institutions — replacing "
                "slow, error-prone manual registers and closing the door on "
                "proxy attendance. It uses face recognition and computer "
                "vision for real-time, contactless attendance: a Haar "
                "Cascade classifier detects faces, and an LBPH recognizer "
                "matches them against a stored dataset. Once matched, "
                "attendance is logged instantly with date and time into a "
                "structured CSV file — no manual entry required. It's "
                "cost-effective and easy to deploy with minimal training, "
                "and its digital records can also support transparent "
                "reporting for programs like mid-day meal schemes.",
                "Python|OpenCV|Haar Cascade|LBPH|CSV",
                json.dumps(auravision_tech),
                json.dumps(auravision_modules),
                None,
                None,
                "/static/img/projects/auravision-output-1.jpg|"
                "/static/img/projects/auravision-output-2.jpg",
            ),
        ]
        cur.executemany(
            """
            INSERT INTO projects
                (slug, title, card_summary, description, tech_stack,
                 tech_details, modules, institution, certificate_url, screenshot_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            projects,
        )

    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/projects", methods=["GET"])
def get_projects():
    conn = get_db()
    rows = conn.execute("SELECT * FROM projects ORDER BY id ASC").fetchall()
    conn.close()

    projects = []
    for r in rows:
        projects.append(
            {
                "slug": r["slug"],
                "title": r["title"],
                "card_summary": r["card_summary"],
                "description": r["description"],
                "tech_stack": r["tech_stack"].split("|"),
                "tech_details": json.loads(r["tech_details"]),
                "modules": json.loads(r["modules"]) if r["modules"] else None,
                "institution": r["institution"],
                "certificate_url": r["certificate_url"],
                # Empty list -> frontend shows a clearly marked placeholder.
                "screenshots": r["screenshot_url"].split("|") if r["screenshot_url"] else [],
            }
        )
    return jsonify(projects)


@app.route("/api/contact", methods=["POST"])
def contact():
    data = request.get_json(silent=True) or request.form

    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    message = (data.get("message") or "").strip()

    if not name or not email or not message:
        return jsonify({"ok": False, "error": "All fields are required."}), 400
    if not EMAIL_RE.match(email):
        return jsonify({"ok": False, "error": "Please enter a valid email address."}), 400
    if len(message) > 5000:
        return jsonify({"ok": False, "error": "Message is too long."}), 400

    conn = get_db()
    conn.execute(
        "INSERT INTO messages (name, email, message, created_at) VALUES (?, ?, ?, ?)",
        (name, email, message, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()

    return jsonify({"ok": True, "message": "Thanks — your message has been received."})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
else:
    # also initialize when imported by a WSGI server (e.g. gunicorn on Heroku)
    init_db()
