from datetime import datetime, timedelta, timezone
import os

import requests


def _get_supabase_config():
    supabase_url = os.environ.get("SUPABASE_URL", "").rstrip("/")
    supabase_key = os.environ.get("SUPABASE_KEY", "")

    if not supabase_url or not supabase_key:
        raise RuntimeError(
            "SUPABASE_URL and SUPABASE_KEY must be configured"
        )

    return supabase_url, supabase_key


def insert_player_count_snapshots(records):
    """Insert snapshot records into Supabase."""
    if not records:
        return 0

    supabase_url, supabase_key = _get_supabase_config()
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
    """Return up to `limit` snapshots from the previous 30 days."""
    supabase_url, supabase_key = _get_supabase_config()
    endpoint = f"{supabase_url}/rest/v1/player_count_snapshots"
    cutoff = datetime.now(timezone.utc) - timedelta(days=30)

    response = requests.get(
        endpoint,
        headers={"apikey": supabase_key},
        params={
            "select": (
                "app_id,game_name,player_count,rank,"
                "peak_player_count,recorded_at"
            ),
            "app_id": f"eq.{app_id}",
            "recorded_at": f"gte.{cutoff.isoformat()}",
            "order": "recorded_at.desc",
            "limit": limit,
        },
        timeout=15,
    )
    response.raise_for_status()

    data = response.json()

    if not isinstance(data, list):
        raise ValueError("Supabase returned an invalid history response")

    # The query requests newest first; return oldest first for charting.
    return list(reversed(data))


def get_latest_player_stats():
    """Return the most recent complete snapshot from Supabase."""
    supabase_url, supabase_key = _get_supabase_config()
    endpoint = f"{supabase_url}/rest/v1/player_count_snapshots"

    # Find the timestamp of the newest collection.
    response = requests.get(
        endpoint,
        headers={"apikey": supabase_key},
        params={
            "select": "recorded_at",
            "order": "recorded_at.desc",
            "limit": 1,
        },
        timeout=15,
    )
    response.raise_for_status()

    latest = response.json()

    if not isinstance(latest, list):
        raise ValueError("Supabase returned an invalid snapshot response")

    if not latest:
        return []

    latest_timestamp = latest[0]["recorded_at"]

    # Retrieve every game belonging to that collection.
    response = requests.get(
        endpoint,
        headers={"apikey": supabase_key},
        params={
            "select": (
                "app_id,game_name,player_count,rank,"
                "peak_player_count,recorded_at"
            ),
            "recorded_at": f"eq.{latest_timestamp}",
            "order": "rank.asc",
        },
        timeout=15,
    )
    response.raise_for_status()

    records = response.json()

    if not isinstance(records, list):
        raise ValueError("Supabase returned an invalid snapshot response")

    return records
