
import unittest
from unittest.mock import patch

import requests

from app import create_app


class PlayerStatsRouteTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    @patch("app.routes.players.get_latest_player_stats")
    def test_returns_player_stats(self, mock_get_latest):
        mock_get_latest.return_value = [
            {
                "app_id": 730,
                "game_name": "Counter-Strike 2",
                "player_count": 1000,
                "rank": 1,
                "peak_player_count": 5000,
                "recorded_at": "2026-10-12T12:00:00+00:00",
            },
            {
                "app_id": 570,
                "game_name": "Dota 2",
                "player_count": 2000,
                "rank": 2,
                "peak_player_count": 6000,
                "recorded_at": "2026-10-12T12:00:00+00:00",
            },
        ]

        response = self.client.get("/api/player-stats")
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["status"], "OK")
        self.assertEqual(data["total_active_players"], 3000)
        self.assertEqual(len(data["games"]), 2)
        self.assertEqual(data["games"][0]["rank"], 1)
        self.assertEqual(data["games"][1]["rank"], 2)
        mock_get_latest.assert_called_once_with()

    @patch("app.routes.players.get_latest_player_stats")
    def test_returns_502_when_supabase_request_fails(
        self, mock_get_latest
    ):
        mock_get_latest.side_effect = requests.RequestException(
            "Supabase unavailable"
        )

        response = self.client.get("/api/player-stats")
        data = response.get_json()

        self.assertEqual(response.status_code, 502)
        self.assertEqual(data["status"], "ERROR")
        self.assertEqual(data["games"], [])
        self.assertEqual(data["total_active_players"], 0)

    @patch("app.routes.players.get_latest_player_stats")
    def test_returns_502_when_service_raises_runtime_error(
        self, mock_get_latest
    ):
        mock_get_latest.side_effect = RuntimeError(
            "Supabase configuration missing"
        )

        response = self.client.get("/api/player-stats")
        data = response.get_json()

        self.assertEqual(response.status_code, 502)
        self.assertEqual(data["status"], "ERROR")

    @patch("app.routes.players.get_latest_player_stats")
    def test_returns_502_when_service_returns_invalid_data(
        self, mock_get_latest
    ):
        mock_get_latest.side_effect = ValueError(
            "Invalid Supabase response"
        )

        response = self.client.get("/api/player-stats")
        data = response.get_json()

        self.assertEqual(response.status_code, 502)
        self.assertEqual(data["status"], "ERROR")

    @patch("app.routes.players.get_latest_player_stats")
    def test_returns_404_when_no_snapshots_exist(
        self, mock_get_latest
    ):
        mock_get_latest.return_value = []

        response = self.client.get("/api/player-stats")
        data = response.get_json()

        self.assertEqual(response.status_code, 404)
        self.assertEqual(data["status"], "ERROR")
        self.assertEqual(data["games"], [])
        self.assertEqual(data["total_active_players"], 0)


if __name__ == "__main__":
    unittest.main()
