"""
Callback endpoint - simulates sending an alert message to guardians.
In production, replace the print() or append() call with a real SMS/WhatsApp/email API.
"""

from flask import Blueprint, request, jsonify
from auth import require_auth
from storage import GUARDIANS, ALERTS, now_ts

callback_bp = Blueprint("callback", __name__)

@callback_bp.route("/callback", methods=["POST"])
@require_auth
def callback():
    """
    Called when user presses the 'Callback' button in frontend.
    It will iterate through that user's guardians and simulate sending an alert.
    For now, we just save an entry in ALERTS (in-memory).
    FUTURE: integrate Twilio, Fast2SMS, or similar.
    """
    email = request.user_email
    guardians = GUARDIANS.get(email, [])
    if not guardians:
        return jsonify(ok=False, error="No guardians registered"), 400

    alert_text = f"Emergency callback request from {email}"
    for g in guardians:
        msg = {
            "from": email,
            "to": g.get("phone"),
            "guardian_name": g.get("name"),
            "message": alert_text,
            "ts": now_ts()
        }
        ALERTS.append(msg)
        # For demo, print to console
        print(f"[CALLBACK SENT] to {g['name']} ({g['phone']}): {alert_text}")

    return jsonify(ok=True, message="Callback alerts sent", sent=len(guardians))