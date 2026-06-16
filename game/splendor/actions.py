from __future__ import annotations
from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional
import numpy as np

from .constants import Gem, NUM_GEM_COLORS


class ActionType(Enum):
    TAKE_THREE = auto()   # take 1 each of 3 different gem colors
    TAKE_TWO = auto()     # take 2 of the same gem color
    BUY_VISIBLE = auto()  # buy a face-up card
    BUY_RESERVED = auto() # buy a reserved card
    RESERVE_VISIBLE = auto()
    RESERVE_DECK = auto() # reserve top card of a tier (blind)


@dataclass(frozen=True)
class Action:
    type: ActionType
    # TAKE_THREE: gems is a bool mask of length 5 (which colors to take)
    # TAKE_TWO:   gems is [color]
    # BUY/RESERVE_VISIBLE: tier (1-3) + slot (0-3)
    # BUY_RESERVED:        reserved_index (0-2)
    # RESERVE_DECK:        tier (1-3)
    gems: Optional[tuple[int, ...]] = None
    tier: Optional[int] = None
    slot: Optional[int] = None
    reserved_index: Optional[int] = None


def _take_three_actions() -> list[Action]:
    actions = []
    for i in range(NUM_GEM_COLORS):
        for j in range(i + 1, NUM_GEM_COLORS):
            for k in range(j + 1, NUM_GEM_COLORS):
                mask = [0] * NUM_GEM_COLORS
                mask[i] = mask[j] = mask[k] = 1
                actions.append(Action(ActionType.TAKE_THREE, gems=tuple(mask)))
    return actions


def _take_two_actions() -> list[Action]:
    return [Action(ActionType.TAKE_TWO, gems=(c,)) for c in range(NUM_GEM_COLORS)]


def _buy_visible_actions() -> list[Action]:
    return [Action(ActionType.BUY_VISIBLE, tier=t, slot=s) for t in range(1, 4) for s in range(4)]


def _buy_reserved_actions() -> list[Action]:
    return [Action(ActionType.BUY_RESERVED, reserved_index=i) for i in range(3)]


def _reserve_visible_actions() -> list[Action]:
    return [Action(ActionType.RESERVE_VISIBLE, tier=t, slot=s) for t in range(1, 4) for s in range(4)]


def _reserve_deck_actions() -> list[Action]:
    return [Action(ActionType.RESERVE_DECK, tier=t) for t in range(1, 4)]


# Full flat action space — index into this list to get an Action
ALL_ACTIONS: list[Action] = (
    _take_three_actions()    # 10
    + _take_two_actions()    # 5
    + _buy_visible_actions() # 12
    + _buy_reserved_actions()# 3
    + _reserve_visible_actions() # 12
    + _reserve_deck_actions()    # 3
)

ACTION_TO_IDX = {a: i for i, a in enumerate(ALL_ACTIONS)}
NUM_ACTIONS = len(ALL_ACTIONS)  # 45
