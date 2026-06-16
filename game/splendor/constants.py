from enum import IntEnum
from typing import NamedTuple


class Gem(IntEnum):
    WHITE = 0
    BLUE = 1
    GREEN = 2
    RED = 3
    BLACK = 4
    GOLD = 5  # joker/wild


NUM_GEM_COLORS = 5  # excluding gold
MAX_RESERVED = 3
WIN_SCORE = 15
MAX_PLAYERS = 4
MAX_NOBLES = MAX_PLAYERS + 1  # num_players + 1 nobles are dealt each game


class CardDef(NamedTuple):
    tier: int
    color: Gem
    points: int
    white: int
    blue: int
    green: int
    red: int
    black: int


class NobleDef(NamedTuple):
    points: int
    white: int
    blue: int
    green: int
    red: int
    black: int


CARDS: list[CardDef] = [
    # --- Tier 1 ---
    CardDef(tier=1, color=Gem.BLACK, points=0, white=0, blue=0, green=0, red=0, black=0),  # placeholder; replace with full deck
    CardDef(tier=1, color=Gem.BLACK, points=0, white=1, blue=1, green=1, red=1, black=0),
    CardDef(tier=1, color=Gem.BLACK, points=0, white=1, blue=2, green=1, red=1, black=0),
    CardDef(tier=1, color=Gem.BLACK, points=0, white=2, blue=2, green=0, red=1, black=0),
    CardDef(tier=1, color=Gem.BLACK, points=0, white=0, blue=0, green=1, red=2, black=2),
    CardDef(tier=1, color=Gem.BLACK, points=0, white=0, blue=0, green=0, red=3, black=0),
    CardDef(tier=1, color=Gem.BLACK, points=0, white=0, blue=1, green=0, red=2, black=2),
    CardDef(tier=1, color=Gem.BLACK, points=1, white=0, blue=4, green=0, red=0, black=0),
    CardDef(tier=1, color=Gem.WHITE, points=0, white=0, blue=0, green=0, red=0, black=0),
    CardDef(tier=1, color=Gem.WHITE, points=0, white=0, blue=1, green=1, red=1, black=1),
    CardDef(tier=1, color=Gem.WHITE, points=0, white=0, blue=1, green=2, red=1, black=1),
    CardDef(tier=1, color=Gem.WHITE, points=0, white=0, blue=2, green=2, red=0, black=1),
    CardDef(tier=1, color=Gem.WHITE, points=0, white=0, blue=0, green=2, red=1, black=2),
    CardDef(tier=1, color=Gem.WHITE, points=0, white=2, blue=0, green=0, red=0, black=3),
    CardDef(tier=1, color=Gem.WHITE, points=0, white=2, blue=0, green=0, red=2, black=1),
    CardDef(tier=1, color=Gem.WHITE, points=1, white=0, blue=0, green=0, red=3, black=1),
    CardDef(tier=1, color=Gem.BLUE,  points=0, white=1, blue=0, green=0, red=1, black=1),
    CardDef(tier=1, color=Gem.BLUE,  points=0, white=1, blue=0, green=1, red=2, black=1),
    CardDef(tier=1, color=Gem.BLUE,  points=0, white=1, blue=0, green=1, red=1, black=2),
    CardDef(tier=1, color=Gem.BLUE,  points=0, white=0, blue=0, green=0, red=0, black=3),
    CardDef(tier=1, color=Gem.BLUE,  points=0, white=1, blue=0, green=2, red=2, black=0),
    CardDef(tier=1, color=Gem.BLUE,  points=0, white=2, blue=0, green=2, red=0, black=1),
    CardDef(tier=1, color=Gem.BLUE,  points=0, white=0, blue=0, green=3, red=0, black=0),
    CardDef(tier=1, color=Gem.BLUE,  points=1, white=0, blue=0, green=0, red=0, black=4),
    CardDef(tier=1, color=Gem.GREEN, points=0, white=1, blue=1, green=0, red=1, black=1),
    CardDef(tier=1, color=Gem.GREEN, points=0, white=1, blue=1, green=0, red=1, black=2),
    CardDef(tier=1, color=Gem.GREEN, points=0, white=2, blue=1, green=0, red=0, black=2),
    CardDef(tier=1, color=Gem.GREEN, points=0, white=0, blue=1, green=0, red=0, black=2),
    CardDef(tier=1, color=Gem.GREEN, points=0, white=0, blue=3, green=0, red=0, black=0),
    CardDef(tier=1, color=Gem.GREEN, points=0, white=2, blue=1, green=0, red=2, black=0),
    CardDef(tier=1, color=Gem.GREEN, points=0, white=0, blue=2, green=0, red=1, black=0),
    CardDef(tier=1, color=Gem.GREEN, points=1, white=0, blue=0, green=0, red=4, black=0),
    CardDef(tier=1, color=Gem.RED,   points=0, white=1, blue=1, green=1, red=0, black=1),
    CardDef(tier=1, color=Gem.RED,   points=0, white=2, blue=1, green=1, red=0, black=1),
    CardDef(tier=1, color=Gem.RED,   points=0, white=2, blue=0, green=1, red=0, black=2),
    CardDef(tier=1, color=Gem.RED,   points=0, white=3, blue=0, green=0, red=0, black=0),
    CardDef(tier=1, color=Gem.RED,   points=0, white=2, blue=0, green=1, red=0, black=0),
    CardDef(tier=1, color=Gem.RED,   points=0, white=0, blue=2, green=1, red=0, black=2),
    CardDef(tier=1, color=Gem.RED,   points=0, white=0, blue=0, green=0, red=0, black=0),
    CardDef(tier=1, color=Gem.RED,   points=1, white=4, blue=0, green=0, red=0, black=0),
    # --- Tier 2 ---
    CardDef(tier=2, color=Gem.BLACK, points=1, white=3, blue=2, green=2, red=0, black=0),
    CardDef(tier=2, color=Gem.BLACK, points=1, white=3, blue=0, green=3, red=0, black=2),
    CardDef(tier=2, color=Gem.BLACK, points=2, white=0, blue=1, green=4, red=2, black=0),
    CardDef(tier=2, color=Gem.BLACK, points=2, white=0, blue=0, green=5, red=3, black=0),
    CardDef(tier=2, color=Gem.BLACK, points=2, white=5, blue=0, green=0, red=0, black=0),
    CardDef(tier=2, color=Gem.BLACK, points=3, white=0, blue=0, green=0, red=0, black=6),
    CardDef(tier=2, color=Gem.WHITE, points=1, white=0, blue=0, green=3, red=2, black=2),
    CardDef(tier=2, color=Gem.WHITE, points=1, white=0, blue=2, green=3, red=0, black=3),
    CardDef(tier=2, color=Gem.WHITE, points=2, white=2, blue=4, green=1, red=0, black=0),
    CardDef(tier=2, color=Gem.WHITE, points=2, white=3, blue=5, green=0, red=0, black=0),
    CardDef(tier=2, color=Gem.WHITE, points=2, white=0, blue=0, green=0, red=0, black=5),
    CardDef(tier=2, color=Gem.WHITE, points=3, white=6, blue=0, green=0, red=0, black=0),
    CardDef(tier=2, color=Gem.BLUE,  points=1, white=0, blue=2, green=2, red=3, black=0),
    CardDef(tier=2, color=Gem.BLUE,  points=1, white=0, blue=2, green=0, red=3, black=0),  # approximate
    CardDef(tier=2, color=Gem.BLUE,  points=2, white=0, blue=0, green=1, red=4, black=2),
    CardDef(tier=2, color=Gem.BLUE,  points=2, white=0, blue=0, green=0, red=5, black=3),
    CardDef(tier=2, color=Gem.BLUE,  points=2, white=0, blue=5, green=0, red=0, black=0),
    CardDef(tier=2, color=Gem.BLUE,  points=3, white=0, blue=6, green=0, red=0, black=0),
    CardDef(tier=2, color=Gem.GREEN, points=1, white=2, blue=3, green=0, red=0, black=2),
    CardDef(tier=2, color=Gem.GREEN, points=1, white=3, blue=0, green=2, red=3, black=0),
    CardDef(tier=2, color=Gem.GREEN, points=2, white=4, blue=2, green=0, red=0, black=1),
    CardDef(tier=2, color=Gem.GREEN, points=2, white=0, blue=0, green=0, red=3, black=5),
    CardDef(tier=2, color=Gem.GREEN, points=2, white=0, blue=0, green=5, red=0, black=0),
    CardDef(tier=2, color=Gem.GREEN, points=3, white=0, blue=0, green=6, red=0, black=0),
    CardDef(tier=2, color=Gem.RED,   points=1, white=2, blue=0, green=0, red=2, black=3),
    CardDef(tier=2, color=Gem.RED,   points=1, white=0, blue=3, green=0, red=2, black=3),
    CardDef(tier=2, color=Gem.RED,   points=2, white=1, blue=0, green=0, red=2, black=4),
    CardDef(tier=2, color=Gem.RED,   points=2, white=3, blue=5, green=0, red=0, black=0),  # approximate
    CardDef(tier=2, color=Gem.RED,   points=2, white=0, blue=0, green=0, red=5, black=0),
    CardDef(tier=2, color=Gem.RED,   points=3, white=0, blue=0, green=0, red=6, black=0),
    # --- Tier 3 ---
    CardDef(tier=3, color=Gem.BLACK, points=3, white=3, blue=3, green=5, red=3, black=0),
    CardDef(tier=3, color=Gem.BLACK, points=4, white=0, blue=0, green=0, red=7, black=0),
    CardDef(tier=3, color=Gem.BLACK, points=4, white=0, blue=0, green=3, red=6, black=3),
    CardDef(tier=3, color=Gem.BLACK, points=5, white=0, blue=0, green=0, red=7, black=3),
    CardDef(tier=3, color=Gem.WHITE, points=3, white=0, blue=3, green=3, red=5, black=3),
    CardDef(tier=3, color=Gem.WHITE, points=4, white=7, blue=0, green=0, red=0, black=0),
    CardDef(tier=3, color=Gem.WHITE, points=4, white=7, blue=3, green=0, red=0, black=0),
    CardDef(tier=3, color=Gem.WHITE, points=5, white=7, blue=3, green=0, red=0, black=0),  # approximate
    CardDef(tier=3, color=Gem.BLUE,  points=3, white=3, blue=0, green=3, red=3, black=5),
    CardDef(tier=3, color=Gem.BLUE,  points=4, white=0, blue=7, green=0, red=0, black=0),
    CardDef(tier=3, color=Gem.BLUE,  points=4, white=3, blue=6, green=3, red=0, black=0),
    CardDef(tier=3, color=Gem.BLUE,  points=5, white=3, blue=7, green=3, red=0, black=0),  # approximate
    CardDef(tier=3, color=Gem.GREEN, points=3, white=5, blue=3, green=0, red=3, black=3),
    CardDef(tier=3, color=Gem.GREEN, points=4, white=0, blue=0, green=7, red=0, black=0),
    CardDef(tier=3, color=Gem.GREEN, points=4, white=0, blue=3, green=6, red=3, black=0),
    CardDef(tier=3, color=Gem.GREEN, points=5, white=0, blue=3, green=7, red=3, black=0),  # approximate
    CardDef(tier=3, color=Gem.RED,   points=3, white=3, blue=5, green=3, red=0, black=3),
    CardDef(tier=3, color=Gem.RED,   points=4, white=0, blue=0, green=0, red=0, black=7),
    CardDef(tier=3, color=Gem.RED,   points=4, white=0, blue=0, green=3, red=3, black=6),
    CardDef(tier=3, color=Gem.RED,   points=5, white=3, blue=0, green=3, red=3, black=7),  # approximate
]

NOBLES: list[NobleDef] = [
    NobleDef(points=3, white=3, blue=3, green=3, red=0, black=0),
    NobleDef(points=3, white=0, blue=3, green=3, red=3, black=0),
    NobleDef(points=3, white=0, blue=0, green=3, red=3, black=3),
    NobleDef(points=3, white=3, blue=0, green=0, red=3, black=3),
    NobleDef(points=3, white=3, blue=3, green=0, red=0, black=3),
    NobleDef(points=3, white=4, blue=4, green=0, red=0, black=0),
    NobleDef(points=3, white=0, blue=4, green=4, red=0, black=0),
    NobleDef(points=3, white=0, blue=0, green=4, red=4, black=0),
    NobleDef(points=3, white=0, blue=0, green=0, red=4, black=4),
    NobleDef(points=3, white=4, blue=0, green=0, red=0, black=4),
]

# Gems in bank by player count
BANK_GEMS_BY_PLAYERS = {2: 4, 3: 5, 4: 7}
NUM_VISIBLE_PER_TIER = 4
