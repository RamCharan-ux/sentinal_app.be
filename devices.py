from flask import Blueprint, request, jsonify

devices_bp = Blueprint('devices', __name__)

# In-memory device list (replace with DB later)
devices = []

@devices_bp.route('/add_device', methods=['POST'])
def add_device():
    data = request.json
    device_name = data.get('device_name')
    connection_type = data.get('connection_type')  # e.g., WiFi, Bluetooth, GPS

    if not device_name or not connection_type:
        return jsonify({"error": "Missing fields"}), 400

    devices.append({
        "device_name": device_name,
        "connection_type": connection_type
    })

    return jsonify({
        "message": "Device added successfully",
        "devices": devices
    }), 201

@devices_bp.route('/remove_device', methods=['POST'])
def remove_device():
    global devices
    data = request.json
    device_name = data.get('device_name')

    if not device_name:
        return jsonify({"error": "Missing device name"}), 400

    devices = [d for d in devices if d["device_name"] != device_name]

    return jsonify({
        "message": f"Device '{device_name}' removed",
        "devices": devices
    }), 200

@devices_bp.route('/list_devices', methods=['GET'])
def list_devices():
    return jsonify({"devices": devices}), 200