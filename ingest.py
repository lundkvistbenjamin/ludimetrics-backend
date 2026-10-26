import logging
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

from app.services.steam import collect_player_counts
from app.services.telemetry import insert_player_count_snapshots


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    logger.info("Starting Steam Top 100 player-count collection")

    records, errors = collect_player_counts()

    for error in errors:
        logger.error(
            "Failed to collect %s (App ID %s): %s",
            error.get("game_name", "Unknown game"),
            error.get("app_id", "unknown"),
            error.get("error", "Unknown error"),
        )

    if not records:
        raise RuntimeError("No player-count records were collected")

    inserted = insert_player_count_snapshots(records)

    logger.info("Saved %s Steam Top 100 snapshots", inserted)


if __name__ == "__main__":
    main()