
import unittest
from unittest.mock import patch

from app import create_app


class PlayerStatsRouteTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    @patch("app.routes.players.collect_player_counts")
    def test_returns_player_stats(self, mock_collect):
        mock_collect.return_value = (
            [
                {
                    "app_id": 582010,
                    "game_name": "Monster Hunter: World",
                    "player_count": 1000,
                    "recorded_at": "2026-10-12T12:00:00+00:00",
                },
                {
                    "app_id": 2246340,
                    "game_name": "Monster Hunter Wilds",
                    "player_count": 2000,
                    "recorded_at": "2026-10-12T12:00:00+00:00",
                },
            ],
            [],
        )

        response = self.client.get("/api/player-stats")
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["status"], "OK")
        self.assertEqual(data["total_active_players"], 3000)
        self.assertEqual(len(data["games"]), 2)
        self.assertEqual(data["failed_games"], 0)

    @patch("app.routes.players.collect_player_counts")
    def test_returns_partial_results(self, mock_collect):
        mock_collect.return_value = (
            [
                {
                    "app_id": 582010,
                    "game_name": "Monster Hunter: World",
                    "player_count": 1000,
                    "recorded_at": "2026-10-12T12:00:00+00:00",
                }
            ],
            [
                {
                    "app_id": 2246340,
                    "game_name": "Monster Hunter Wilds",
                    "error": "Steam timed out",
                }
            ],
        )

        response = self.client.get("/api/player-stats")
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["status"], "PARTIAL")
        self.assertEqual(data["total_active_players"], 1000)
        self.assertEqual(data["failed_games"], 1)

    @patch("app.routes.players.collect_player_counts")
    def test_returns_502_when_all_games_fail(self, mock_collect):
        mock_collect.return_value = (
            [],
            [{"app_id": 582010, "error": "Steam timed out"}],
        )

        response = self.client.get("/api/player-stats")
        data = response.get_json()

        self.assertEqual(response.status_code, 502)
        self.assertEqual(data["status"], "ERROR")
        self.assertEqual(data["games"], [])


if __name__ == "__main__":
    unittest.main()
