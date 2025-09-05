from flask import Blueprint, request, jsonify
from storage import USERS, GUARDIANS
from auth import require_auth

profile_bp = Blueprint("profile", __name__)

@profile_bp.get("/profile")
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

@profile_bp.put("/profile")
@require_auth
def update_profile():
    email = request.user_email
    payload = request.get_json(force=True, silent=True) or {}
    user = USERS.get(email) or {}

    # Only allow first/last name updates here (password handled elsewhere)
    user["firstname"] = payload.get("firstname", user.get("firstname"))
    user["lastname"]  = payload.get("lastname", user.get("lastname"))
    USERS[email] = user
    return jsonify(ok=True, data=user)

@profile_bp.get("/guardians")
@require_auth
def list_guardians():
    email = request.user_email
    return jsonify(ok=True, data=GUARDIANS.get(email, []))

@profile_bp.post("/guardians")
@require_auth
def add_guardian():
    email = request.user_email
    data = request.get_json(force=True, silent=True) or {}
    name = data.get("name", "").strip()
    phone= data.get("phone", "").strip()
    if not (name and phone):
        return jsonify(ok=False, error="Missing name/phone"), 400

    lst = GUARDIANS.setdefault(email, [])
    lst.append({"name": name, "phone": phone})
    return jsonify(ok=True, data=lst)

@profile_bp.delete("/guardians")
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

