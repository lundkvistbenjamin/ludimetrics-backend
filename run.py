from flask import Flask, jsonify
from flask_cors import CORS
import urllib.request
import json

app = Flask(__name__)
CORS(app)  # Enable CORS for local and production frontend requests

# Resident Evil franchise titles and their public Steam App IDs
RE_TITLES = {
    "Resident Evil": 304240,
    "Resident Evil 0": 339340,
    "Resident Evil 2 (Remake)": 883710,
    "Resident Evil 3 (Remake)": 952060,
    "Resident Evil 4 (Remake)": 2050650,
    "Resident Evil 5": 21690,
    "Resident Evil 6": 221040,
    "Resident Evil 7 Biohazard": 418370,
    "Resident Evil Village": 1196590,
    "Resident Evil Requiem": 3764200,

}

@app.route("/")
def read_root():
    return jsonify({
        "status": "SECURE",
        "message": "Umbrella Corporation Global Player Telemetry Online"
    })

@app.route("/api/player-stats", methods=["GET"])
def get_incident_stats():
    live_data = []
    total_active_players = 0

    for title, app_id in RE_TITLES.items():
        url = f"https://api.steampowered.com/ISteamUserStats/GetNumberOfCurrentPlayers/v1/?appid={app_id}"
        player_count = 0
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'UmbrellaTracker/1.0'})
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                player_count = data.get("response", {}).get("player_count", 0)
        except Exception:
            player_count = 0

        total_active_players += player_count
        live_data.append({
            "title": title,
            "appid": app_id,
            "active_players": player_count
        })

    return jsonify({
        "global_status": "CONTAINED" if total_active_players < 50000 else "SURGE DETECTED",
        "total_active_players": total_active_players,
        "sectors": live_data
    })

if __name__ == "__main__":
    app.run(port=8000, debug=True)