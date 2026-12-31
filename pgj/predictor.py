"""The small network: starts from a node's rotated text embedding and learns to land on a neighbor's edge embedding.

To practice for new nodes, a random 10% of the existing nodes are treated as new in every epoch: their edges are hidden from
the edge JEPA, and the network has to find their neighbors from text alone. Both JEPAs stay frozen.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from pgj.jepa import CHECK_EVERY, DEVICE, DIM, HIDDEN, PATIENCE, EdgeEncoder, unit

HIDE, STEPS, BATCH, MAX_EPOCHS = 0.1, 10, 2048, 400


class Predictor(nn.Module):
    def __init__(self) -> None:
        super().__init__()
        self.body = nn.Sequential(nn.Linear(DIM, HIDDEN), nn.GELU(), nn.Dropout(0.1))
        self.out = nn.Linear(HIDDEN, DIM)
        with torch.no_grad():
            self.out.weight.mul_(0.1)  # start close to the plain rotation
            self.out.bias.zero_()

    def forward(self, rotated_text: torch.Tensor) -> torch.Tensor:
        return rotated_text + self.out(self.body(rotated_text))


def train_predictor(
    rotated: np.ndarray, obs: np.ndarray, connected: np.ndarray, edge_net: EdgeEncoder, edge_mean: np.ndarray, score: Callable[[np.ndarray], float], seed: int
) -> tuple[float, np.ndarray, int]:
    """rotated: rotated text embeddings of all nodes. Returns the best validation score, the guesses for all nodes, and the epoch."""
    everything = torch.as_tensor(rotated, dtype=torch.float32, device=DEVICE)
    text, mean = everything[torch.as_tensor(obs, device=DEVICE)], torch.as_tensor(edge_mean, dtype=torch.float32, device=DEVICE)
    (row, col), nodes, all_obs = edge_net.index, torch.as_tensor(connected, device=DEVICE), torch.arange(len(obs), device=DEVICE)
    torch.manual_seed(seed)
    rng, net = np.random.default_rng(seed), Predictor().to(DEVICE)
    opt = torch.optim.AdamW(net.parameters(), lr=1e-3, weight_decay=1e-4)
    best, bad = (-1.0, None, 0), 0
    for epoch in range(1, MAX_EPOCHS + 1):
        net.train()
        hidden = torch.zeros(len(obs), dtype=torch.bool, device=DEVICE)
        hidden[nodes[torch.as_tensor(rng.choice(len(nodes), max(1, int(HIDE * len(nodes))), replace=False), device=DEVICE)]] = True
        keep = ~(hidden[row] | hidden[col])
        readable = torch.zeros_like(hidden)
        readable[row[keep]] = True  # nodes that still have an edge to read
        with torch.no_grad():
            target = (edge_net(all_obs, keep.float()) - mean) * readable[:, None]
        practice = (hidden[row] & readable[col]).nonzero()[:, 0]  # edges from a hidden node to a node that isn't
        for _ in range(STEPS if len(practice) else 0):
            pick = practice[torch.randint(0, len(practice), (BATCH,), device=DEVICE)]
            loss = F.mse_loss(net(text[row[pick]]), target[col[pick]])
            opt.zero_grad()
            loss.backward()
            opt.step()
        if epoch % CHECK_EVERY == 0:
            net.eval()
            with torch.no_grad():
                guess = unit(torch.cat([net(b) for b in everything.split(8192)]).cpu().numpy().astype(np.float64))
            m = score(guess)
            if m > best[0]:
                best, bad = (m, guess, epoch), 0
            else:
                bad += 1
                if bad >= PATIENCE:
                    break
    return best
