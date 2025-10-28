from flask import Blueprint, request, jsonify
from storage import DEVICES
from auth import require_auth

devices_bp = Blueprint('devices', __name__)

@devices_bp.route('/devices', methods=['GET'])
@require_auth
def list_devices():
    email = request.user_email
    return jsonify(ok=True, devices=DEVICES.get(email, [])), 200

@devices_bp.route('/devices', methods=['POST'])
@require_auth
def add_device():
    """
    Body: { device_name: str, connection_type: str (optional; e.g. 'bluetooth') }
    """
    email = request.user_email
    data = request.get_json(force=True, silent=True) or {}
    device_name = data.get('device_name')
    connection_type = data.get('connection_type', 'unknown')

    if not device_name:
        return jsonify(ok=False, error="Missing device_name"), 400

    user_devices = DEVICES.setdefault(email, [])
    if any(d.get("device_name") == device_name for d in user_devices):
        return jsonify(ok=False, error="Device already exists"), 400

    device = {"device_name": device_name, "connection_type": connection_type, "connected": False}
    user_devices.append(device)
    return jsonify(ok=True, devices=user_devices), 201

@devices_bp.route('/devices', methods=['DELETE'])
@require_auth
def remove_device():
    """
    Body: { device_name: str }
    """
    email = request.user_email
    data = request.get_json(force=True, silent=True) or {}
    device_name = data.get('device_name')
    if not device_name:
        return jsonify(ok=False, error="Missing device_name"), 400
    user_devices = DEVICES.get(email, [])
    DEVICES[email] = [d for d in user_devices if d.get("device_name") != device_name]
    return jsonify(ok=True, devices=DEVICES.get(email, [])), 200

@devices_bp.route('/devices/connect', methods=['POST'])
@require_auth
def connect_device():
    """
    This endpoint is a place-holder for server-side device connection flows.
    Real-time Bluetooth connection is typically done client-side (Web Bluetooth API).
    Use this route to register a successful connection or to signal your backend
    to start a streaming job (ESP32, WebRTC, etc.)
    Body: { device_name: str, action: 'connect' | 'disconnect' }
    """
    email = request.user_email
    data = request.get_json(force=True, silent=True) or {}
    name = data.get("device_name")
    action = data.get("action", "connect")
    if not name:
        return jsonify(ok=False, error="Missing device_name"), 400

    user_devices = DEVICES.setdefault(email, [])
    for d in user_devices:
        if d.get("device_name") == name:
            d["connected"] = (action == "connect")
            return jsonify(ok=True, device=d), 200

    return jsonify(ok=False, error="Device not found"), 404