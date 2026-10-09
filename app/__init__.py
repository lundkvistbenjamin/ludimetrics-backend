from flask import Flask
from flask_cors import CORS

from app.routes.health import health_bp
from app.routes.players import players_bp

from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def create_app():
    app = Flask(__name__)

    CORS(app)

    app.register_blueprint(health_bp)
    app.register_blueprint(players_bp)

    return app