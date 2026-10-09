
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