
MONSTER_HUNTER_GAMES = [
    {
        "app_id": 582010,
        "name": "Monster Hunter: World",
    },
    {
        "app_id": 1446780,
        "name": "Monster Hunter Rise",
    },
    {
        "app_id": 1277400,
        "name": "Monster Hunter Stories 2: Wings of Ruin",
    },
    {
        "app_id": 2356560,
        "name": "Monster Hunter Stories",
    },
    {
        "app_id": 2246340,
        "name": "Monster Hunter Wilds",
    },
    {
        "app_id": 2852190,
        "name": "Monster Hunter Stories 3: Twisted Reflection",
    },
]


def get_monster_hunter_games():
    return [game.copy() for game in MONSTER_HUNTER_GAMES]