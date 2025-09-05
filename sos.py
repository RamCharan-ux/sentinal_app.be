from flask import Blueprint, request, jsonify
from storage import SOS_LOGS, now_ts
from auth import require_auth
from dummy_devices import start_video, stop_video

sos_bp = Blueprint("sos", __name__)

@sos_bp.post("/sos/start")
@require_auth
def sos_start():
    email = request.user_email

    # Start the (dummy) video stream
    msg = start_video()  # FUTURE: trigger actual ESP32-CAM or streaming service

    entry = {
        "ts": now_ts(),
        "action": "start",
        "note": msg,
    }
    SOS_LOGS.setdefault(email, []).append(entry)
    return jsonify(ok=True, data=entry)

@sos_bp.post("/sos/stop")
@require_auth
def sos_stop():
    email = request.user_email

    msg = stop_video()  # FUTURE: stop actual stream

    entry = {
        "ts": now_ts(),
        "action": "stop",
        "note": msg,
    }
    SOS_LOGS.setdefault(email, []).append(entry)
    return jsonify(ok=True, data=entry)

@sos_bp.get("/sos/logs")
@require_auth
def sos_logs():
    email = request.user_email
    return jsonify(ok=True, data=SOS_LOGS.get(email, []))
