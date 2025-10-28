"""
GPS endpoint — store or retrieve user location (demo).
Later: replace with actual GPS tracking data from device.
"""

from flask import Blueprint, request, jsonify
from auth import require_auth
from storage import USERS

gps_bp = Blueprint("gps", __name__)

@gps_bp.route("/gps", methods=["POST"])
@require_auth
def save_gps():
    email = request.user_email
    data = request.get_json(force=True, silent=True) or {}
    lat = data.get("latitude")
    lon = data.get("longitude")
    if lat is None or lon is None:
        return jsonify(ok=False, error="Missing latitude or longitude"), 400

    user = USERS.setdefault(email, {"email": email})
    user["last_location"] = {"latitude": lat, "longitude": lon}
    return jsonify(ok=True, data=user["last_location"])

@gps_bp.route("/gps", methods=["GET"])
@require_auth
def get_gps():
    email = request.user_email
    user = USERS.get(email, {})
    loc = user.get("last_location", {})
    return jsonify(ok=True, data=loc)