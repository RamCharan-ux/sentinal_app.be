from flask import Blueprint, request, jsonify
from storage import USERS, GUARDIANS, DEVICES
from auth import require_auth

profile_bp = Blueprint("profile", __name__)

@profile_bp.route("/profile", methods=["GET"])
@require_auth
def get_profile():
    email = request.user_email
    user = USERS.get(email) or {}
    data = {
        "firstname": user.get("firstname"),
        "lastname": user.get("lastname"),
        "email": user.get("email"),
    }
    return jsonify(ok=True, data=data)

@profile_bp.route("/profile", methods=["POST"])
@require_auth
def update_profile():
    """
    Update profile fields like firstname / lastname.
    Also allow saving 'device_name' in the DEVICES storage (local/in-memory).
    """
    email = request.user_email
    data = request.get_json(force=True, silent=True) or {}
    fname = data.get("firstname")
    lname = data.get("lastname")
    device_name = data.get("device_name")

    user = USERS.setdefault(email, {"email": email})
    if fname is not None:
        user["firstname"] = fname
    if lname is not None:
        user["lastname"] = lname

    # Save device_name in DEVICES map as an entry (demo)
    if device_name:
        # keep devices per-user; connection_type is unknown on save
        user_devices = DEVICES.setdefault(email, [])
        # if a device with same name exists, update; else add
        found = False
        for d in user_devices:
            if d.get("device_name") == device_name:
                found = True
                d["device_name"] = device_name
                break
        if not found:
            user_devices.append({"device_name": device_name, "connection_type": "unknown", "connected": False})

    return jsonify(ok=True, data={"profile": user, "devices": DEVICES.get(email, [])})

# --- Guardians endpoints ---
@profile_bp.route("/guardians", methods=["GET"])
@require_auth
def list_guardians():
    email = request.user_email
    return jsonify(ok=True, data=GUARDIANS.get(email, []))

@profile_bp.route("/guardians", methods=["POST"])
@require_auth
def add_guardian():
    email = request.user_email
    data = request.get_json(force=True, silent=True) or {}
    name = data.get("name", "").strip()
    phone= data.get("phone", "").strip()
    if not name or not phone:
        return jsonify(ok=False, error="Missing name or phone"), 400
    lst = GUARDIANS.setdefault(email, [])
    # prevent duplicate by phone
    if any(g.get("phone") == phone for g in lst):
        return jsonify(ok=False, error="Guardian with this phone already exists"), 400
    lst.append({"name": name, "phone": phone})
    return jsonify(ok=True, data=lst)

@profile_bp.route("/guardians", methods=["DELETE"])
@require_auth
def remove_guardian():
    email = request.user_email
    data = request.get_json(force=True, silent=True) or {}
    phone= data.get("phone", "").strip()
    if not phone:
        return jsonify(ok=False, error="Missing phone"), 400

    lst = GUARDIANS.get(email, [])
    new_lst = [g for g in lst if g.get("phone") != phone]
    GUARDIANS[email] = new_lst
    return jsonify(ok=True, data=new_lst)