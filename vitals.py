"""
Vitals endpoint — store health/vital info locally.
Later: connect to actual sensors or wearable devices.
"""

from flask import Blueprint, request, jsonify
from auth import require_auth
from storage import USERS

vitals_bp = Blueprint("vitals", __name__)

@vitals_bp.route("/vitals", methods=["POST"])
@require_auth
def post_vitals():
    email = request.user_email
    data = request.get_json(force=True, silent=True) or {}
    USERS.setdefault(email, {"email": email})
    USERS[email]["vitals"] = data
    return jsonify(ok=True, message="Vitals stored", data=data)

@vitals_bp.route("/vitals", methods=["GET"])
@require_auth
def get_vitals():
    email = request.user_email
    data = USERS.get(email, {}).get("vitals", {})
    return jsonify(ok=True, data=data)