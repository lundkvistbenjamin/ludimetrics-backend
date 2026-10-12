
from flask import Blueprint, jsonify

from app.services.steam import collect_player_counts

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
