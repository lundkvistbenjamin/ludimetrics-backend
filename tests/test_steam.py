import unittest
from unittest.mock import Mock, patch

import requests

from app.services.steam import (
    collect_player_counts,
    get_top_games,
)


class SteamServiceTests(unittest.TestCase):
    @patch("app.services.steam._get_game_names")
    @patch("app.services.steam.requests.get")
    def test_get_top_games_returns_chart_entries(
        self, mock_get, mock_names
    ):
        response = Mock()
        response.json.return_value = {
            "response": {
                "ranks": [
                    {
                        "appid": 730,
                        "rank": 1,
                        "concurrent_in_game": 10000,
                        "peak_in_game": 20000,
                    },
                    {
                        "appid": 570,
                        "rank": 2,
                        "concurrent_in_game": 8000,
                        "peak_in_game": 15000,
                    },
                ]
            }
        }
        response.raise_for_status.return_value = None
        mock_get.return_value = response
        mock_names.return_value = {
            730: "Counter-Strike 2",
            570: "Dota 2",
        }

        from app.services.steam import get_top_games

        games = get_top_games()

        self.assertEqual(len(games), 2)
        self.assertEqual(games[0]["app_id"], 730)
        self.assertEqual(games[0]["game_name"], "Counter-Strike 2")
        self.assertEqual(games[0]["rank"], 1)
        self.assertEqual(games[0]["player_count"], 10000)
        self.assertEqual(games[0]["peak_player_count"], 20000)
        self.assertEqual(games[1]["game_name"], "Dota 2")

        mock_get.assert_called_once()
        mock_names.assert_called_once_with([730, 570])

    @patch("app.services.steam.requests.get")
    def test_steam_http_error_is_raised(self, mock_get):
        response = Mock()
        response.raise_for_status.side_effect = requests.HTTPError(
            "Steam unavailable"
        )
        mock_get.return_value = response

        with self.assertRaises(requests.HTTPError):
            get_top_games()

    @patch("app.services.steam.requests.get")
    def test_empty_chart_raises_value_error(self, mock_get):
        response = Mock()
        response.json.return_value = {"response": {"ranks": []}}
        response.raise_for_status.return_value = None
        mock_get.return_value = response

        with self.assertRaises(ValueError):
            get_top_games()

    @patch("app.services.steam.requests.get")
    def test_missing_chart_data_raises_value_error(self, mock_get):
        response = Mock()
        response.json.return_value = {}
        response.raise_for_status.return_value = None
        mock_get.return_value = response

        with self.assertRaises(ValueError):
            get_top_games()

    @patch("app.services.steam._get_game_names")
    @patch("app.services.steam.requests.get")
    def test_invalid_app_id_raises_value_error(
        self, mock_get, mock_names
    ):
        response = Mock()
        response.json.return_value = {
            "response": {
                "ranks": [
                    {
                        "appid": 0,
                        "rank": 1,
                        "concurrent_in_game": 100,
                        "peak_in_game": 200,
                    }
                ]
            }
        }
        response.raise_for_status.return_value = None
        mock_get.return_value = response

        with self.assertRaises(ValueError):
            get_top_games()

        mock_names.assert_not_called()

    @patch("app.services.steam._get_game_names")
    @patch("app.services.steam.requests.get")
    def test_invalid_player_count_raises_value_error(
        self, mock_get, mock_names
    ):
        response = Mock()
        response.json.return_value = {
            "response": {
                "ranks": [
                    {
                        "appid": 730,
                        "rank": 1,
                        "concurrent_in_game": -1,
                        "peak_in_game": 200,
                    }
                ]
            }
        }
        response.raise_for_status.return_value = None
        mock_get.return_value = response

        with self.assertRaises(ValueError):
            get_top_games()

        mock_names.assert_not_called()

    @patch("app.services.steam._get_game_names")
    @patch("app.services.steam.requests.get")
    def test_invalid_rank_raises_value_error(
        self, mock_get, mock_names
    ):
        response = Mock()
        response.json.return_value = {
            "response": {
                "ranks": [
                    {
                        "appid": 730,
                        "rank": 101,
                        "concurrent_in_game": 100,
                        "peak_in_game": 200,
                    }
                ]
            }
        }
        response.raise_for_status.return_value = None
        mock_get.return_value = response

        with self.assertRaises(ValueError):
            get_top_games()

        mock_names.assert_not_called()

    @patch("app.services.steam.get_top_games")
    def test_collect_player_counts_creates_snapshot_records(
        self, mock_top_games
    ):
        mock_top_games.return_value = [
            {
                "app_id": 730,
                "game_name": "Counter-Strike 2",
                "player_count": 1000,
                "rank": 1,
                "peak_player_count": 5000,
            },
            {
                "app_id": 570,
                "game_name": "Dota 2",
                "player_count": 800,
                "rank": 2,
                "peak_player_count": 4000,
            },
        ]

        records, errors = collect_player_counts()

        self.assertEqual(len(records), 2)
        self.assertEqual(errors, [])
        self.assertEqual(records[0]["app_id"], 730)
        self.assertEqual(records[0]["game_name"], "Counter-Strike 2")
        self.assertEqual(records[0]["player_count"], 1000)
        self.assertEqual(records[0]["rank"], 1)
        self.assertEqual(records[0]["peak_player_count"], 5000)
        self.assertIn("recorded_at", records[0])
        self.assertEqual(records[1]["app_id"], 570)

    @patch("app.services.steam.requests.get")
    def test_game_name_lookup_uses_fallback_when_store_request_fails(
        self, mock_get
    ):
        from app.services.steam import _get_game_names

        mock_get.side_effect = requests.Timeout("Store timed out")

        names = _get_game_names([730])

        self.assertEqual(names[730], "Steam App 730")


if __name__ == "__main__":
    unittest.main()