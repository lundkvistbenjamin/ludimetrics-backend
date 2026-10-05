from flask import Flask
from flask_cors import CORS

from app.routes.health import health_bp
from app.routes.players import players_bp


def create_app():
    app = Flask(__name__)

    CORS(app)

    app.register_blueprint(health_bp)
    app.register_blueprint(players_bp)

    return app