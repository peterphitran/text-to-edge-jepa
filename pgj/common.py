"""Small helpers shared by every model."""

from __future__ import annotations

import numpy as np
import torch

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
DIM = 128  # size of every embedding


def on_device(a: np.ndarray) -> torch.Tensor:
    return torch.as_tensor(a, device=DEVICE)


def to_numpy(z: torch.Tensor) -> np.ndarray:
    return z.cpu().numpy().astype(np.float64)


def unit(z: np.ndarray) -> np.ndarray:
    """Scale every row to length 1."""
    return z / (np.linalg.norm(z, axis=1, keepdims=True) + 1e-12)


def standardize(text: np.ndarray, obs: np.ndarray) -> torch.Tensor:
    """Zero mean and unit spread per feature, measured on existing nodes only, in the precision of `text`."""
    return torch.tensor((text - text[obs].mean(0)) / (text[obs].std(0) + 1e-6), dtype=torch.float32, device=DEVICE)
