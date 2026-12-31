"""DEAL (Hao et al., IJCAI 2020), reimplemented from the paper: one encoder for text and one learned vector per existing node.

Both are trained together to score connected pairs above random ones, with extra losses that pull the two sides together.
"""

from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from pgj.jepa import DEVICE, DIM

HIDDEN, NEGATIVES_PER_EDGE = 256, 3


def train_deal(text: np.ndarray, obs: np.ndarray, edges: np.ndarray, epochs: int, lr: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Text-side vectors for all nodes, and edge-side vectors for existing nodes with edges (zero for all others)."""
    torch.manual_seed(seed)
    rng, n = np.random.default_rng(seed), len(obs)
    loc = np.full(len(text), -1, dtype=np.int64)
    loc[obs] = np.arange(n)
    x = torch.tensor((text - text[obs].mean(0)) / (text[obs].std(0) + 1e-6), dtype=torch.float32, device=DEVICE)
    x_obs = x[torch.as_tensor(obs, device=DEVICE)]
    encoder = nn.Sequential(nn.Linear(x.shape[1], HIDDEN), nn.ELU(), nn.Dropout(0.2), nn.Linear(HIDDEN, DIM)).to(DEVICE)
    table = nn.Embedding(n, DIM).to(DEVICE)
    nn.init.normal_(table.weight, std=0.1)
    gamma, bias = (nn.Parameter(torch.tensor(v, device=DEVICE)) for v in (6.0, 0.0))
    opt = torch.optim.AdamW([*encoder.parameters(), *table.parameters(), gamma, bias], lr=lr, weight_decay=1e-4)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs, eta_min=lr * 0.05)
    u, v = (torch.as_tensor(loc[edges[:, i]], device=DEVICE) for i in (0, 1))
    connected = torch.unique(torch.cat([u, v]))

    def pair_loss(a: torch.Tensor, b: torch.Tensor, nu: torch.Tensor, nv: torch.Tensor) -> torch.Tensor:
        real, fake = ((a[i] * b[j]).sum(1) * gamma + bias for i, j in ((u, v), (nu, nv)))
        return F.softplus(-real).mean() + F.softplus(fake).mean()

    for _ in range(epochs):
        nu, nv = (torch.as_tensor(rng.integers(0, n, size=len(edges) * NEGATIVES_PER_EDGE), device=DEVICE) for _ in range(2))
        za, zs = F.normalize(encoder(x_obs), dim=1), F.normalize(table.weight, dim=1)
        loss = (
            pair_loss(zs, zs, nu, nv)
            + pair_loss(za, za, nu, nv)
            + 0.5 * (pair_loss(zs, za, nu, nv) + pair_loss(za, zs, nu, nv))
            + 0.2 * (1 - (zs[connected] * za[connected]).sum(1)).mean()
        )
        opt.zero_grad()
        loss.backward()
        opt.step()
        schedule.step()

    encoder.eval()
    edge_side = np.zeros((len(text), DIM))
    with torch.no_grad():
        edge_side[obs[connected.cpu().numpy()]] = F.normalize(table.weight, dim=1)[connected].cpu().numpy()
        return F.normalize(encoder(x), dim=1).cpu().numpy().astype(np.float64), edge_side
