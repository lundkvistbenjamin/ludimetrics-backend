import os
import unittest
from unittest.mock import Mock, patch

from app.services.telemetry import get_player_count_history


class PlayerCountHistoryServiceTests(unittest.TestCase):
    @patch.dict(
        os.environ,
        {
            "SUPABASE_URL": "https://example.supabase.co",
            "SUPABASE_KEY": "test-key",
        },
    )
    @patch("app.services.telemetry.requests.get")
    def test_returns_latest_records_in_chronological_order(
        self, mock_get
    ):
        newest_first = [
            {
                "app_id": 2246340,
                "game_name": "Monster Hunter Wilds",
                "player_count": 1200,
                "recorded_at": "2026-10-12T18:00:00+00:00",
            },
            {
                "app_id": 2246340,
                "game_name": "Monster Hunter Wilds",
                "player_count": 1000,
                "recorded_at": "2026-10-12T12:00:00+00:00",
            },
        ]

        mock_response = Mock()
        mock_response.json.return_value = newest_first
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        history = get_player_count_history(2246340, limit=2)

        self.assertEqual(
            [record["player_count"] for record in history],
            [1000, 1200],
        )

        mock_get.assert_called_once()
        args, kwargs = mock_get.call_args

        self.assertEqual(
            args[0],
            "https://example.supabase.co/rest/v1/player_count_snapshots",
        )
        self.assertEqual(kwargs["params"]["app_id"], "eq.2246340")
        self.assertEqual(
            kwargs["params"]["order"],
            "recorded_at.desc",
        )
        self.assertEqual(kwargs["params"]["limit"], 2)
        self.assertEqual(kwargs["timeout"], 15)

    @patch.dict(
        os.environ,
        {
            "SUPABASE_URL": "https://example.supabase.co",
            "SUPABASE_KEY": "test-key",
        },
    )
    @patch("app.services.telemetry.requests.get")
    def test_empty_history_returns_empty_list(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = []
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        history = get_player_count_history(2246340)

        self.assertEqual(history, [])

    @patch.dict(
        os.environ,
        {
            "SUPABASE_URL": "https://example.supabase.co",
            "SUPABASE_KEY": "test-key",
        },
    )
    @patch("app.services.telemetry.requests.get")
    def test_unexpected_response_type_raises_value_error(
        self, mock_get
    ):
        mock_response = Mock()
        mock_response.json.return_value = {"unexpected": "object"}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        with self.assertRaises(ValueError):
            get_player_count_history(2246340)

    @patch.dict(os.environ, {}, clear=True)
    def test_missing_configuration_raises_runtime_error(self):
        with self.assertRaises(RuntimeError):
            get_player_count_history(2246340)


if __name__ == "__main__":
    unittest.main()