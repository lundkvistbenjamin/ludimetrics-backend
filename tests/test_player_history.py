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
                "app_id": 730,
                "game_name": "Counter-Strike 2",
                "player_count": 1000,
                "rank": 1,
                "peak_player_count": 5000,
                "recorded_at": "2026-10-12T12:00:00+00:00",
            },
            {
                "app_id": 730,
                "game_name": "Counter-Strike 2",
                "player_count": 1200,
                "rank": 1,
                "peak_player_count": 5000,
                "recorded_at": "2026-10-12T18:00:00+00:00",
            },
        ]

        response = self.client.get(
            "/api/player-stats/history?app_id=730&limit=100"
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["status"], "OK")
        self.assertEqual(data["app_id"], 730)
        self.assertEqual(data["count"], 2)
        self.assertEqual(len(data["history"]), 2)
        mock_history.assert_called_once_with(730, 100)

    @patch("app.routes.players.get_player_count_history")
    def test_empty_history_is_successful(self, mock_history):
        mock_history.return_value = []

        response = self.client.get(
            "/api/player-stats/history?app_id=730"
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["count"], 0)
        self.assertEqual(data["history"], [])

    def test_missing_app_id_is_rejected(self):
        response = self.client.get("/api/player-stats/history")
        self.assertEqual(response.status_code, 400)

    def test_non_integer_app_id_is_rejected(self):
        response = self.client.get(
            "/api/player-stats/history?app_id=abc"
        )
        self.assertEqual(response.status_code, 400)

    def test_non_positive_app_id_is_rejected(self):
        for app_id in ("0", "-1"):
            with self.subTest(app_id=app_id):
                response = self.client.get(
                    f"/api/player-stats/history?app_id={app_id}"
                )
                self.assertEqual(response.status_code, 400)

    def test_invalid_limit_is_rejected(self):
        for limit in ("abc", "0", "1001", "9999"):
            with self.subTest(limit=limit):
                response = self.client.get(
                    f"/api/player-stats/history?app_id=730&limit={limit}"
                )
                self.assertEqual(response.status_code, 400)

    @patch("app.routes.players.get_player_count_history")
    def test_supabase_failure_returns_502(self, mock_history):
        mock_history.side_effect = RuntimeError("Database unavailable")

        response = self.client.get(
            "/api/player-stats/history?app_id=730"
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 502)
        self.assertEqual(data["status"], "ERROR")
        self.assertEqual(data["app_id"], 730)
        self.assertEqual(data["history"], [])


if __name__ == "__main__":
    unittest.main()