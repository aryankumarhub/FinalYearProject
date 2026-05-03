from flask_cors import CORS
from flask import Flask, render_template
from dotenv import load_dotenv
import os

load_dotenv()

from routes.access import access_bp
from routes.inventory import inventory_bp
from routes.admin import admin_bp
from routes.health import health_bp
from routes.events import events_bp


def create_app():
    app = Flask(__name__)
    CORS(app)
    app.config["DB_HOST"] = os.getenv("DB_HOST", "localhost")
    app.config["DB_PORT"] = os.getenv("DB_PORT", "5432")
    app.config["DB_NAME"] = os.getenv("DB_NAME", "rfid_db")
    app.config["DB_USER"] = os.getenv("DB_USER", "postgres")
    app.config["DB_PASSWORD"] = os.getenv("DB_PASSWORD", "")

    app.register_blueprint(access_bp, url_prefix="/api/v1")
    app.register_blueprint(inventory_bp, url_prefix="/api/v1")
    app.register_blueprint(admin_bp, url_prefix="/api/v1")
    app.register_blueprint(health_bp, url_prefix="/api/v1")
    app.register_blueprint(events_bp, url_prefix="/api/v1")

    @app.route('/')
    def home():
        return render_template('graph.html')

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", debug=os.getenv("FLASK_DEBUG", "true").lower() == "true", port=int(os.getenv("PORT", 5000)))