from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
import numpy as np

from .constants import Gem, NUM_GEM_COLORS


@dataclass
class Card:
    id: int
    tier: int
    color: Gem
    points: int
    cost: np.ndarray  # shape (NUM_GEM_COLORS,)


@dataclass
class Noble:
    id: int
    points: int
    requires: np.ndarray  # shape (NUM_GEM_COLORS,)


@dataclass
class PlayerState:
    gems: np.ndarray = field(
        default_factory=lambda: np.zeros(NUM_GEM_COLORS + 1, dtype=np.int32)
    )
    bonuses: np.ndarray = field(
        default_factory=lambda: np.zeros(NUM_GEM_COLORS, dtype=np.int32)
    )
    reserved: list[Card] = field(default_factory=list)
    nobles: list[Noble] = field(default_factory=list)
    points: int = 0

    def effective_cost(self, card: Card) -> np.ndarray:
        """Cost after applying permanent gem bonuses."""
        return np.maximum(card.cost - self.bonuses, 0)

    def can_afford(self, card: Card) -> bool:
        needed = self.effective_cost(card)
        shortfall = np.maximum(needed - self.gems[:NUM_GEM_COLORS], 0).sum()
        return shortfall <= self.gems[Gem.GOLD]

    def can_reserve(self) -> bool:
        return len(self.reserved) < 3


@dataclass
class GameState:
    num_players: int
    bank: np.ndarray  # shape (NUM_GEM_COLORS + 1,) — index 5 is gold
    deck: list[list[Card]]  # deck[tier-1] = shuffled draw pile
    visible: list[list[Card]]  # visible[tier-1] = 4 face-up cards (None if empty)
    nobles: list[Noble]
    players: list[PlayerState]
    current_player: int = 0
    turn: int = 0
    done: bool = False
    winner: Optional[int] = None

    def active_player(self) -> PlayerState:
        return self.players[self.current_player]

    def advance_turn(self):
        self.current_player = (self.current_player + 1) % self.num_players
        self.turn += 1
