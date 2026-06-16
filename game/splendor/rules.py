from __future__ import annotations
import random
import numpy as np

from .constants import (
    Gem, CARDS, NOBLES, NUM_GEM_COLORS,
    BANK_GEMS_BY_PLAYERS, NUM_VISIBLE_PER_TIER, WIN_SCORE,
)
from .state import Card, Noble, PlayerState, GameState
from .actions import Action, ActionType, ALL_ACTIONS


def _build_decks() -> tuple[list[list[Card]], list[list[Card]]]:
    tiers: list[list[Card]] = [[], [], []]
    for idx, cd in enumerate(CARDS):
        card = Card(
            id=idx,
            tier=cd.tier,
            color=cd.color,
            points=cd.points,
            cost=np.array([cd.white, cd.blue, cd.green, cd.red, cd.black], dtype=np.int32),
        )
        tiers[cd.tier - 1].append(card)
    for deck in tiers:
        random.shuffle(deck)
    return tiers


def _build_nobles(n: int) -> list[Noble]:
    pool = [
        Noble(
            id=i,
            points=nd.points,
            requires=np.array([nd.white, nd.blue, nd.green, nd.red, nd.black], dtype=np.int32),
        )
        for i, nd in enumerate(NOBLES)
    ]
    random.shuffle(pool)
    return pool[:n]


def new_game(num_players: int, seed: int | None = None) -> GameState:
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)

    bank_count = BANK_GEMS_BY_PLAYERS[num_players]
    bank = np.array([bank_count] * NUM_GEM_COLORS + [5], dtype=np.int32)

    decks = _build_decks()
    visible: list[list[Card]] = []
    for deck in decks:
        row = []
        for _ in range(NUM_VISIBLE_PER_TIER):
            row.append(deck.pop() if deck else None)
        visible.append(row)

    nobles = _build_nobles(num_players + 1)
    players = [PlayerState() for _ in range(num_players)]

    return GameState(
        num_players=num_players,
        bank=bank,
        deck=decks,
        visible=visible,
        nobles=nobles,
        players=players,
    )


def legal_actions(state: GameState) -> list[int]:
    player = state.active_player()
    legal = []

    for idx, action in enumerate(ALL_ACTIONS):
        if _is_legal(action, state, player):
            legal.append(idx)

    return legal


def _is_legal(action: Action, state: GameState, player: PlayerState) -> bool:
    if action.type == ActionType.TAKE_THREE:
        mask = action.gems
        if sum(mask) != 3:
            return False
        # must have at least 1 of each requested color in bank
        for c, take in enumerate(mask):
            if take and state.bank[c] < 1:
                return False
        # player can hold at most 10 gems
        total_held = player.gems.sum()
        if total_held + 3 > 10:
            return False
        return True

    if action.type == ActionType.TAKE_TWO:
        c = action.gems[0]
        if state.bank[c] < 4:
            return False
        if player.gems.sum() + 2 > 10:
            return False
        return True

    if action.type == ActionType.BUY_VISIBLE:
        card = state.visible[action.tier - 1][action.slot]
        if card is None:
            return False
        return player.can_afford(card)

    if action.type == ActionType.BUY_RESERVED:
        if action.reserved_index >= len(player.reserved):
            return False
        card = player.reserved[action.reserved_index]
        return player.can_afford(card)

    if action.type == ActionType.RESERVE_VISIBLE:
        if not player.can_reserve():
            return False
        card = state.visible[action.tier - 1][action.slot]
        return card is not None

    if action.type == ActionType.RESERVE_DECK:
        if not player.can_reserve():
            return False
        return len(state.deck[action.tier - 1]) > 0

    return False


def apply_action(state: GameState, action_idx: int) -> GameState:
    action = ALL_ACTIONS[action_idx]
    player = state.active_player()

    if action.type == ActionType.TAKE_THREE:
        for c, take in enumerate(action.gems):
            if take:
                state.bank[c] -= 1
                player.gems[c] += 1

    elif action.type == ActionType.TAKE_TWO:
        c = action.gems[0]
        state.bank[c] -= 2
        player.gems[c] += 2

    elif action.type in (ActionType.BUY_VISIBLE, ActionType.BUY_RESERVED):
        if action.type == ActionType.BUY_VISIBLE:
            card = state.visible[action.tier - 1][action.slot]
            state.visible[action.tier - 1][action.slot] = None
        else:
            card = player.reserved.pop(action.reserved_index)

        _pay_for_card(state, player, card)
        player.bonuses[card.color] += 1
        player.points += card.points

        # refill visible slot
        if action.type == ActionType.BUY_VISIBLE:
            deck = state.deck[card.tier - 1]
            state.visible[card.tier - 1][action.slot] = deck.pop() if deck else None

    elif action.type == ActionType.RESERVE_VISIBLE:
        card = state.visible[action.tier - 1][action.slot]
        state.visible[action.tier - 1][action.slot] = None
        player.reserved.append(card)
        if state.bank[Gem.GOLD] > 0:
            state.bank[Gem.GOLD] -= 1
            player.gems[Gem.GOLD] += 1
        deck = state.deck[card.tier - 1]
        state.visible[card.tier - 1][action.slot] = deck.pop() if deck else None

    elif action.type == ActionType.RESERVE_DECK:
        deck = state.deck[action.tier - 1]
        card = deck.pop()
        player.reserved.append(card)
        if state.bank[Gem.GOLD] > 0:
            state.bank[Gem.GOLD] -= 1
            player.gems[Gem.GOLD] += 1

    _check_nobles(state, player)
    _check_win(state)

    if not state.done:
        state.advance_turn()

    return state


def _pay_for_card(state: GameState, player: PlayerState, card: Card):
    needed = player.effective_cost(card)
    for c in range(NUM_GEM_COLORS):
        pay = min(needed[c], player.gems[c])
        player.gems[c] -= pay
        state.bank[c] += pay
        shortfall = needed[c] - pay
        if shortfall > 0:
            player.gems[Gem.GOLD] -= shortfall
            state.bank[Gem.GOLD] += shortfall


def _check_nobles(state: GameState, player: PlayerState):
    for noble in list(state.nobles):
        if np.all(player.bonuses >= noble.requires):
            player.nobles.append(noble)
            player.points += noble.points
            state.nobles.remove(noble)
            break  # at most one noble per turn


def _check_win(state: GameState):
    if state.current_player == state.num_players - 1:
        # end of round: check if any player hit WIN_SCORE
        winners = [i for i, p in enumerate(state.players) if p.points >= WIN_SCORE]
        if winners:
            # tiebreak: most points, then fewest cards
            state.done = True
            state.winner = max(
                winners,
                key=lambda i: (state.players[i].points, -sum(state.players[i].bonuses)),
            )
