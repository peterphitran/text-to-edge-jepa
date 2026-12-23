"""SPARC-style baselines for the fifth review (Jacobs, Dayan and Shaham, arXiv 2411.01532).

SPARC trains a feed-forward network F: text -> R^k whose orthonormalized output minimizes the Rayleigh
quotient trace(Y^T L Y) of the observed graph's normalized Laplacian (with self-loops), so that F maps
node features to spectral coordinates; a new node is linked to the existing nodes nearest to it in that
space, F(x_new) against F(x_u). We train the same objective full-batch on the observed graph (SPARC uses
mini-batches; the full batch removes their sampling noise) with SPARC's widths (512, 256, k = 32), and
choose the stopping epoch on validation MRR. A variant replaces SPARC's self-loop normalization by the
regularized one of Spectral-PPR, whose leading modes are not component indicators of a fragmented G_obs.

A second scorer isolates the map instead of the encoder: \\method's Spectral-PPR embedding of the existing
node, with the new node's text mapped into it by an MLP fit to the anchors instead of the ridge-polar map.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import scipy.sparse as sp
import torch
import torch.nn as nn
import torch.nn.functional as F

DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def _mlp(d_in: int, d_out: int, hidden: tuple[int, ...]) -> nn.Module:
    layers, d = [], d_in
    for h in hidden:
        layers += [nn.Linear(d, h), nn.ReLU()]
        d = h
    layers.append(nn.Linear(d, d_out))
    return nn.Sequential(*layers)


def _norm_adj(obs_edges: np.ndarray, local: np.ndarray, n: int, regularized: bool) -> torch.Tensor:
    """SPARC's D^{-1/2} (A + I) D^{-1/2}, or (regularized) Spectral-PPR's (D + tau I)^{-1/2} A (D + tau I)^{-1/2}
    with tau the mean degree, on the non-isolated observed nodes, as a sparse tensor."""
    u, v = local[obs_edges[:, 0]], local[obs_edges[:, 1]]
    loops = np.arange(0 if regularized else n)
    row = np.concatenate([u, v, loops])
    col = np.concatenate([v, u, loops])
    a = sp.csr_matrix((np.ones(len(row)), (row, col)), shape=(n, n))
    a.data[:] = 1.0
    deg = np.asarray(a.sum(1)).ravel()
    dinv = 1.0 / np.sqrt(deg + (deg.mean() if regularized else 0.0))
    a = sp.diags(dinv) @ a @ sp.diags(dinv)
    a = a.tocoo()
    idx = torch.as_tensor(np.vstack([a.row, a.col]), dtype=torch.long)
    return torch.sparse_coo_tensor(idx, torch.as_tensor(a.data, dtype=torch.float32), (n, n)).coalesce().to(DEV)


def train_sparc(t_emb: np.ndarray, obs_nodes: np.ndarray, obs_deg: np.ndarray, obs_edges: np.ndarray,
                val_score: Callable[[np.ndarray], float], k: int = 32, hidden: tuple[int, ...] = (512, 256),
                lr: float = 1e-3, max_epochs: int = 3000, eval_every: int = 10, patience: int = 20, seed: int = 0,
                regularized: bool = False) -> dict:
    """Full-batch SPARC objective; returns the chosen embedding of every node, F(x) orthonormalized as on V_obs."""
    torch.manual_seed(seed)
    nodes = obs_nodes[obs_deg[obs_nodes] > 0]
    local = -np.ones(len(t_emb), dtype=np.int64)
    local[nodes] = np.arange(len(nodes))
    keep = (local[obs_edges[:, 0]] >= 0) & (local[obs_edges[:, 1]] >= 0)
    a = _norm_adj(obs_edges[keep], local, len(nodes), regularized)
    x_all = torch.as_tensor(t_emb, dtype=torch.float32, device=DEV)
    mu, sd = x_all[nodes].mean(0), x_all[nodes].std(0) + 1e-6
    x_all = (x_all - mu) / sd
    x = x_all[nodes]
    net = _mlp(x.shape[1], k, hidden).to(DEV)
    opt = torch.optim.Adam(net.parameters(), lr=lr, weight_decay=1e-5)  # SPARC's weight decay
    n = len(nodes)
    eye = torch.eye(k, device=DEV)

    def orth(y: torch.Tensor) -> torch.Tensor:  # Y (Y^T Y / n)^{-1/2} via Cholesky: Y^T Y / n = I on V_obs
        c = torch.linalg.cholesky(y.T @ y / n + 1e-6 * eye)
        return torch.linalg.solve_triangular(c, y.T, upper=False).T

    def embed() -> np.ndarray:
        with torch.no_grad():
            y = net(x)
            c = torch.linalg.cholesky(y.T @ y / n + 1e-6 * eye)
            z = torch.linalg.solve_triangular(c, net(x_all).T, upper=False).T
        return z.cpu().numpy().astype(np.float64)

    best, bad, curve = None, 0, []
    for epoch in range(1, max_epochs + 1):
        y = orth(net(x))
        loss = -torch.sum(y * torch.sparse.mm(a, y)) / n  # -trace(Y^T A_norm Y) / n = trace(Y^T L Y) / n - k
        opt.zero_grad()
        loss.backward()
        opt.step()
        if epoch % eval_every == 0:
            z = embed()
            v = val_score(z)
            curve.append({"epoch": epoch, "val_mrr": v, "loss": float(loss.detach())})
            if best is None or v > best[0]:
                best, bad = (v, epoch, z), 0
            else:
                bad += 1
                if bad >= patience:
                    break
    return {"val": best[0], "epoch": best[1], "z": best[2], "curve": curve, "max_epochs": max_epochs}


def distance_vectors(z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Vectors whose inner product <L[u], R[v]> = -||z_u - z_v||^2 / 2 + (a term constant within a query)."""
    sq = 0.5 * np.sum(z * z, axis=1, keepdims=True)
    return np.hstack([z, -sq]), np.hstack([z, np.ones_like(sq)])


def fit_mlp_map(s_op: np.ndarray, t_emb: np.ndarray, anchors: np.ndarray, val_score: Callable[[np.ndarray], float],
                hidden: tuple[int, ...] = (512,), lr: float = 1e-3, weight_decay: float = 1e-4, max_epochs: int = 3000,
                eval_every: int = 10, patience: int = 20, seed: int = 0) -> dict:
    """MLP from centered, normalized text to the aligned structural targets s_op on the anchors (cosine loss)."""
    torch.manual_seed(seed)
    t = np.asarray(t_emb, dtype=np.float64)
    t = t - t[anchors].mean(0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    x_all = torch.as_tensor(t, dtype=torch.float32, device=DEV)
    y = torch.as_tensor(s_op[anchors], dtype=torch.float32, device=DEV)
    y = F.normalize(y, dim=1)
    net = _mlp(x_all.shape[1], y.shape[1], hidden).to(DEV)
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=weight_decay)
    xa = x_all[torch.as_tensor(anchors, device=DEV)]

    def embed() -> np.ndarray:
        with torch.no_grad():
            return F.normalize(net(x_all), dim=1).cpu().numpy().astype(np.float64)

    best, bad = None, 0
    for epoch in range(1, max_epochs + 1):
        loss = 1.0 - F.cosine_similarity(net(xa), y, dim=1).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        if epoch % eval_every == 0:
            q = embed()
            v = val_score(q)
            if best is None or v > best[0]:
                best, bad = (v, epoch, q), 0
            else:
                bad += 1
                if bad >= patience:
                    break
    return {"val": best[0], "epoch": best[1], "q": best[2]}
