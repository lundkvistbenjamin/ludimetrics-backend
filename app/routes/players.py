from flask import Blueprint, jsonify


players_bp = Blueprint("players", __name__)


@players_bp.route("/api/player-stats", methods=["GET"])
def get_player_stats():
    return jsonify({
        "status": "OK",
        "total_active_players": 0,
        "games": []
    })