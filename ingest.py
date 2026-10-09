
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
    logger.info("Starting Monster Hunter player-count collection")

    records, errors = collect_player_counts()

    for error in errors:
        logger.error(
            "Failed to collect %s (App ID %s): %s",
            error["game_name"],
            error["app_id"],
            error["error"],
        )

    if records:
        try:
            saved_count = insert_player_count_snapshots(records)
            logger.info("Saved %s player-count snapshots", saved_count)
        except Exception:
            logger.exception("Failed to save telemetry to Supabase")
            raise
    else:
        logger.error("No player-count records were collected")

    if errors:
        raise RuntimeError(
            f"Collection completed with {len(errors)} game error(s)"
        )

    logger.info("Player-count collection completed successfully")


if __name__ == "__main__":
    main()