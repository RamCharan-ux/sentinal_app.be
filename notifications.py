"""
notifications.py

Blueprint for:
- Receiving periodic location updates from clients and storing them in a local SQLite DB.
- Receiving alert triggers (from device/Python script) and notifying:
   1) users (within 500 m) who provided telegram_chat_id,
   2) configured teammate Telegram accounts (up to 6).

Environment variables:
- TELEGRAM_BOT_TOKEN  (required to actually send messages)
- TEAMMATE_CHAT_IDS   (comma-separated e.g. "1111,2222,3333" — up to 6 will be used)
- ALERT_SECRET        (optional; if set, device must send this in header X-Alert-Secret or as json.secret)
- NOTIF_DB_PATH       (optional path to sqlite DB; default: user_locations.db)

Integration:
- Register in your main app (app.py): app.register_blueprint(notifications_bp, url_prefix="/api")
- This blueprint does not require your auth decorator by default — you can add require_auth if you want.
"""

import os
import math
import sqlite3
import requests
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app

# --- Configuration from environment ---
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage" if TELEGRAM_BOT_TOKEN else None

# Comma-separated teammate chat IDs
TEAMMATE_CHAT_IDS = [c.strip() for c in os.environ.get("TEAMMATE_CHAT_IDS", "").split(",") if c.strip()]

# Optional secret for device scripts to call /api/alert
ALERT_SECRET = os.environ.get("ALERT_SECRET", "").strip()

# DB location
DB_PATH = os.environ.get("NOTIF_DB_PATH", "user_locations.db")

notifications_bp = Blueprint("notifications", __name__)

# -------------------------
# DB helpers & init
# -------------------------
def get_db_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_conn()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS user_locations (
            user_id TEXT PRIMARY KEY,
            latitude REAL,
            longitude REAL,
            telegram_chat_id TEXT,
            last_update TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            latitude REAL,
            longitude REAL,
            ts TEXT
        )
    """)
    conn.commit()
    conn.close()

# Ensure DB exists
init_db()

# -------------------------
# Utilities
# -------------------------
def haversine_km(lat1, lon1, lat2, lon2):
    # returns distance in kilometers
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) *
         math.cos(math.radians(lat2)) * math.sin(dlon/2)**2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

def send_telegram_message(chat_id, text):
    if not TELEGRAM_API_URL:
        current_app.logger.warning("TELEGRAM_BOT_TOKEN not configured; not sending message to %s", chat_id)
        return False
    payload = {"chat_id": str(chat_id), "text": text, "parse_mode": "Markdown"}
    try:
        r = requests.post(TELEGRAM_API_URL, json=payload, timeout=10)
        if not r.ok:
            current_app.logger.error("Telegram send failed (%s): %s", r.status_code, r.text)
            return False
        return True
    except Exception as e:
        current_app.logger.exception("Telegram send exception: %s", e)
        return False

# -------------------------
# Routes
# -------------------------

@notifications_bp.route("/update_location", methods=["POST"])
def update_location():
    """
    POST JSON: { user_id, latitude, longitude, telegram_chat_id (optional) }
    Stores or updates the user's last known location.
    """
    data = request.get_json(force=True, silent=True) or {}
    user_id = data.get("user_id")
    lat = data.get("latitude")
    lon = data.get("longitude")
    chat_id = data.get("telegram_chat_id")

    if not user_id or lat is None or lon is None:
        return jsonify(ok=False, error="Missing user_id / latitude / longitude"), 400

    try:
        conn = get_db_conn()
        c = conn.cursor()
        c.execute("""
            INSERT OR REPLACE INTO user_locations (user_id, latitude, longitude, telegram_chat_id, last_update)
            VALUES (?, ?, ?, ?, ?)
        """, (str(user_id), float(lat), float(lon), str(chat_id) if chat_id else None, datetime.utcnow().isoformat()))
        conn.commit()
        conn.close()
        return jsonify(ok=True, message="location_saved", user_id=user_id)
    except Exception as e:
        current_app.logger.exception("Failed to save location: %s", e)
        return jsonify(ok=False, error="db_error"), 500


@notifications_bp.route("/alert", methods=["POST"])
def alert():
    """
    Device/Script triggers an alert:

    POST JSON: { latitude, longitude, secret (optional) }
    or send header: X-Alert-Secret: <ALERT_SECRET> if ALERT_SECRET configured.

    Behavior:
      - store alert in alerts table
      - compute users within 0.5 km (500 m)
      - send Telegram messages to those users (if they have stored telegram_chat_id)
      - also send message to configured TEAMMATE_CHAT_IDS (up to 6)
    """
    # check secret if configured
    if ALERT_SECRET:
        header_secret = request.headers.get("X-Alert-Secret", "")
        body = request.get_json(force=True, silent=True) or {}
        body_secret = body.get("secret", "")
        if header_secret != ALERT_SECRET and body_secret != ALERT_SECRET:
            return jsonify(ok=False, error="Invalid alert secret"), 403
    else:
        body = request.get_json(force=True, silent=True) or {}

    data = request.get_json(force=True, silent=True) or {}
    alert_lat = data.get("latitude")
    alert_lon = data.get("longitude")
    if alert_lat is None or alert_lon is None:
        return jsonify(ok=False, error="Missing latitude/longitude"), 400

    try:
        conn = get_db_conn()
        c = conn.cursor()
        ts = datetime.utcnow().isoformat()
        c.execute("INSERT INTO alerts (latitude, longitude, ts) VALUES (?, ?, ?)",
                  (float(alert_lat), float(alert_lon), ts))
        conn.commit()

        c.execute("SELECT user_id, latitude, longitude, telegram_chat_id FROM user_locations")
        rows = c.fetchall()
        conn.close()
    except Exception as e:
        current_app.logger.exception("DB read error: %s", e)
        return jsonify(ok=False, error="db_error"), 500

    # find nearby users
    nearby = []
    for r in rows:
        try:
            u_lat = float(r["latitude"])
            u_lon = float(r["longitude"])
        except Exception:
            continue
        dist_km = haversine_km(alert_lat, alert_lon, u_lat, u_lon)
        if dist_km <= 0.5:
            if r["telegram_chat_id"]:
                nearby.append({"user_id": r["user_id"], "chat_id": r["telegram_chat_id"], "distance_km": dist_km})

    alerted = []

    # message to nearby users
    msg = ("🚨 ALERT NEAR YOU! 🚨\n\n"
           "An incident was reported near your area.\n"
           f"Location: ({float(alert_lat):.5f}, {float(alert_lon):.5f})\n"
           "Please stay alert and safe.")
    for u in nearby:
        if send_telegram_message(u["chat_id"], msg):
            alerted.append({"to_user": u["user_id"], "chat_id": u["chat_id"]})

    # message to teammate accounts (configured via TEAMMATE_CHAT_IDS)
    for team_chat in TEAMMATE_CHAT_IDS[:6]:
        if send_telegram_message(team_chat, f"🧑‍💻 [TEAM ALERT] An alert occurred at ({float(alert_lat):.5f}, {float(alert_lon):.5f})"):
            alerted.append({"to_team_chat": team_chat})

    return jsonify(ok=True, alerted=alerted, nearby_count=len(nearby))


@notifications_bp.route("/nearby_users", methods=["GET"])
def nearby_users_debug():
    """
    Debug route:
    GET /api/nearby_users?lat=<>&lon=<>&radius_m=500
    Returns users within radius (not protected by default).
    """
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)
    radius_m = request.args.get("radius_m", default=500, type=float)
    if lat is None or lon is None:
        return jsonify(ok=False, error="Missing lat/lon"), 400

    conn = get_db_conn()
    c = conn.cursor()
    c.execute("SELECT user_id, latitude, longitude, telegram_chat_id, last_update FROM user_locations")
    rows = c.fetchall()
    conn.close()

    found = []
    for r in rows:
        try:
            d_km = haversine_km(lat, lon, float(r["latitude"]), float(r["longitude"]))
        except Exception:
            continue
        if d_km * 1000 <= radius_m:
            found.append({"user_id": r["user_id"], "chat_id": r["telegram_chat_id"], "distance_m": d_km * 1000})
    return jsonify(ok=True, count=len(found), users=found)