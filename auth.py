from flask import Blueprint, request, jsonify
from storage import USERS, SESSIONS
import hashlib, secrets

auth_bp = Blueprint("auth", __name__)

def hash_pw(pw: str) -> str:
    # NOTE: Demo only. FUTURE: Use argon2/bcrypt with salt.
    return hashlib.sha256(pw.encode("utf-8")).hexdigest()

@auth_bp.post("/register")
def register():
    data = request.get_json(force=True, silent=True) or {}
    first = data.get("firstname", "").strip()
    last  = data.get("lastname", "").strip()
    email = data.get("email", "").strip().lower()
    pw    = data.get("password", "")

    if not (first and last and email and pw):
        return jsonify(ok=False, error="Missing fields"), 400
    if email in USERS:
        return jsonify(ok=False, error="Email already registered"), 409

    USERS[email] = {
        "firstname": first,
        "lastname": last,
        "email": email,
        "password_hash": hash_pw(pw),
    }
    return jsonify(ok=True, data={"email": email})

@auth_bp.post("/login")
def login():
    data = request.get_json(force=True, silent=True) or {}
    email = data.get("email", "").strip().lower()
    pw    = data.get("password", "")

    user = USERS.get(email)
    if not user or user["password_hash"] != hash_pw(pw):
        return jsonify(ok=False, error="Invalid credentials"), 401

    token = secrets.token_urlsafe(24)
    SESSIONS[token] = email
    return jsonify(ok=True, data={"token": token, "email": email})

# Helper decorator (optional for later auth-protected endpoints)
def require_auth(func):
    from functools import wraps
    @wraps(func)
    def wrapper(*args, **kwargs):
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        email = SESSIONS.get(token)
        if not email:
            return jsonify(ok=False, error="Unauthorized"), 401
        # attach email to request context for downstream use
        request.user_email = email
        return func(*args, **kwargs)
    return wrapper
