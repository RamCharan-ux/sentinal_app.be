from flask import Flask, jsonify
from flask_cors import CORS

# Blueprints
from auth import auth_bp
from user_profile import profile_bp
from sos import sos_bp
from vitals import vitals_bp
from gps import gps_bp
from callback import callback_bp
from devices import devices_bp
from notifications import notifications_bp

def create_app():
    app = Flask(__name__)

    # Allow your frontend (file://, localhost, etc.) to call this API
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Register blueprints (all routes are under /api)
    app.register_blueprint(auth_bp,     url_prefix="/api")
    app.register_blueprint(profile_bp,  url_prefix="/api")
    app.register_blueprint(sos_bp,      url_prefix="/api")
    app.register_blueprint(vitals_bp,   url_prefix="/api")
    app.register_blueprint(gps_bp,      url_prefix="/api")
    app.register_blueprint(callback_bp, url_prefix="/api")
    app.register_blueprint(devices_bp, url_prefix="/api")
    app.register_blueprint(notifications_bp, url_prefix="/api")
    @app.get("/api/health")
    def health():
        return jsonify(ok=True, service="sentinel-backend", status="healthy")

    return app

if __name__ == "__main__":
    app = create_app()
    # Run on 127.0.0.1:5000
    app.run(debug=True)
