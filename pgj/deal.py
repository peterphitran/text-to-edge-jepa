"""DEAL (Hao et al., IJCAI 2020), reimplemented from the paper: one encoder for text and one learned vector per existing node.

Both are trained together to score connected pairs above random ones, with extra losses that pull the two sides together.
"""

from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from pgj.common import DEVICE, DIM, on_device, standardize, to_numpy
from pgj.data import Split
from pgj.training import WEIGHT_DECAY, optimizer_step

HIDDEN = 256
DROPOUT = 0.2
NEGATIVES_PER_EDGE = 3
VECTOR_STD = 0.1  # spread of the learned vectors at the start
INITIAL_SCALE = 6.0  # learned factor on the cosine of a pair
FINAL_LR_SHARE = 0.05  # the learning rate decays to this share of its start
CROSS_WEIGHT = 0.5  # text side of one node against the edge side of the other
SAME_NODE_WEIGHT = 0.2  # text side against the edge side of the same node


def train_deal(text: np.ndarray, split: Split, epochs: int, lr: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Text-side vectors for all nodes, and edge-side vectors for existing nodes with edges (zero for all others)."""
    torch.manual_seed(seed)
    rng, n_obs = np.random.default_rng(seed), len(split.obs)
    x = standardize(text, split.obs)
    x_obs = x[on_device(split.obs)]
    encoder = nn.Sequential(nn.Linear(x.shape[1], HIDDEN), nn.ELU(), nn.Dropout(DROPOUT), nn.Linear(HIDDEN, DIM)).to(
        DEVICE
    )
    vectors = nn.Embedding(n_obs, DIM).to(DEVICE)
    nn.init.normal_(vectors.weight, std=VECTOR_STD)
    scale, bias = (nn.Parameter(torch.tensor(v, device=DEVICE)) for v in (INITIAL_SCALE, 0.0))
    opt = torch.optim.AdamW(
        [*encoder.parameters(), *vectors.parameters(), scale, bias], lr=lr, weight_decay=WEIGHT_DECAY
    )
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs, eta_min=lr * FINAL_LR_SHARE)
    u, v = on_device(split.position[split.edges].T)
    connected = on_device(split.connected)

    def pair_loss(a: torch.Tensor, b: torch.Tensor, neg_u: torch.Tensor, neg_v: torch.Tensor) -> torch.Tensor:
        real, fake = ((a[i] * b[j]).sum(1) * scale + bias for i, j in ((u, v), (neg_u, neg_v)))
        return F.softplus(-real).mean() + F.softplus(fake).mean()

    for _ in range(epochs):
        neg_u, neg_v = (on_device(rng.integers(0, n_obs, size=len(u) * NEGATIVES_PER_EDGE)) for _ in range(2))
        by_text, by_edges = F.normalize(encoder(x_obs), dim=1), F.normalize(vectors.weight, dim=1)
        loss = (
            pair_loss(by_edges, by_edges, neg_u, neg_v)
            + pair_loss(by_text, by_text, neg_u, neg_v)
            + CROSS_WEIGHT * (pair_loss(by_edges, by_text, neg_u, neg_v) + pair_loss(by_text, by_edges, neg_u, neg_v))
            + SAME_NODE_WEIGHT * (1 - (by_edges[connected] * by_text[connected]).sum(1)).mean()
        )
        optimizer_step(opt, loss)
        schedule.step()

    encoder.eval()
    edge_side = np.zeros((split.n, DIM))
    with torch.no_grad():
        edge_side[split.obs[split.connected]] = to_numpy(F.normalize(vectors.weight, dim=1)[connected])
        return to_numpy(F.normalize(encoder(x), dim=1)), edge_side
