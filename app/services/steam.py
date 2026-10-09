
from datetime import datetime, timezone

import requests

from app.data.games import get_monster_hunter_games


STEAM_PLAYER_COUNT_URL = (
    "https://api.steampowered.com/"
    "ISteamUserStats/GetNumberOfCurrentPlayers/v1/"
)


def get_current_player_count(app_id):
    """Return the current Steam player count for one app."""

    response = requests.get(
        STEAM_PLAYER_COUNT_URL,
        params={"appid": app_id},
        timeout=15,
    )
    response.raise_for_status()

    payload = response.json()
    player_count = payload.get("response", {}).get("player_count")

    if not isinstance(player_count, int) or player_count < 0:
        raise ValueError(
            f"Invalid Steam player count response for App ID {app_id}"
        )

    return player_count


def collect_player_counts():
    """Collect player counts for all games in the catalogue."""

    recorded_at = datetime.now(timezone.utc).isoformat()
    records = []
    errors = []

    for game in get_monster_hunter_games():
        try:
            player_count = get_current_player_count(game["app_id"])

            records.append({
                "app_id": game["app_id"],
                "game_name": game["name"],
                "player_count": player_count,
                "recorded_at": recorded_at,
            })

        except (requests.RequestException, ValueError) as exc:
            errors.append({
                "app_id": game["app_id"],
                "game_name": game["name"],
                "error": str(exc),
            })

    return records, errors