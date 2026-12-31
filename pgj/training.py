"""The training loop with early stopping, shared by the JEPAs and the small network."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import NamedTuple

import numpy as np
import torch
import torch.nn as nn

from pgj.common import DEVICE

BATCH = 2048
EMBED_BATCH = 8192  # nodes embedded at once when nothing is trained
WEIGHT_DECAY = 1e-4
DROPOUT = 0.1
CHECK_EVERY = 5  # epochs between validation checks
PATIENCE = 8  # stop after this many checks without a better score


class Fit(NamedTuple):
    """A trained network at its best validation check."""

    score: float
    embeddings: np.ndarray
    epoch: int
    net: nn.Module


def mlp(inputs: int, hidden: int, outputs: int) -> nn.Module:
    return nn.Sequential(nn.Linear(inputs, hidden), nn.GELU(), nn.Dropout(DROPOUT), nn.Linear(hidden, outputs)).to(
        DEVICE
    )


def embed_in_batches(net: nn.Module, x: torch.Tensor) -> torch.Tensor:
    return torch.cat([net(batch) for batch in x.split(EMBED_BATCH)])


def optimizer_step(opt: torch.optim.Optimizer, loss: torch.Tensor) -> None:
    opt.zero_grad()
    loss.backward()
    opt.step()


def fit(
    net: nn.Module,
    lr: float,
    epoch_losses: Callable[[], Iterable[torch.Tensor]],
    embed: Callable[[], np.ndarray],
    score: Callable[[np.ndarray], float],
    max_epochs: int,
) -> Fit:
    """Train `net` on the losses of each epoch, and keep the version whose embeddings score best on validation."""
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=WEIGHT_DECAY)
    best, best_state, checks_since_best = None, None, 0
    for epoch in range(1, max_epochs + 1):
        net.train()
        for loss in epoch_losses():
            optimizer_step(opt, loss)
        if epoch % CHECK_EVERY:
            continue
        net.eval()
        with torch.no_grad():
            embeddings = embed()
        current = score(embeddings)
        if best is None or current > best.score:
            best, checks_since_best = Fit(current, embeddings, epoch, net), 0
            best_state = {name: value.detach().clone() for name, value in net.state_dict().items()}
            continue
        checks_since_best += 1
        if checks_since_best == PATIENCE:
            break
    net.load_state_dict(best_state)
    net.eval()
    return best
