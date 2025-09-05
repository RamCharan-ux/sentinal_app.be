from flask import Blueprint, jsonify, request
from auth import require_auth
from dummy_devices import get_location

gps_bp = Blueprint("gps", __name__)

@gps_bp.get("/location")
@require_auth
def get_gps():
    # Demo returns a dummy location
    return jsonify(ok=True, data=get_location())

# (Optional) If you want the frontend to POST the phone's GPS to backend:
@gps_bp.post("/location")
@require_auth
def update_gps():
    """
    FUTURE: Call this from the frontend's geolocation watcher to persist the
    latest phone coordinates for the user, or forward to guardians.
    """
    payload = request.get_json(force=True, silent=True) or {}
    # You could store this into a DB table keyed by user here.
    # For now, just echo back.
    return jsonify(ok=True, data=payload)
