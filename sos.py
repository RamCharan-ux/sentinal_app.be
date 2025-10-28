from flask import Blueprint, request, jsonify
from storage import SOS_LOGS, now_ts
from auth import require_auth

sos_bp = Blueprint("sos", __name__)

@sos_bp.route("/sos/start", methods=["POST"])
@require_auth
def sos_start():
    email = request.user_email
    data = request.get_json(force=True, silent=True) or {}
    note = data.get("note", "SOS started")
    entry = {
        "ts": now_ts(),
        "action": "start",
        "note": note,
    }
    SOS_LOGS.setdefault(email, []).append(entry)
    # FUTURE: trigger notifications / start camera stream
    return jsonify(ok=True, data=entry)

@sos_bp.route("/sos/stop", methods=["POST"])
@require_auth
def sos_stop():
    email = request.user_email
    data = request.get_json(force=True, silent=True) or {}
    note = data.get("note", "SOS stopped")
    entry = {
        "ts": now_ts(),
        "action": "stop",
        "note": note,
    }
    SOS_LOGS.setdefault(email, []).append(entry)
    return jsonify(ok=True, data=entry)

@sos_bp.route("/sos/logs", methods=["GET"])
@require_auth
def sos_logs():
    email = request.user_email
    return jsonify(ok=True, data=SOS_LOGS.get(email, []))