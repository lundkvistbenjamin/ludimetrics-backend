import unittest
from unittest.mock import patch

from app import create_app


class PlayerHistoryRouteTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    @patch("app.routes.players.get_player_count_history")
    def test_returns_history(self, mock_history):
        mock_history.return_value = [
            {
                "app_id": 2246340,
                "game_name": "Monster Hunter Wilds",
                "player_count": 1000,
                "recorded_at": "2026-10-12T12:00:00+00:00",
            },
            {
                "app_id": 2246340,
                "game_name": "Monster Hunter Wilds",
                "player_count": 1200,
                "recorded_at": "2026-10-12T18:00:00+00:00",
            },
        ]

        response = self.client.get(
            "/api/player-stats/history?app_id=2246340&limit=100"
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["status"], "OK")
        self.assertEqual(data["count"], 2)
        self.assertEqual(len(data["history"]), 2)
        mock_history.assert_called_once_with(2246340, 100)

    @patch("app.routes.players.get_player_count_history")
    def test_empty_history_is_successful(self, mock_history):
        mock_history.return_value = []

        response = self.client.get(
            "/api/player-stats/history?app_id=2246340"
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["count"], 0)
        self.assertEqual(data["history"], [])

    def test_missing_app_id_is_rejected(self):
        response = self.client.get("/api/player-stats/history")
        self.assertEqual(response.status_code, 400)

    def test_unknown_app_id_is_rejected(self):
        response = self.client.get(
            "/api/player-stats/history?app_id=123"
        )
        self.assertEqual(response.status_code, 400)

    def test_invalid_limit_is_rejected(self):
        response = self.client.get(
            "/api/player-stats/history?app_id=2246340&limit=9999"
        )
        self.assertEqual(response.status_code, 400)

    @patch("app.routes.players.get_player_count_history")
    def test_supabase_failure_returns_502(self, mock_history):
        mock_history.side_effect = RuntimeError("Database unavailable")

        response = self.client.get(
            "/api/player-stats/history?app_id=2246340"
        )
        self.assertEqual(response.status_code, 502)


if __name__ == "__main__":
    unittest.main()