# splendor-game

Python package implementing the Splendor board game engine and a [Gymnasium](https://gymnasium.farama.org/)-compatible environment for RL training.

## Package layout

```
splendor/
├── constants.py   # Gem enum, full card/noble data, game parameters
├── state.py       # GameState, PlayerState, Card, Noble dataclasses
├── actions.py     # Action types + flat ALL_ACTIONS list (45 actions total)
├── rules.py       # new_game(), legal_actions(), apply_action()
└── env.py         # SplendorEnv (Gymnasium Env)
```

## Action space

45 discrete actions, always indexed into `splendor.actions.ALL_ACTIONS`:

| Type | Count | Why | Description |
|---|---|---|---|
| `TAKE_THREE` | 10 | C(5,3) — choose 3 colors from 5 | Take 1 each of 3 different gem colors |
| `TAKE_TWO` | 5 | 1 per gem color | Take 2 of the same color (bank must have ≥ 4) |
| `BUY_VISIBLE` | 12 | 3 tiers × 4 slots | Buy a face-up card |
| `BUY_RESERVED` | 3 | up to 3 reserved cards | Buy one of your reserved cards |
| `RESERVE_VISIBLE` | 12 | 3 tiers × 4 slots | Reserve a face-up card (+ take 1 gold) |
| `RESERVE_DECK` | 3 | 1 per tier | Reserve top card of a tier blind (+ take 1 gold) |

Actions encode *where* to act (slot, tier, reserved index), not which specific card, so the action space stays fixed-size regardless of which cards are on the board. Illegal actions are filtered at runtime via `legal_actions(state)` or `env.legal_action_mask()`.

## Observation space

Flat `float32` vector of length **184**, normalized to `[0, 1]`. Size is fixed for up to 4 players — unused player and noble slots are zero-padded so the same model weights work for any player count.

| Segment | Size | Contents |
|---|---|---|
| Bank gems | 6 | 5 colors + gold |
| Current player | 13 | gems (6), bonuses (5), reserved count (1), points (1) |
| Opponents × 3 | 39 | same 13-feature layout per opponent, zero-padded if < 4 players |
| Visible cards | 96 | 12 cards × 8 features (tier, color, pts, 5× cost) |
| Nobles × 5 | 30 | pts (1) + requirements (5) per noble, zero-padded if < 5 nobles |

## Usage

```python
from splendor.env import SplendorEnv
from splendor.rules import new_game, legal_actions, apply_action

# Low-level game engine
state = new_game(num_players=2, seed=0)
actions = legal_actions(state)
state = apply_action(state, actions[0])

# Gymnasium environment
env = SplendorEnv(num_players=2)
obs, info = env.reset(seed=0)
obs, reward, terminated, truncated, info = env.step(info["legal_actions"][0])
mask = env.legal_action_mask()  # bool array, shape (45,)
```

## Reading the code

Read the files in this order — each one builds directly on the last:

1. **`constants.py`** — start here. Defines the `Gem` enum, all card and noble data, and global limits (`MAX_PLAYERS`, `WIN_SCORE`, etc.). Everything else imports from this file.

2. **`state.py`** — defines the data structures: `Card`, `Noble`, `PlayerState`, and `GameState`. No logic lives here, just the shape of the game at any point in time. Reading this tells you exactly what information exists and how it is organised.

3. **`actions.py`** — defines every possible move as a frozen `Action` dataclass, then builds `ALL_ACTIONS`, the flat list of all 45. Understanding this list is the key to understanding how the engine and the model communicate — every action is just an integer index into it.

4. **`rules.py`** — the game logic. Read `new_game` to see how a game is initialised, `legal_actions` to see how valid moves are determined, and `apply_action` to see how a chosen move mutates state. The private helpers (`_pay_for_card`, `_check_nobles`, `_check_win`) are short and follow directly.

5. **`env.py`** — the bridge between the game and the AI. Read `_encode_state` to see how `GameState` is flattened into a number vector, then `SplendorEnv.step` to see how an action index flows through the engine and produces a reward.

## Understanding the Gymnasium API

Gymnasium defines a standard interface that RL libraries expect. `SplendorEnv` implements three methods:

- **`reset(seed)`** — starts a new episode. Returns `(obs, info)` where `obs` is the first observation and `info` contains `legal_actions`. Called once at the beginning of every game.

- **`step(action)`** — advances the game by one move. Takes an integer action index, returns `(obs, reward, terminated, truncated, info)`. `terminated` is `True` when the game ends naturally (someone wins); `truncated` is always `False` here since we have no step limit.

- **`legal_action_mask()`** — not part of the core Gymnasium spec but a common extension. Returns a boolean array of length 45 that the model uses to mask out illegal moves before sampling, so the policy never needs to learn that illegal moves are bad.

The data flow for one training step looks like this:

```
env.reset()
    → obs (184,)
    → model samples action using obs + mask
env.step(action)
    → new obs, reward, done
    → repeat until done
```

The key design choice is that `obs` is always from the *current* player's point of view (player 0's slot is always the active player), so a single model can play as any seat without needing to know which seat it occupies.
