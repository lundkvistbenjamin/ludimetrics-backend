import os

import requests


def insert_player_count_snapshots(records):
    """Insert historical player-count records into Supabase."""
    if not records:
        return 0

    supabase_url = os.environ.get("SUPABASE_URL", "").rstrip("/")
    supabase_key = os.environ.get("SUPABASE_KEY", "")

    if not supabase_url or not supabase_key:
        raise RuntimeError(
            "SUPABASE_URL and SUPABASE_KEY must be configured"
        )

    endpoint = f"{supabase_url}/rest/v1/player_count_snapshots"

    response = requests.post(
        endpoint,
        headers={
            "apikey": supabase_key,
            "Content-Type": "application/json",
            "Prefer": "return=minimal",
        },
        json=records,
        timeout=30,
    )
    response.raise_for_status()

    return len(records)


def get_player_count_history(app_id, limit=100):
    """Return the most recent snapshots in chronological order."""
    supabase_url = os.environ.get("SUPABASE_URL", "").rstrip("/")
    supabase_key = os.environ.get("SUPABASE_KEY", "")

    if not supabase_url or not supabase_key:
        raise RuntimeError(
            "SUPABASE_URL and SUPABASE_KEY must be configured"
        )

    endpoint = f"{supabase_url}/rest/v1/player_count_snapshots"

    response = requests.get(
        endpoint,
        headers={"apikey": supabase_key},
        params={
            "select": "app_id,game_name,player_count,recorded_at",
            "app_id": f"eq.{app_id}",
            "order": "recorded_at.desc",
            "limit": limit,
        },
        timeout=15,
    )
    response.raise_for_status()

    data = response.json()

    if not isinstance(data, list):
        raise ValueError("Unexpected Supabase history response")

    # Select the latest records first, then return them oldest-to-newest.
    return list(reversed(data))