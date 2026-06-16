from __future__ import annotations
import numpy as np
import torch

from .model import SplendorNet
from splendor.actions import NUM_ACTIONS


class SplendorAgent:
    def __init__(self, model: SplendorNet, device: str = "cpu", deterministic: bool = False):
        self.model = model
        self.device = torch.device(device)
        self.model.to(self.device)
        self.deterministic = deterministic

    @torch.no_grad()
    def select_action(
        self,
        obs: np.ndarray,
        legal_mask: np.ndarray | None = None,
    ) -> int:
        obs_t = torch.tensor(obs, dtype=torch.float32, device=self.device).unsqueeze(0)
        mask_t = None
        if legal_mask is not None:
            mask_t = torch.tensor(legal_mask, dtype=torch.bool, device=self.device).unsqueeze(0)

        if self.deterministic:
            log_probs, _ = self.model(obs_t, mask_t)
            return log_probs.argmax(dim=-1).item()
        else:
            action, _, _ = self.model.act(obs_t, mask_t)
            return action.item()

    def save(self, path: str):
        torch.save(self.model.state_dict(), path)

    @classmethod
    def load(cls, path: str, device: str = "cpu", **kwargs) -> "SplendorAgent":
        model = SplendorNet()
        model.load_state_dict(torch.load(path, map_location=device))
        return cls(model, device=device, **kwargs)
