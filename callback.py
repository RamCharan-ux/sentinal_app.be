from flask import Blueprint, request, jsonify
from auth import require_auth

callback_bp = Blueprint("callback", __name__)

@callback_bp.post("/callback")
@require_auth
def notify_guardian():
    """
    FUTURE: Integrate Twilio/WhatsApp/Email here to actually message guardians.
    For now we just return success.
    """
    payload = request.get_json(force=True, silent=True) or {}
    reason = payload.get("reason", "SOS callback requested")
    # e.g., Twilio example:
    # from twilio.rest import Client
    # client = Client(TWILIO_SID, TWILIO_TOKEN)
    # client.messages.create(to=guardian_phone, from_=twilio_number, body=reason)
    return jsonify(ok=True, data={"message": "Guardian notified to call back", "reason": reason})
