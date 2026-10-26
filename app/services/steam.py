from datetime import datetime, timezone

import requests


STEAM_CHARTS_URL = (
    "https://api.steampowered.com/"
    "ISteamChartsService/GetGamesByConcurrentPlayers/v1/"
)
STEAM_APP_DETAILS_URL = "https://store.steampowered.com/api/appdetails"
REQUEST_TIMEOUT = 15
TOP_GAMES_LIMIT = 100


def _get_game_names(app_ids):
    """Resolve Steam App IDs to names, with a safe fallback."""
    names = {}

    for app_id in app_ids:
        names[app_id] = f"Steam App {app_id}"

        try:
            response = requests.get(
                STEAM_APP_DETAILS_URL,
                params={
                    "appids": str(app_id),
                    "cc": "us",
                    "l": "english",
                },
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()
            payload = response.json()
            app_data = payload.get(str(app_id), {})
            details = app_data.get("data", {})

            if app_data.get("success") and details.get("name"):
                names[app_id] = details["name"]

        except (requests.RequestException, ValueError, TypeError):
            pass

    return names


def get_top_games():
    """Return the current Steam Top 100 chart."""
    response = requests.get(
        STEAM_CHARTS_URL,
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()

    payload = response.json()
    ranks = payload.get("response", {}).get("ranks")

    if not isinstance(ranks, list) or not ranks:
        raise ValueError(
            "Steam returned an empty or invalid Top Games chart"
        )

    games = []

    for entry in ranks[:TOP_GAMES_LIMIT]:
        app_id = entry.get("appid")
        rank = entry.get("rank")
        player_count = entry.get("concurrent_in_game")
        peak_player_count = entry.get("peak_in_game")

        if (
            not isinstance(app_id, int)
            or isinstance(app_id, bool)
            or app_id <= 0
        ):
            raise ValueError("Steam chart contains an invalid App ID")

        if (
            not isinstance(rank, int)
            or isinstance(rank, bool)
            or not 1 <= rank <= 100
        ):
            raise ValueError(
                f"Steam chart contains an invalid rank for App ID {app_id}"
            )

        for field_name, value in (
            ("player count", player_count),
            ("peak player count", peak_player_count),
        ):
            if (
                not isinstance(value, int)
                or isinstance(value, bool)
                or value < 0
            ):
                raise ValueError(
                    f"Steam chart contains an invalid {field_name} "
                    f"for App ID {app_id}"
                )

        games.append(
            {
                "app_id": app_id,
                "rank": rank,
                "player_count": player_count,
                "peak_player_count": peak_player_count,
            }
        )

    if not games:
        raise ValueError("Steam returned no valid Top 100 entries")

    names = _get_game_names([game["app_id"] for game in games])

    for game in games:
        game["game_name"] = names[game["app_id"]]

    return games


def collect_player_counts():
    """Return snapshot records and a list of collection errors."""
    games = get_top_games()
    recorded_at = datetime.now(timezone.utc).isoformat()

    records = [
        {
            "app_id": game["app_id"],
            "game_name": game["game_name"],
            "player_count": game["player_count"],
            "rank": game["rank"],
            "peak_player_count": game["peak_player_count"],
            "recorded_at": recorded_at,
        }
        for game in games
    ]

    return records, []