"""VoltForge Athletics — marketing site with SQLite-backed classes, trainers, and inquiries."""

from __future__ import annotations

import re
import sqlite3
from datetime import datetime
from pathlib import Path

from flask import Flask, g, jsonify, render_template, request

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "voltforge.db"

app = Flask(__name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[+\d(][\d\s().-]{6,}$")
ALLOWED_GOALS = {
    "strength",
    "fat-loss",
    "athletic-performance",
    "mobility",
    "general-fitness",
}
ALLOWED_PLANS = {"spark", "voltage", "foundry", "undecided"}

TRAINERS_SEED = [
    {
        "name": "Maya Chen",
        "role": "Head Strength Coach",
        "bio": "Former collegiate powerlifter who builds iron-proof programs for first-timers and competitors alike.",
        "focus": "Powerlifting · Hypertrophy",
        "years": 11,
        "image_url": "https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?auto=format&fit=crop&w=800&q=80",
        "image_alt": "Coach Maya Chen cueing a client through a barbell lift on the gym floor",
    },
    {
        "name": "Andre Holt",
        "role": "Performance Director",
        "bio": "Designs sprint, jump, and engine work for athletes who want measurable speed and power on game day.",
        "focus": "Speed · Conditioning",
        "years": 9,
        "image_url": "https://images.unsplash.com/photo-1581009146145-b5ef050c2e1e?auto=format&fit=crop&w=800&q=80",
        "image_alt": "Coach Andre Holt performing a heavy dumbbell press in the VoltForge performance bay",
    },
    {
        "name": "Sofia Reyes",
        "role": "HIIT & Boxing Lead",
        "bio": "Turns high-heart-rate sessions into skill practice — pads, footwork, and intervals that actually transfer.",
        "focus": "Boxing · Metabolic",
        "years": 8,
        "image_url": "https://images.unsplash.com/photo-1605296867304-46d5465a13f1?auto=format&fit=crop&w=800&q=80",
        "image_alt": "Coach Sofia Reyes throwing a focused punch during a boxing conditioning session",
    },
    {
        "name": "Jonah Park",
        "role": "Olympic Lifting Coach",
        "bio": "Breaks the snatch and clean into crisp positions so you leave every session more athletic than you arrived.",
        "focus": "Olympic lifting · Mobility",
        "years": 10,
        "image_url": "https://images.unsplash.com/photo-1526506118085-60ce8714f8c5?auto=format&fit=crop&w=800&q=80",
        "image_alt": "Coach Jonah Park mid-lift with a loaded barbell in a dark strength studio",
    },
    {
        "name": "Elena Voss",
        "role": "Foundational Strength",
        "bio": "Specializes in rebuilding confidence under the bar for members coming back from time off or injury.",
        "focus": "Beginner strength · Rehab-informed",
        "years": 7,
        "image_url": "https://images.unsplash.com/photo-1550345332-09e3ac987658?auto=format&fit=crop&w=800&q=80",
        "image_alt": "Coach Elena Voss training with dumbbells in a brightly lit weights area",
    },
    {
        "name": "Priya Nair",
        "role": "Group Programming Lead",
        "bio": "Writes the floor classes that make VoltForge feel like a team — loud music, precise cues, zero wasted minutes.",
        "focus": "Group fitness · Endurance",
        "years": 6,
        "image_url": "https://images.unsplash.com/photo-1574680096145-d05b474e2155?auto=format&fit=crop&w=800&q=80",
        "image_alt": "Coach Priya Nair lifting a barbell during a group training session",
    },
]

CLASSES_SEED = [
    ("Forge Strength", "Monday", "06:00", "Maya Chen", "Advanced", 14, "Barbell complexes, heavy compounds, and accessory work."),
    ("Voltage HIIT", "Monday", "12:15", "Sofia Reyes", "Intermediate", 18, "Bike, rower, and floor intervals stacked for a 45-minute engine hit."),
    ("Open Iron Floor", "Monday", "17:30", "Elena Voss", "All levels", 30, "Coached open gym with stations and form checks."),
    ("Olympic Lift Lab", "Tuesday", "07:00", "Jonah Park", "Intermediate", 10, "Snatch and clean technique with video review."),
    ("Boxer Conditioning", "Tuesday", "18:00", "Sofia Reyes", "All levels", 16, "Pads, footwork, and bag rounds with metabolic finishers."),
    ("Hypertrophy Blocks", "Wednesday", "06:30", "Maya Chen", "Intermediate", 12, "Tempo work and volume for muscle that lasts."),
    ("Foundations", "Wednesday", "12:00", "Elena Voss", "Beginner", 12, "Squat, hinge, push, pull — the VoltForge starter kit."),
    ("Team Metcon", "Wednesday", "19:00", "Priya Nair", "All levels", 20, "Partner intervals and floor challenges with a crew."),
    ("Speed Mechanics", "Thursday", "07:15", "Andre Holt", "Advanced", 12, "Acceleration drills, jumps, and resisted sprints."),
    ("Mobility Charge", "Thursday", "12:15", "Jonah Park", "All levels", 16, "Hips, shoulders, and breath work that unlocks your lifts."),
    ("Forge Strength", "Thursday", "18:30", "Maya Chen", "Advanced", 14, "Evening heavy day with coach-led waves."),
    ("Voltage HIIT", "Friday", "06:00", "Priya Nair", "Intermediate", 18, "Fast-twitch Friday: short rest, high output."),
    ("Open Iron Floor", "Friday", "17:00", "Andre Holt", "All levels", 30, "Weekend-prep session with optional conditioning finish."),
    ("Boxer Conditioning", "Saturday", "09:00", "Sofia Reyes", "All levels", 16, "90-minute fight-engine workshop."),
    ("Team Metcon", "Saturday", "11:00", "Priya Nair", "All levels", 22, "The loudest hour of the week on the turf."),
    ("Foundations", "Sunday", "10:00", "Elena Voss", "Beginner", 12, "Reset, groove patterns, leave ready for Monday."),
]


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc: BaseException | None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    db = sqlite3.connect(DB_PATH)
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS trainers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            bio TEXT NOT NULL,
            focus TEXT NOT NULL,
            years INTEGER NOT NULL,
            image_url TEXT NOT NULL,
            image_alt TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS classes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            day TEXT NOT NULL,
            time TEXT NOT NULL,
            trainer TEXT NOT NULL,
            intensity TEXT NOT NULL,
            spots INTEGER NOT NULL,
            description TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS inquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            goal TEXT NOT NULL,
            plan TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """
    )
    trainer_count = db.execute("SELECT COUNT(*) FROM trainers").fetchone()[0]
    if trainer_count == 0:
        db.executemany(
            """
            INSERT INTO trainers (name, role, bio, focus, years, image_url, image_alt)
            VALUES (:name, :role, :bio, :focus, :years, :image_url, :image_alt)
            """,
            TRAINERS_SEED,
        )
    class_count = db.execute("SELECT COUNT(*) FROM classes").fetchone()[0]
    if class_count == 0:
        db.executemany(
            """
            INSERT INTO classes (name, day, time, trainer, intensity, spots, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            CLASSES_SEED,
        )
    db.commit()
    db.close()


def validate_inquiry(payload: dict) -> tuple[dict | None, list[str]]:
    errors: list[str] = []
    name = (payload.get("name") or "").strip()
    email = (payload.get("email") or "").strip().lower()
    phone = (payload.get("phone") or "").strip()
    goal = (payload.get("goal") or "").strip()
    plan = (payload.get("plan") or "").strip()
    message = (payload.get("message") or "").strip()

    if len(name) < 2:
        errors.append("Enter your full name.")
    if not EMAIL_RE.match(email):
        errors.append("Enter a valid email address.")
    if not PHONE_RE.match(phone):
        errors.append("Enter a reachable phone number.")
    if goal not in ALLOWED_GOALS:
        errors.append("Choose a training goal.")
    if plan not in ALLOWED_PLANS:
        errors.append("Choose a membership interest.")
    if len(message) < 12:
        errors.append("Tell us a little more about what you want from VoltForge (at least 12 characters).")

    if errors:
        return None, errors

    return {
        "name": name[:80],
        "email": email[:120],
        "phone": phone[:40],
        "goal": goal,
        "plan": plan,
        "message": message[:1000],
        "created_at": datetime.utcnow().isoformat(timespec="seconds") + "Z",
    }, []


@app.route("/")
def home():
    db = get_db()
    trainers = db.execute(
        "SELECT name, role, bio, focus, years, image_url, image_alt FROM trainers ORDER BY years DESC"
    ).fetchall()
    classes = db.execute(
        "SELECT name, day, time, trainer, intensity, spots, description FROM classes ORDER BY "
        "CASE day "
        "WHEN 'Monday' THEN 1 WHEN 'Tuesday' THEN 2 WHEN 'Wednesday' THEN 3 "
        "WHEN 'Thursday' THEN 4 WHEN 'Friday' THEN 5 WHEN 'Saturday' THEN 6 ELSE 7 END, time"
    ).fetchall()
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return render_template("index.html", trainers=trainers, classes=classes, days=days)


@app.route("/api/inquire", methods=["POST"])
def inquire():
    payload = request.get_json(silent=True) or request.form.to_dict()
    record, errors = validate_inquiry(payload)
    if errors:
        return jsonify({"ok": False, "errors": errors}), 400

    db = get_db()
    db.execute(
        """
        INSERT INTO inquiries (name, email, phone, goal, plan, message, created_at)
        VALUES (:name, :email, :phone, :goal, :plan, :message, :created_at)
        """,
        record,
    )
    db.commit()
    return jsonify(
        {
            "ok": True,
            "message": f"You're on the VoltForge list, {record['name'].split()[0]}. A coach will reach out within one business day.",
        }
    )


init_db()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
