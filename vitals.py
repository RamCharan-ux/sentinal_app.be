from flask import Blueprint, jsonify
from auth import require_auth
from dummy_devices import get_heartbeat, get_battery

vitals_bp = Blueprint("vitals", __name__)

@vitals_bp.get("/heartbeat")
@require_auth
def heartbeat():
    bpm = get_heartbeat()  # FUTURE: pull latest from sensor/MQTT
    # Optional: implement threshold alerts on server side
    return jsonify(ok=True, data={"bpm": bpm})

@vitals_bp.get("/battery")
@require_auth
def battery():
    pct = get_battery()  # FUTURE: actual reading
    return jsonify(ok=True, data={"percent": pct})
