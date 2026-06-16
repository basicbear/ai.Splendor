from __future__ import annotations
import numpy as np
import gymnasium as gym
from gymnasium import spaces

from . import (
    NUM_GEM_COLORS, NUM_ACTIONS, WIN_SCORE,
    MAX_PLAYERS, MAX_NOBLES,
    new_game, legal_actions, apply_action,
)
from .state import GameState

# Observation vector layout (fixed size for up to 4 players; unused slots zero-padded):
#   bank gems:                    6   (5 colors + gold)
#   per player × MAX_PLAYERS(4): (6 gems + 5 bonuses + 1 reserved_count + 1 points) = 13 → 52
#   visible cards × 12:          (1 tier + 1 color + 1 pts + 5 cost) = 8 → 96
#   nobles × MAX_NOBLES(5):      (1 pts + 5 req) = 6 → 30
# Total: 6 + 52 + 96 + 30 = 184
OBS_SIZE = 6 + 13 * MAX_PLAYERS + 8 * 12 + 6 * MAX_NOBLES


def _encode_state(state: GameState, pov: int) -> np.ndarray:
    obs = np.zeros(OBS_SIZE, dtype=np.float32)
    offset = 0

    obs[offset: offset + 6] = state.bank / 7.0
    offset += 6

    order = [(pov + i) % state.num_players for i in range(state.num_players)]
    for pi in order:
        p = state.players[pi]
        obs[offset: offset + 6] = p.gems / 7.0;           offset += 6
        obs[offset: offset + 5] = p.bonuses / 7.0;        offset += 5
        obs[offset] = len(p.reserved) / 3.0;              offset += 1
        obs[offset] = p.points / WIN_SCORE;               offset += 1
    # zero-pad unused player slots so OBS_SIZE is fixed regardless of num_players
    offset += 13 * (MAX_PLAYERS - state.num_players)

    for tier_row in state.visible:
        for card in tier_row:
            if card is not None:
                obs[offset] = card.tier / 3.0
                obs[offset + 1] = card.color / 4.0
                obs[offset + 2] = card.points / 5.0
                obs[offset + 3: offset + 8] = card.cost / 7.0
            offset += 8

    for i in range(MAX_NOBLES):
        if i < len(state.nobles):
            n = state.nobles[i]
            obs[offset] = n.points / 3.0
            obs[offset + 1: offset + 6] = n.requires / 4.0
        offset += 6

    return obs


class SplendorEnv(gym.Env):
    """Splendor environment supporting 2–4 players.

    Observation is from the current player's POV.
    Unused player/noble slots are zero-padded so OBS_SIZE is always 184.
    Reward: +1 for winning, -1 for losing, 0 otherwise.
    """

    metadata = {"render_modes": []}

    def __init__(self, num_players: int = 2, seed: int | None = None):
        assert 2 <= num_players <= MAX_PLAYERS, f"num_players must be 2–{MAX_PLAYERS}"
        super().__init__()
        self.num_players = num_players
        self._seed = seed

        self.observation_space = spaces.Box(
            low=0.0, high=1.0, shape=(OBS_SIZE,), dtype=np.float32
        )
        self.action_space = spaces.Discrete(NUM_ACTIONS)
        self.state: GameState | None = None

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        s = seed if seed is not None else self._seed
        self.state = new_game(self.num_players, seed=s)
        obs = _encode_state(self.state, self.state.current_player)
        info = {"legal_actions": legal_actions(self.state)}
        return obs, info

    def step(self, action: int):
        assert self.state is not None, "call reset() first"

        legal = legal_actions(self.state)
        if action not in legal:
            obs = _encode_state(self.state, self.state.current_player)
            return obs, -1.0, True, False, {"legal_actions": legal}

        pov = self.state.current_player
        self.state = apply_action(self.state, action)

        terminated = self.state.done
        reward = 0.0
        if terminated:
            reward = 1.0 if self.state.winner == pov else -1.0

        obs = _encode_state(self.state, self.state.current_player)
        info = {"legal_actions": legal_actions(self.state) if not terminated else []}
        return obs, reward, terminated, False, info

    def legal_action_mask(self) -> np.ndarray:
        mask = np.zeros(NUM_ACTIONS, dtype=np.bool_)
        for idx in legal_actions(self.state):
            mask[idx] = True
        return mask
