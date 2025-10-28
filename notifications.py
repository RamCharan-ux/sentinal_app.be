"""
Handle in-app notifications.
For now this just stores notifications locally in-memory.
Later replace with DB table + push/SMS/email integration.
"""

from flask import Blueprint, jsonify, request
from auth import require_auth
from storage import ALERTS

notifications_bp = Blueprint("notifications", __name__)

@notifications_bp.route("/notifications", methods=["GET"])
@require_auth
def list_notifications():
    email = request.user_email
    # return only notifications relevant to this user
    user_alerts = [a for a in ALERTS if a.get("to") == email]
    return jsonify(ok=True, data=user_alerts)

@notifications_bp.route("/notifications", methods=["DELETE"])
@require_auth
def clear_notifications():
    email = request.user_email
    global ALERTS
    ALERTS = [a for a in ALERTS if a.get("to") != email]
    return jsonify(ok=True, message="Notifications cleared")