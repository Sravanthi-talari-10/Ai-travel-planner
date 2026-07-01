import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

from config import Config, BASE_DIR
from extensions import db
from routes import register_routes

FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), "frontend")


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)
    db.init_app(app)
    register_routes(app)

    os.makedirs(os.path.join(BASE_DIR, "instance"), exist_ok=True)

    with app.app_context():
        db.create_all()

    @app.route("/api/health")
    def health():
        return jsonify({"status": "ok"})

    # Serve the plain HTML/CSS/JS frontend directly from Flask so the whole
    # app can be run with a single `python app.py` during development/demo.
    @app.route("/")
    def index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.route("/<path:filename>")
    def frontend_assets(filename):
        return send_from_directory(FRONTEND_DIR, filename)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=Config.DEBUG, port=5000)
