import requests
from flask import Blueprint, jsonify, request

from app.services.steam import collect_player_counts
from app.services.telemetry import get_player_count_history


players_bp = Blueprint("players", __name__)


@players_bp.route("/api/player-stats", methods=["GET"])
def get_player_stats():
    try:
        records, errors = collect_player_counts()
    except (requests.RequestException, RuntimeError, ValueError):
        return jsonify(
            {
                "status": "ERROR",
                "message": "Unable to retrieve the Steam Top 100 chart",
                "total_active_players": 0,
                "games": [],
            }
        ), 502

    if not records:
        return jsonify(
            {
                "status": "ERROR",
                "message": "Steam returned no player-count records",
                "total_active_players": 0,
                "games": [],
            }
        ), 502

    return jsonify(
        {
            "status": "PARTIAL" if errors else "OK",
            "total_active_players": sum(
                record["player_count"] for record in records
            ),
            "games": records,
        }
    )


@players_bp.route("/api/player-stats/history", methods=["GET"])
def get_player_stats_history():
    app_id_value = request.args.get("app_id", type=str)

    if app_id_value is None:
        return jsonify(
            {
                "status": "ERROR",
                "message": "app_id is required",
            }
        ), 400

    try:
        app_id = int(app_id_value)
    except (TypeError, ValueError):
        return jsonify(
            {
                "status": "ERROR",
                "message": "app_id must be a positive integer",
            }
        ), 400

    if app_id <= 0:
        return jsonify(
            {
                "status": "ERROR",
                "message": "app_id must be a positive integer",
            }
        ), 400

    limit_value = request.args.get("limit", default="100")

    try:
        limit = int(limit_value)
    except (TypeError, ValueError):
        return jsonify(
            {
                "status": "ERROR",
                "message": "limit must be an integer between 1 and 1000",
            }
        ), 400

    if not 1 <= limit <= 1000:
        return jsonify(
            {
                "status": "ERROR",
                "message": "limit must be an integer between 1 and 1000",
            }
        ), 400

    try:
        history = get_player_count_history(app_id, limit)
    except (requests.RequestException, RuntimeError, ValueError):
        return jsonify(
            {
                "status": "ERROR",
                "message": "Unable to retrieve player-count history",
                "app_id": app_id,
                "history": [],
            }
        ), 502

    return jsonify(
        {
            "status": "OK",
            "app_id": app_id,
            "count": len(history),
            "history": history,
        }
    )