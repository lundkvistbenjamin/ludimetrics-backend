
from flask import Blueprint, jsonify, request
import requests

from app.data.games import get_monster_hunter_games
from app.services.steam import collect_player_counts
from app.services.telemetry import get_player_count_history

players_bp = Blueprint("players", __name__)


@players_bp.route("/api/player-stats", methods=["GET"])
def get_player_stats():
    records, errors = collect_player_counts()

    if not records:
        return jsonify({
            "status": "ERROR",
            "message": "Unable to retrieve player counts from Steam",
            "total_active_players": 0,
            "games": [],
        }), 502

    total_active_players = sum(
        record["player_count"] for record in records
    )

    return jsonify({
        "status": "PARTIAL" if errors else "OK",
        "total_active_players": total_active_players,
        "games": records,
        "failed_games": len(errors),
    })

@players_bp.route("/api/player-stats/history", methods=["GET"])
def get_player_stats_history():
    app_id_value = request.args.get("app_id")

    if not app_id_value or not app_id_value.isdigit():
        return jsonify({
            "status": "ERROR",
            "message": "app_id must be a valid integer",
        }), 400

    app_id = int(app_id_value)
    known_app_ids = {
        game["app_id"] for game in get_monster_hunter_games()
    }

    if app_id not in known_app_ids:
        return jsonify({
            "status": "ERROR",
            "message": "Unknown Monster Hunter game App ID",
        }), 400

    limit_value = request.args.get("limit", "100")
    if not limit_value.isdigit():
        return jsonify({
            "status": "ERROR",
            "message": "limit must be an integer between 1 and 500",
        }), 400

    limit = int(limit_value)
    if not 1 <= limit <= 500:
        return jsonify({
            "status": "ERROR",
            "message": "limit must be between 1 and 500",
        }), 400

    try:
        records = get_player_count_history(app_id, limit)
    except (requests.RequestException, RuntimeError, ValueError):
        return jsonify({
            "status": "ERROR",
            "message": "Unable to retrieve historical player counts",
        }), 502

    return jsonify({
        "status": "OK",
        "app_id": app_id,
        "count": len(records),
        "history": records,
    })