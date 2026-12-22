"""DEAL (Hao et al., IJCAI 2020) baseline, as first written on branch exp/heart-hard-neg-and-deal.

Jointly trains an attribute encoder H_a (2-layer ELU MLP on standardized text) and a structure
encoder H_s (an embedding table over observed nodes) with DEAL's ranking losses on (Z_s, Z_s) and
(Z_a, Z_a), loose alignment (Z_s, Z_a) across linked pairs, and tight alignment on observed nodes.
Trained only on G_obs, with random negative edges.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pgj.baselines import _chunked_neg_dot  # noqa: E402


def _device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def train_deal_encoders(
    text_emb: np.ndarray,
    obs_nodes: np.ndarray,
    obs_edges: np.ndarray,
    hidden_dim: int = 256,
    out_dim: int = 128,
    epochs: int = 200,
    lr: float = 3e-3,
    neg_ratio: int = 3,
    seed: int = 0,
) -> tuple[np.ndarray, np.ndarray]:
    """Return (attribute embeddings for all nodes, structure embeddings; zero off V_obs and for isolated nodes)."""
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    dev = _device()

    n_all = len(text_emb)
    n_obs = len(obs_nodes)
    node_to_local = np.full(n_all, -1, dtype=np.int64)
    node_to_local[obs_nodes] = np.arange(n_obs, dtype=np.int64)

    mu = text_emb[obs_nodes].mean(axis=0, keepdims=True)
    sd = text_emb[obs_nodes].std(axis=0, keepdims=True) + 1e-6
    x_all = torch.tensor((text_emb - mu) / sd, dtype=torch.float32, device=dev)
    x_obs = x_all[torch.tensor(obs_nodes, dtype=torch.long, device=dev)]

    h_a = nn.Sequential(nn.Linear(x_all.shape[1], hidden_dim), nn.ELU(), nn.Dropout(0.2), nn.Linear(hidden_dim, out_dim)).to(dev)
    h_s = nn.Embedding(n_obs, out_dim).to(dev)
    nn.init.normal_(h_s.weight, std=0.1)
    gamma = nn.Parameter(torch.tensor(6.0, device=dev))
    bias = nn.Parameter(torch.tensor(0.0, device=dev))
    opt = torch.optim.AdamW(list(h_a.parameters()) + list(h_s.parameters()) + [gamma, bias], lr=lr, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs, eta_min=lr * 0.05)

    u_loc = node_to_local[obs_edges[:, 0]]
    v_loc = node_to_local[obs_edges[:, 1]]
    u_pos = torch.tensor(u_loc, dtype=torch.long, device=dev)
    v_pos = torch.tensor(v_loc, dtype=torch.long, device=dev)
    n_e = len(obs_edges)
    obs_deg_loc = np.bincount(np.concatenate([u_loc, v_loc]), minlength=n_obs)
    non_iso_t = torch.tensor(np.where(obs_deg_loc > 0)[0], dtype=torch.long, device=dev)

    def pair_loss(z1: torch.Tensor, z2: torch.Tensor, nu: torch.Tensor, nv: torch.Tensor) -> torch.Tensor:
        pos_s = (z1[u_pos] * z2[v_pos]).sum(dim=-1) * gamma + bias
        neg_s = (z1[nu] * z2[nv]).sum(dim=-1) * gamma + bias
        return F.binary_cross_entropy_with_logits(pos_s, torch.ones_like(pos_s)) + F.binary_cross_entropy_with_logits(neg_s, torch.zeros_like(neg_s))

    h_a.train()
    for _ in range(epochs):
        nu = torch.tensor(rng.integers(0, n_obs, size=n_e * neg_ratio), dtype=torch.long, device=dev)
        nv = torch.tensor(rng.integers(0, n_obs, size=n_e * neg_ratio), dtype=torch.long, device=dev)
        za = F.normalize(h_a(x_obs), dim=-1)
        zs = F.normalize(h_s.weight, dim=-1)
        loss = (
            pair_loss(zs, zs, nu, nv)
            + pair_loss(za, za, nu, nv)
            + 0.5 * (pair_loss(zs, za, nu, nv) + pair_loss(za, zs, nu, nv))
            + 0.2 * (1.0 - (zs[non_iso_t] * za[non_iso_t]).sum(dim=-1)).mean()
        )
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()

    h_a.eval()
    with torch.no_grad():
        z_attr = F.normalize(h_a(x_all), dim=-1).cpu().numpy().astype(np.float64)
        zs_obs = F.normalize(h_s.weight, dim=-1).cpu().numpy().astype(np.float64)
    zs_obs[obs_deg_loc == 0] = 0.0
    z_struct = np.zeros((n_all, out_dim), dtype=np.float64)
    z_struct[obs_nodes] = zs_obs
    return z_attr, z_struct


def score_deal_new_old(
    z_attr: np.ndarray, z_struct: np.ndarray, pos_edges: np.ndarray, neg_targets: np.ndarray, alpha_struct: float = 1.0
) -> tuple[np.ndarray, np.ndarray]:
    """DEAL's own score for (existing u, new v): <a_v, alpha * s_u + (1 - alpha) * a_u>."""
    q_v = z_attr[pos_edges[:, 1]]
    target = alpha_struct * z_struct + (1.0 - alpha_struct) * z_attr
    return np.sum(q_v * target[pos_edges[:, 0]], axis=1), _chunked_neg_dot(q_v, target, neg_targets)
