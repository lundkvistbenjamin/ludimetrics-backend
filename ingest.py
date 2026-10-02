import os
import urllib.request
import json
from datetime import datetime, timezone

# Read Supabase configuration from environment variables injected by GitHub Actions
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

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

def fetch_and_store():
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Supabase credentials missing from environment variables.")

    timestamp = datetime.now(timezone.utc).isoformat()
    payload = []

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

        payload.append({
            "recorded_at": timestamp,
            "title": title,
            "appid": app_id,
            "active_players": player_count
        })

    # Post data to Supabase PostgREST endpoint
    endpoint = f"{SUPABASE_URL}/rest/v1/incident_logs"
    data_bytes = json.dumps(payload).encode("utf-8")
    
    req = urllib.request.Request(endpoint, data=data_bytes, method="POST")
    req.add_header("apikey", SUPABASE_KEY)
    req.add_header("Authorization", f"Bearer {SUPABASE_KEY}")
    req.add_header("Content-Type", "application/json")
    req.add_header("Prefer", "return=minimal")

    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            print(f"Successfully logged telemetry data at {timestamp}. Status: {response.status}")
    except Exception as e:
        print(f"Failed to push telemetry to Supabase: {e}")
        exit(1)

if __name__ == "__main__":
    fetch_and_store()