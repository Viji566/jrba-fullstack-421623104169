from flask import Flask, jsonify, g, request, session, render_template
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
from pathlib import Path
import datetime
import pricing
import os 

app = Flask(__name__, template_folder="frontend/templates")

BASE_DIR = Path(__file__).resolve().parent

APP_ENV = os.environ.get("APP_ENV", "development")
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-secret")

if APP_ENV == "production":
    if not SECRET_KEY or SECRET_KEY == "dev-only-secret":
        raise RuntimeError("SECRET_KEY must be set in production")

app.config.update(
    SECRET_KEY=SECRET_KEY,
    SESSION_COOKIE_SECURE=(APP_ENV == "production"),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

DATABASE = Path(
    os.environ.get(
        "DATABASE_PATH",
        str(BASE_DIR / "arena.db")
    )
)


# Login Required Decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({
                "error": "Login required"
            }), 401

        return f(*args, **kwargs)

    return decorated_function


def role_required(*allowed_roles):
    def decorator(f):
        @wraps(f)
        @login_required
        def decorated_function(*args, **kwargs):
            if session.get("role") not in allowed_roles:
                return jsonify({
                    "error": "Access denied: insufficient permissions"
                }), 403

            return f(*args, **kwargs)

        return decorated_function
    return decorator


@app.route("/api/owner/dashboard", methods=["GET"])
@role_required("owner")
def owner_dashboard():
    db = get_db()

    total_users = db.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    total_bookings = db.execute(
        "SELECT COUNT(*) FROM bookings"
    ).fetchone()[0]

    return jsonify({
        "message": "Owner dashboard access successful",
        "total_users": total_users,
        "total_bookings": total_bookings
    }), 200

@app.route("/api/staff/dashboard", methods=["GET"])
@role_required("staff")
def staff_dashboard():
    db = get_db()

    total_bookings = db.execute(
        "SELECT COUNT(*) FROM bookings"
    ).fetchone()[0]

    return jsonify({
        "message": "Staff dashboard access successful",
        "total_bookings": total_bookings
    }), 200


# Database Connection
def get_db():
    if "db" not in g:
        database_path = app.config.get("DATABASE", DATABASE)
        g.db = sqlite3.connect(database_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db

# Close Database
@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)

    if db is not None:
        db.close()


# Initialize Database
def init_db():
    db = get_db()

    schema = (BASE_DIR / "schema.sql").read_text(encoding="utf-8")

    db.executescript(schema)

    user_exists = db.execute(
        "SELECT 1 FROM users WHERE email = ?",
        ("test@example.com",)
    ).fetchone()

    court_exists = db.execute(
        "SELECT 1 FROM courts WHERE name = ?",
        ("Football Court 1",)
    ).fetchone()

    if not user_exists and not court_exists:
        seed = (BASE_DIR / "seed.sql").read_text(encoding="utf-8")
        db.executescript(seed)

    db.commit()


# Home API
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/login")
def login_page():
    return render_template("login.html")


@app.route("/register")
def register_page():
    return render_template("register.html")

@app.route("/booking")
def booking_page():
    return render_template("booking.html")


# Health API
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "env": APP_ENV,
        "status": "ok"
    })


# Get All Courts
@app.route("/api/courts", methods=["GET"])
def get_courts():
    db = get_db()

    courts = db.execute("""
        SELECT id, name, sport, price_per_hour, is_active
        FROM courts
        WHERE is_active = 1
        ORDER BY id
    """).fetchall()

    return jsonify({
        "courts": [dict(court) for court in courts]
    }), 200


# Get Price Quote
@app.route("/api/quote", methods=["GET"])
def get_quote():
    court_id = request.args.get("court_id")
    play_date = request.args.get("date")
    start_hour = request.args.get("start_hour")
    hours = request.args.get("hours")

    if not all([court_id, play_date, start_hour, hours]):
        return jsonify({"error": "All quote parameters are required"}), 400

    try:
        court_id = int(court_id)
        start_hour = int(start_hour)
        hours = int(hours)
        datetime.date.fromisoformat(play_date)
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid quote details"}), 400

    error = pricing.check_slot(start_hour, hours)
    if error:
        return jsonify({"error": error}), 400

    db = get_db()

    court = db.execute("""
        SELECT id, price_per_hour
        FROM courts
        WHERE id = ? AND is_active = 1
    """, (court_id,)).fetchone()

    if court is None:
        return jsonify({"error": "Court not found"}), 404

    result = pricing.quote(
        court["price_per_hour"],
        play_date,
        start_hour,
        hours
    )

    return jsonify({
        "court_id": court_id,
        "date": play_date,
        "start_hour": start_hour,
        "hours": hours,
        "lines": result["lines"],
        "subtotal": result["subtotal"],
        "gst": result["gst"],
        "total": result["total"]
    }), 200

# Get Single Court
@app.route("/api/courts/<int:court_id>", methods=["GET"])
def get_court(court_id):
    db = get_db()

    court = db.execute("""
        SELECT id, name, sport, price_per_hour, is_active
        FROM courts
        WHERE id = ? AND is_active = 1
    """, (court_id,)).fetchone()

    if court is None:
        return jsonify({
            "error": "Court not found"
        }), 404

    return jsonify({
        "court": dict(court)
    }), 200


# Get Available Court Slots
@app.route("/api/courts/<int:court_id>/slots", methods=["GET"])
def get_court_slots(court_id):
    db = get_db()

    court = db.execute("""
        SELECT id, name
        FROM courts
        WHERE id = ? AND is_active = 1
    """, (court_id,)).fetchone()

    if court is None:
        return jsonify({"error": "Court not found"}), 404

    play_date = request.args.get("date")

    if not play_date:
        return jsonify({
            "error": "Date parameter is required"
        }), 400

    try:
        datetime.date.fromisoformat(play_date)
    except ValueError:
        return jsonify({
            "error": "Invalid date format. Use YYYY-MM-DD"
        }), 400

    bookings = db.execute("""
        SELECT start_hour, hours
        FROM bookings
        WHERE court_id = ?
          AND play_date = ?
          AND status = 'booked'
    """, (court_id, play_date)).fetchall()

    booked_hours = set()

    for booking in bookings:
        for hour in range(
            booking["start_hour"],
            booking["start_hour"] + booking["hours"]
        ):
            booked_hours.add(hour)

    slots = []

    for hour in range(6, 22):
        slots.append({
            "start_hour": hour,
            "time": f"{hour:02d}:00",
            "available": hour not in booked_hours
        })

    return jsonify({
        "court_id": court_id,
        "date": play_date,
        "slots": slots
    }), 200


@app.route("/api/bookings", methods=["POST"])
@login_required
def create_booking():
    data = request.get_json()

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    court_id = data.get("court_id")
    play_date = data.get("play_date", "")
    start_hour = data.get("start_hour")
    hours = data.get("hours")

    if not all([court_id, play_date, start_hour, hours]):
        return jsonify({"error": "All booking fields are required"}), 400

    try:
        court_id = int(court_id)
        start_hour = int(start_hour)
        hours = int(hours)

        from datetime import date
        date.fromisoformat(play_date)

    except (ValueError, TypeError):
        return jsonify({"error": "Invalid booking details"}), 400

    if start_hour < 6 or start_hour > 21:
        return jsonify({"error": "Start hour must be between 6 and 21"}), 400

    if hours < 1 or hours > 3 or start_hour + hours > 22:
        return jsonify({"error": "Invalid booking duration"}), 400

    db = get_db()

    court = db.execute("""
        SELECT id, name, price_per_hour
        FROM courts
        WHERE id = ? AND is_active = 1
    """, (court_id,)).fetchone()

    if court is None:
        return jsonify({"error": "Court not found"}), 404

    existing = db.execute("""
        SELECT id FROM bookings
        WHERE court_id = ?
        AND play_date = ?
        AND status = 'booked'
        AND start_hour < ?
        AND start_hour + hours > ?
    """, (
        court_id,
        play_date,
        start_hour + hours,
        start_hour
    )).fetchone()

    if existing:
        return jsonify({"error": "Selected slot is already booked"}), 409

    quote_result = pricing.quote(
    court["price_per_hour"],
    play_date,
    start_hour,
    hours
)

    amount = quote_result["total"]

    cursor = db.execute("""
        INSERT INTO bookings (
            user_id, court_id, play_date,
            start_hour, hours, amount, status
        )
        VALUES (?, ?, ?, ?, ?, ?, 'booked')
    """, (
        session["user_id"],
        court_id,
        play_date,
        start_hour,
        hours,
        amount
    ))

    db.commit()

    return jsonify({
        "message": "Booking successful",
        "booking_id": cursor.lastrowid,
        "court": court["name"],
        "play_date": play_date,
        "start_hour": start_hour,
        "hours": hours,
        "amount": amount
    }), 201


@app.route("/api/bookings", methods=["GET"])
@login_required
def get_my_bookings():
    db = get_db()

    bookings = db.execute("""
        SELECT
            b.id,
            c.name AS court_name,
            c.sport,
            b.play_date,
            b.start_hour,
            b.hours,
            b.amount,
            b.status
        FROM bookings b
        JOIN courts c ON b.court_id = c.id
        WHERE b.user_id = ?
        ORDER BY b.play_date DESC, b.start_hour DESC
    """, (session["user_id"],)).fetchall()

    return jsonify({
        "bookings": [dict(booking) for booking in bookings]
    }), 200


@app.route("/api/bookings/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    db = get_db()

    booking = db.execute("""
        SELECT id, status
        FROM bookings
        WHERE id = ? AND user_id = ?
    """, (booking_id, session["user_id"])).fetchone()

    if booking is None:
        return jsonify({"error": "Booking not found"}), 404

    if booking["status"] == "cancelled":
        return jsonify({"error": "Booking already cancelled"}), 400

    db.execute("""
        UPDATE bookings
        SET status = 'cancelled'
        WHERE id = ? AND user_id = ?
    """, (booking_id, session["user_id"]))

    db.commit()

    return jsonify({
        "message": "Booking cancelled successfully",
        "booking_id": booking_id
    }), 200


# Register API
@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({
            "error": "Name, email and password are required"
        }), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must contain at least 8 characters"
        }), 400

    password_hash = generate_password_hash(password)

    db = get_db()

    try:
        cursor = db.execute("""
            INSERT INTO users (name, email, password_hash, role)
            VALUES (?, ?, ?, 'customer')
        """, (name, email, password_hash))

        db.commit()

        return jsonify({
            "message": "Registration successful",
            "user_id": cursor.lastrowid,
            "name": name,
            "email": email
        }), 201

    except sqlite3.IntegrityError:
        db.rollback()

        return jsonify({
            "error": "Email address already registered"
        }), 409


# Login API
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "error": "Email and password are required"
        }), 400

    db = get_db()

    user = db.execute("""
        SELECT id, name, email, password_hash, role
        FROM users
        WHERE email = ?
    """, (email,)).fetchone()

    if user is None or not check_password_hash(
        user["password_hash"], password
    ):
        return jsonify({
            "error": "Invalid email or password"
        }), 401

    session.clear()
    session["user_id"] = user["id"]
    session["role"] = user["role"]

    return jsonify({
        "message": "Login successful",
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        }
    }), 200


# Logout API
@app.route("/api/logout", methods=["POST"])
def logout():
    if "user_id" not in session:
        return jsonify({
            "error": "You are not logged in"
        }), 401

    session.clear()

    return jsonify({
        "message": "Logout successful"
    }), 200


# Protected Profile API
@app.route("/api/me", methods=["GET"])
@login_required
def get_current_user():
    db = get_db()

    user = db.execute("""
        SELECT id, name, email, role
        FROM users
        WHERE id = ?
    """, (session["user_id"],)).fetchone()

    if user is None:
        session.clear()

        return jsonify({
            "error": "User not found"
        }), 404

    return jsonify({
        "user": dict(user)
    }), 200


# Run Flask Application
# Initialize database for production deployment
if APP_ENV == "production":
    with app.app_context():
        init_db()


# Run Flask Application
if __name__ == "__main__":
    app.run(debug=(APP_ENV != "production"))