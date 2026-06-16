# splendor-ai

PyTorch actor-critic model and self-play training loop for Splendor.

## Package layout

```
ai/
├── model.py   # SplendorNet — shared trunk + policy head + value head
├── agent.py   # SplendorAgent — wraps model for inference + checkpoint I/O
└── train.py   # Self-play REINFORCE training loop (entry point)
```

## Model

`SplendorNet` is a fully-connected actor-critic:

```
obs (146,) → Linear(256) → ReLU → Linear(256) → ReLU
                                                  ├─ policy head → logits (45,) → log_softmax
                                                  └─ value head  → scalar
```

Illegal actions are masked out (filled with `-1e9`) before the softmax, so the policy only samples legal moves.

## Training

Self-play REINFORCE: both "players" use the same network weights. After each episode the policy is updated with discounted returns, normalized per episode, with gradient clipping at 1.0.

```bash
uv run splendor-train [options]

Options:
  --episodes INT       Number of training episodes (default: 5000)
  --lr FLOAT           Adam learning rate (default: 3e-4)
  --gamma FLOAT        Discount factor (default: 0.99)
  --save-every INT     Checkpoint interval in episodes (default: 500)
  --checkpoint-dir DIR Output directory for checkpoints (default: checkpoints/)
```

## Inference

```python
from ai.agent import SplendorAgent
from splendor.env import SplendorEnv

agent = SplendorAgent.load("checkpoints/model_final.pt", deterministic=True)
env = SplendorEnv()
obs, info = env.reset()

while True:
    mask = env.legal_action_mask()
    action = agent.select_action(obs, legal_mask=mask)
    obs, reward, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        break
```

## Next steps

- Replace REINFORCE with PPO for more stable training
- Add MCTS rollouts on top of the value head
- Curriculum: start with 2 players, scale to 4
- ELO tracking against checkpointed opponents
