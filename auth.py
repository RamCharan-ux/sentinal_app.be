from flask import Blueprint, request, jsonify
from storage import USERS, SESSIONS
import hashlib, secrets

auth_bp = Blueprint("auth", __name__)

def hash_pw(pw: str) -> str:
    # NOTE: Demo only. FUTURE: Use argon2/bcrypt with salt.
    return hashlib.sha256(pw.encode("utf-8")).hexdigest()

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(force=True, silent=True) or {}
    first = data.get("firstname", "").strip()
    last  = data.get("lastname", "").strip()
    email = data.get("email", "").strip().lower()
    pw    = data.get("password", "")

    if not email or not pw:
        return jsonify(ok=False, error="Missing email or password"), 400
    if email in USERS:
        return jsonify(ok=False, error="User already exists"), 400

    USERS[email] = {
        "firstname": first,
        "lastname": last,
        "email": email,
        "password_hash": hash_pw(pw),
    }
    # auto-login on register: create token
    token = secrets.token_urlsafe(24)
    SESSIONS[token] = email
    return jsonify(ok=True, data={"token": token, "email": email})

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(force=True, silent=True) or {}
    email = data.get("email", "").strip().lower()
    pw = data.get("password", "")

    user = USERS.get(email)
    if not user or user.get("password_hash") != hash_pw(pw):
        return jsonify(ok=False, error="Invalid credentials"), 401

    token = secrets.token_urlsafe(24)
    SESSIONS[token] = email
    return jsonify(ok=True, data={"token": token, "email": email})

@auth_bp.route("/logout", methods=["POST"])
def logout():
    data = request.get_json(force=True, silent=True) or {}
    token = data.get("token", "")
    # also accept token from Authorization header for convenience
    if not token:
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if token in SESSIONS:
        del SESSIONS[token]
        return jsonify(ok=True, message="Logged out successfully")
    return jsonify(ok=False, error="Invalid token"), 400

# Helper decorator for protected endpoints
def require_auth(func):
    from functools import wraps
    from storage import SESSIONS
    @wraps(func)
    def wrapper(*args, **kwargs):
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        email = SESSIONS.get(token)
        if not email:
            return jsonify(ok=False, error="Unauthorized"), 401
        # attach email to request for downstream use
        request.user_email = email
        return func(*args, **kwargs)
    return wrapper