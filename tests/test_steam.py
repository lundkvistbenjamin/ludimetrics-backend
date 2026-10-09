
import unittest
from unittest.mock import Mock, patch

import requests

from app.services.steam import (
    collect_player_counts,
    get_current_player_count,
)


class SteamServiceTests(unittest.TestCase):

    @patch("app.services.steam.requests.get")
    def test_get_current_player_count(self, mock_get):
        response = Mock()
        response.json.return_value = {
            "response": {"player_count": 1234}
        }
        mock_get.return_value = response

        result = get_current_player_count(582010)

        self.assertEqual(result, 1234)
        mock_get.assert_called_once()

    @patch("app.services.steam.requests.get")
    def test_invalid_player_count_raises(self, mock_get):
        response = Mock()
        response.json.return_value = {
            "response": {}
        }
        mock_get.return_value = response

        with self.assertRaises(ValueError):
            get_current_player_count(582010)

    @patch("app.services.steam.get_current_player_count")
    def test_collection_records_failures_per_game(self, mock_count):
        mock_count.side_effect = [
            100,
            requests.Timeout("Steam timed out"),
            300,
            400,
            500,
            600,
        ]

        records, errors = collect_player_counts()

        self.assertEqual(len(records), 5)
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0]["app_id"], 1446780)


if __name__ == "__main__":
    unittest.main()