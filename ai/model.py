import torch
import torch.nn as nn
import torch.nn.functional as F

from splendor.env import OBS_SIZE
from splendor.actions import NUM_ACTIONS


class SplendorNet(nn.Module):
    """Actor-Critic network for Splendor."""

    def __init__(self, hidden: int = 256):
        super().__init__()
        self.shared = nn.Sequential(
            nn.Linear(OBS_SIZE, hidden),
            nn.ReLU(),
            nn.Linear(hidden, hidden),
            nn.ReLU(),
        )
        self.policy_head = nn.Linear(hidden, NUM_ACTIONS)
        self.value_head = nn.Linear(hidden, 1)

    def forward(self, obs: torch.Tensor, action_mask: torch.Tensor | None = None):
        """
        obs:         (batch, OBS_SIZE)
        action_mask: (batch, NUM_ACTIONS) bool — True = legal

        Returns:
            log_probs: (batch, NUM_ACTIONS)
            value:     (batch,)
        """
        x = self.shared(obs)
        logits = self.policy_head(x)

        if action_mask is not None:
            # mask illegal actions with a large negative value before softmax
            logits = logits.masked_fill(~action_mask, -1e9)

        log_probs = F.log_softmax(logits, dim=-1)
        value = self.value_head(x).squeeze(-1)
        return log_probs, value

    def act(self, obs: torch.Tensor, action_mask: torch.Tensor | None = None) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """Sample an action. Returns (action, log_prob, value)."""
        log_probs, value = self.forward(obs, action_mask)
        probs = log_probs.exp()
        action = torch.multinomial(probs, num_samples=1).squeeze(-1)
        return action, log_probs.gather(-1, action.unsqueeze(-1)).squeeze(-1), value
