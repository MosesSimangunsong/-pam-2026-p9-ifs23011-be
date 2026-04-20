import os
from flask import Flask, jsonify
from flask_cors import CORS
from database import init_db
from routes.auth import auth_bp
from routes.recommendations import rec_bp


def create_app() -> Flask:
    app = Flask(__name__)

    # ── CORS: allow Flutter web + mobile dev ─────────────────────────────────
    CORS(app, resources={r"/*": {"origins": "*"}})

    # ── Register blueprints ──────────────────────────────────────────────────
    app.register_blueprint(auth_bp)
    app.register_blueprint(rec_bp)

    # ── Health check ─────────────────────────────────────────────────────────
    @app.get("/")
    def health():
        return jsonify({"status": "ok", "message": "Mood AI Backend is running 🚀"})

    # ── Global error handlers ─────────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"success": False, "message": "Endpoint not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"success": False, "message": "Method not allowed"}), 405

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"success": False, "message": "Internal server error"}), 500

    return app


if __name__ == "__main__":
    # Initialise DB schema + seed user on first run
    init_db()

    app  = create_app()
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "true").lower() == "true"

    print(f"[APP] Starting Mood AI Backend on port {port} (debug={debug})")
    app.run(host="0.0.0.0", port=port, debug=debug)
