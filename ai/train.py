"""Self-play REINFORCE training for Splendor.

Runs two instances of the same network against each other, updating
on each finished episode via policy gradient with discounted returns.
Replace with a full PPO loop as complexity grows.
"""
from __future__ import annotations
import argparse
import os
import numpy as np
import torch

from ai.model import SplendorNet
from ai.agent import SplendorAgent
from splendor.env import SplendorEnv
from splendor.actions import NUM_ACTIONS


def collect_episode(env: SplendorEnv, agent: SplendorAgent):
    """Run one self-play episode. Returns (log_probs, rewards)."""
    obs, info = env.reset()
    log_probs_list: list[torch.Tensor] = []
    rewards_list: list[float] = []

    while True:
        mask = env.legal_action_mask()
        obs_t = torch.tensor(obs, dtype=torch.float32).unsqueeze(0)
        mask_t = torch.tensor(mask, dtype=torch.bool).unsqueeze(0)

        action_t, lp, _ = agent.model.act(obs_t, mask_t)
        action = action_t.item()

        log_probs_list.append(lp.squeeze())
        obs, reward, terminated, truncated, info = env.step(action)
        rewards_list.append(reward)

        if terminated or truncated:
            break

    return log_probs_list, rewards_list


def discounted_returns(rewards: list[float], gamma: float = 0.99) -> torch.Tensor:
    R = 0.0
    returns = []
    for r in reversed(rewards):
        R = r + gamma * R
        returns.insert(0, R)
    G = torch.tensor(returns, dtype=torch.float32)
    G = (G - G.mean()) / (G.std() + 1e-8)
    return G


def train(
    num_episodes: int = 5000,
    lr: float = 3e-4,
    gamma: float = 0.99,
    save_every: int = 500,
    checkpoint_dir: str = "checkpoints",
):
    os.makedirs(checkpoint_dir, exist_ok=True)
    if not torch.cuda.is_available():
        raise SystemExit("No GPU detected. Training requires CUDA.")
    device = "cuda"
    print(f"Training on {device}")

    model = SplendorNet()
    agent = SplendorAgent(model, device=device)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    env = SplendorEnv(num_players=2)

    for ep in range(1, num_episodes + 1):
        model.train()
        log_probs, rewards = collect_episode(env, agent)
        G = discounted_returns(rewards, gamma)

        policy_loss = torch.stack(
            [-lp * g for lp, g in zip(log_probs, G)]
        ).sum()

        optimizer.zero_grad()
        policy_loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        if ep % 100 == 0:
            win = rewards[-1] > 0
            print(f"Episode {ep:5d} | loss {policy_loss.item():.4f} | {'WIN' if win else 'LOSS'}")

        if ep % save_every == 0:
            path = os.path.join(checkpoint_dir, f"model_{ep}.pt")
            agent.save(path)
            print(f"  Saved checkpoint → {path}")

    agent.save(os.path.join(checkpoint_dir, "model_final.pt"))
    print("Training complete.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--episodes", type=int, default=5000)
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--gamma", type=float, default=0.99)
    parser.add_argument("--save-every", type=int, default=500)
    parser.add_argument("--checkpoint-dir", type=str, default="checkpoints")
    args = parser.parse_args()
    train(args.episodes, args.lr, args.gamma, args.save_every, args.checkpoint_dir)
