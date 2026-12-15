"""Structural JEPA encoders trained purely on graph topology G_obs (zero text access)."""

from __future__ import annotations

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import eigsh
import torch
import torch.nn as nn
import torch.nn.functional as F


def _build_obs_adj(num_nodes: int, obs_edges: np.ndarray) -> sp.csr_matrix:
    row = np.concatenate([obs_edges[:, 0], obs_edges[:, 1]])
    col = np.concatenate([obs_edges[:, 1], obs_edges[:, 0]])
    data = np.ones(len(row), dtype=np.float64)
    return sp.csr_matrix((data, (row, col)), shape=(num_nodes, num_nodes))


def compute_spectral_struct_jepa(
    num_nodes: int,
    obs_edges: np.ndarray,
    obs_nodes: np.ndarray,
    dim: int = 64,
    tau: float | None = None,
    ppr_alpha: float = 0.85,
    mode: str = "ppr",
    signed: bool = False,
) -> tuple[np.ndarray, np.ndarray]:
    """Exact population optimum of a whitened good-view Structural JEPA on G_obs.

    Uses regularized normalized adjacency A_tau = (D + tau I)^{-1/2} A (D + tau I)^{-1/2}
    so small disconnected components do not hijack the top-k spectrum.

    Args:
        mode: "adj" (1-hop edge views) or "ppr" (multi-hop random-walk views).
        signed: if True, selects top-k eigenvalues by magnitude (handles heterophily).

    Returns:
        emb: [num_nodes, dim] float64 structural embeddings (0 on val/test nodes)
        eigvals: [dim] float64 transformed kernel eigenvalues
    """
    n_obs = len(obs_nodes)
    node_to_local = np.full(num_nodes, -1, dtype=np.int64)
    node_to_local[obs_nodes] = np.arange(n_obs, dtype=np.int64)

    u_loc = node_to_local[obs_edges[:, 0]]
    v_loc = node_to_local[obs_edges[:, 1]]
    row = np.concatenate([u_loc, v_loc])
    col = np.concatenate([v_loc, u_loc])
    adj = sp.csr_matrix((np.ones(len(row), dtype=np.float64), (row, col)), shape=(n_obs, n_obs))

    deg = np.asarray(adj.sum(axis=1)).reshape(-1)
    mean_deg = float(np.mean(deg[deg > 0])) if np.any(deg > 0) else 1.0
    reg_tau = mean_deg if tau is None else float(tau)

    d_inv_sqrt = 1.0 / np.sqrt(deg + reg_tau + 1e-12)
    d_mat = sp.diags(d_inv_sqrt)
    a_norm = d_mat @ adj @ d_mat

    k = min(dim, n_obs - 2)
    which = "LM" if signed else "LA"
    eigvals, eigvecs = eigsh(a_norm, k=k, which=which, tol=1e-4, maxiter=5000)

    order = np.argsort(np.abs(eigvals) if signed else eigvals)[::-1]
    eigvals = eigvals[order]
    eigvecs = eigvecs[:, order]

    if mode == "ppr":
        # K_PPR = (1 - alpha) sum_{l>=1} alpha^{l-1} A_norm^l
        denom = np.clip(1.0 - ppr_alpha * eigvals, 1e-3, None)
        k_eigvals = (1.0 - ppr_alpha) * eigvals / denom
    elif mode == "adj":
        k_eigvals = eigvals.copy()
    else:
        raise ValueError(f"Unknown spectral mode: {mode}")

    # Degree-corrected spectral coordinates (population whitened JEPA optimum)
    coords = eigvecs * np.sqrt(n_obs)
    # Weight slightly by |lambda|^{1/2} for standard inner product geometry
    weights = np.sqrt(np.maximum(np.abs(k_eigvals), 1e-8))
    weighted = coords * weights[None, :]

    emb = np.zeros((num_nodes, k), dtype=np.float64)
    emb[obs_nodes] = weighted
    return emb, k_eigvals


def sigreg_loss(z: torch.Tensor, num_slices: int = 256, num_knots: int = 17) -> torch.Tensor:
    """LeJEPA SIGReg: Epps-Pulley characteristic-function test pushing z -> N(0, I_d).

    Multiplied by batch size B (the asymptotic Epps-Pulley test statistic) so the
    anti-collapse force stays properly scaled relative to MSE invariance loss.
    """
    b, d = z.shape
    device = z.device
    dirs = torch.randn(d, num_slices, device=device)
    dirs = F.normalize(dirs, dim=0)
    proj = z @ dirs  # [B, M]

    t = torch.linspace(-5.0, 5.0, num_knots, device=device)
    dt = float(t[1] - t[0])
    w = torch.exp(-0.5 * t * t) * dt
    target_cf = torch.exp(-0.5 * t * t)

    angles = proj.unsqueeze(-1) * t.view(1, 1, -1)  # [B, M, T]
    cos_mean = torch.cos(angles).mean(dim=0)
    sin_mean = torch.sin(angles).mean(dim=0)

    diff_sq = (cos_mean - target_cf.unsqueeze(0)).pow(2) + sin_mean.pow(2)
    return float(b) * (diff_sq * w.unsqueeze(0)).sum(dim=-1).mean()


def _sample_ppr_walk_pairs(
    adj: sp.csr_matrix,
    num_pairs: int,
    ppr_alpha: float,
    max_steps: int,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray]:
    """Sample good structural view pairs (u, v) from a geometric-length PPR random walk."""
    indptr = adj.indptr
    indices = adj.indices
    deg = np.diff(indptr)
    valid = np.where(deg > 0)[0]
    if len(valid) == 0:
        return np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64)

    # Start proportional to degree (stationary distribution p(u))
    probs = deg[valid] / deg[valid].sum()
    u = rng.choice(valid, size=num_pairs, p=probs)
    cur = u.copy()
    # Geometric walk length with continuation prob ppr_alpha, clipped at max_steps
    steps = np.minimum(rng.geometric(p=1.0 - ppr_alpha, size=num_pairs), max_steps)
    for step in range(1, max_steps + 1):
        active = steps >= step
        if not np.any(active):
            break
        idx = cur[active]
        starts = indptr[idx]
        d = deg[idx]
        offsets = (rng.random(len(idx)) * d).astype(np.int64)
        cur[active] = indices[starts + offsets]
    return u, cur


def train_sigreg_struct_jepa(
    num_nodes: int,
    obs_edges: np.ndarray,
    obs_nodes: np.ndarray,
    dim: int = 128,
    ppr_alpha: float = 0.85,
    max_steps: int = 8,
    epochs: int = 120,
    batch_size: int = 2048,
    sigreg_weight: float = 0.15,
    lr: float = 3e-2,
    seed: int = 0,
    device: str | None = None,
) -> np.ndarray:
    """Train a stochastic Good-View Structural JEPA with LeJEPA's SIGReg (zero negatives).

    Positive pairs (u, v) are distinct nodes sampled from geometric PPR walks on G_obs.
    Anti-collapse uses Epps-Pulley SIGReg pushing embeddings toward N(0, I_dim).
    """
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    dev = torch.device(device or ("mps" if torch.backends.mps.is_available() else "cpu"))

    n_obs = len(obs_nodes)
    node_to_local = np.full(num_nodes, -1, dtype=np.int64)
    node_to_local[obs_nodes] = np.arange(n_obs, dtype=np.int64)

    u_loc = node_to_local[obs_edges[:, 0]]
    v_loc = node_to_local[obs_edges[:, 1]]
    row = np.concatenate([u_loc, v_loc])
    col = np.concatenate([v_loc, u_loc])
    adj = sp.csr_matrix((np.ones(len(row), dtype=np.float32), (row, col)), shape=(n_obs, n_obs))
    deg = np.asarray(adj.sum(axis=1)).reshape(-1)
    non_iso = np.where(deg > 0)[0]

    raw_emb = nn.Embedding(n_obs, dim).to(dev)
    nn.init.normal_(raw_emb.weight, std=1.0)
    opt = torch.optim.Adam(raw_emb.parameters(), lr=lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs, eta_min=lr * 0.05)

    # Scale steps per epoch with edge count so large graphs (e.g. 41k-node BookHis) get full coverage
    steps_per_epoch = max(8, min(256, (len(obs_edges) * 4) // batch_size + 1))
    pairs_per_epoch = steps_per_epoch * batch_size

    for _ in range(epochs):
        u_np, v_np = _sample_ppr_walk_pairs(
            adj, pairs_per_epoch, ppr_alpha=ppr_alpha, max_steps=max_steps, rng=rng
        )
        u_t = torch.tensor(u_np, dtype=torch.long, device=dev)
        v_t = torch.tensor(v_np, dtype=torch.long, device=dev)

        for s in range(0, pairs_per_epoch, batch_size):
            bu = u_t[s : s + batch_size]
            bv = v_t[s : s + batch_size]
            zu = raw_emb(bu)
            zv = raw_emb(bv)

            inv_loss = F.mse_loss(zu, zv)
            reg_loss = 0.5 * (sigreg_loss(zu) + sigreg_loss(zv))
            loss = (1.0 - sigreg_weight) * inv_loss + sigreg_weight * reg_loss

            opt.zero_grad()
            loss.backward()
            opt.step()
        sched.step()

    with torch.no_grad():
        z_final = raw_emb.weight.detach().cpu().numpy().astype(np.float64)
        # Zero out isolated nodes (never sampled during walks)
        iso_mask = deg == 0
        z_final[iso_mask] = 0.0
        # 1-step regularized message passing smooths sampling noise on low-degree nodes
        mean_deg = float(np.mean(deg[non_iso])) if len(non_iso) > 0 else 1.0
        d_inv = 1.0 / (deg + mean_deg + 1e-12)
        z_smooth = 0.5 * z_final + 0.5 * (sp.diags(d_inv) @ adj @ z_final)
        z_smooth[iso_mask] = 0.0

    emb = np.zeros((num_nodes, dim), dtype=np.float64)
    emb[obs_nodes] = z_smooth
    return emb


def train_bilevel_sigreg_predictor_jepa(
    num_nodes: int,
    obs_edges: np.ndarray,
    obs_nodes: np.ndarray,
    dim: int = 64,
    epochs: int = 200,
    batch_size: int = 4096,
    sigreg_weight: float = 2.0,
    lr: float = 4e-2,
    seed: int = 0,
    device: str | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Stochastic Good-View Structural JEPA with differentiable bilevel predictor P*(Z) (Theorem 3).

    Recovers both positive (homophilic) and negative (heterophilic) graphon link modes
    with zero negative edge sampling and zero P=0 saddle point.
    """
    torch.manual_seed(seed)
    dev = torch.device(device or ("mps" if torch.backends.mps.is_available() else "cpu"))

    n_obs = len(obs_nodes)
    node_to_local = np.full(num_nodes, -1, dtype=np.int64)
    node_to_local[obs_nodes] = np.arange(n_obs, dtype=np.int64)

    u_loc = node_to_local[obs_edges[:, 0]]
    v_loc = node_to_local[obs_edges[:, 1]]
    src_np = np.concatenate([u_loc, v_loc])
    dst_np = np.concatenate([v_loc, u_loc])
    deg = np.bincount(src_np, minlength=n_obs)

    src = torch.tensor(src_np, dtype=torch.long, device=dev)
    dst = torch.tensor(dst_np, dtype=torch.long, device=dev)

    raw_emb = nn.Embedding(n_obs, dim).to(dev)
    nn.init.normal_(raw_emb.weight, std=1.0)
    opt = torch.optim.Adam(raw_emb.parameters(), lr=lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs, eta_min=lr * 0.05)

    n_dir = len(src_np)
    bs = min(batch_size, n_dir)
    steps = max(4, min(64, n_dir // bs + 1))
    eye_d = torch.eye(dim, device=dev)

    for _ in range(epochs):
        for _ in range(steps):
            idx = torch.randint(0, n_dir, (bs,), device=dev)
            zu = raw_emb(src[idx])
            zv = raw_emb(dst[idx])

            cov_u = (zu.T @ zu) / bs + 0.05 * eye_d
            cross = (zv.T @ zu) / bs
            # MPS fallback to CPU for small dim x dim linear solve if needed
            if dev.type == "mps":
                p_star = torch.linalg.solve(cov_u.cpu(), cross.T.cpu()).T.to(dev)
            else:
                p_star = torch.linalg.solve(cov_u, cross.T).T

            inv = F.mse_loss(zu @ p_star.T, zv)
            reg = 0.5 * (sigreg_loss(zu, num_slices=128) + sigreg_loss(zv, num_slices=128)) / bs
            loss = inv + sigreg_weight * reg

            opt.zero_grad()
            loss.backward()
            opt.step()
        sched.step()

    with torch.no_grad():
        z_final = raw_emb.weight.detach().cpu().numpy().astype(np.float64)
        z_final[deg == 0] = 0.0
        # Fit final closed-form link operator P_S on normalized embeddings over all observed edges
        z_norm = z_final / (np.linalg.norm(z_final, axis=1, keepdims=True) + 1e-12)
        zu_all = z_norm[src_np]
        zv_all = z_norm[dst_np]
        a = (zu_all.T @ zu_all) / max(1, n_dir) + 0.05 * np.eye(dim)
        b = (zu_all.T @ zv_all) / max(1, n_dir)
        p_final = np.linalg.solve(a, b).T

    emb = np.zeros((num_nodes, dim), dtype=np.float64)
    emb[obs_nodes] = z_final
    return emb, p_final


def compute_anonymous_struct_features(adj: sp.csr_matrix, rw_steps: int = 8) -> np.ndarray:
    """Compute purely topological node features (log-degree + RWSE return probs)."""
    n = adj.shape[0]
    deg = np.asarray(adj.sum(axis=1)).reshape(-1)
    log_deg = np.log1p(deg)[:, None]
    d_inv = np.where(deg > 0, 1.0 / np.maximum(deg, 1e-12), 0.0)
    rw = sp.diags(d_inv) @ adj  # random-walk transition matrix

    # Exact diagonal of RW^k via sparse power for small/medium graphs (or Hutchinson)
    feats = [log_deg]
    cur = rw.copy()
    for step in range(1, rw_steps + 1):
        if step > 1:
            cur = cur @ rw
        diag = cur.diagonal()[:, None]
        feats.append(diag)
    x = np.concatenate(feats, axis=1).astype(np.float32)
    x = (x - x.mean(axis=0, keepdims=True)) / (x.std(axis=0, keepdims=True) + 1e-6)
    return x


def train_badview_struct_ssl(
    num_nodes: int,
    obs_edges: np.ndarray,
    obs_nodes: np.ndarray,
    dim: int = 64,
    epochs: int = 200,
    edge_drop: float = 0.3,
    feat_mask: float = 0.3,
    sigreg_weight: float = 0.25,
    lr: float = 5e-3,
    seed: int = 0,
) -> np.ndarray:
    """Bad-View Structural SSL control (two corruptions of the same node/graph pulled together).

    Uses identical SIGReg anti-collapse as Good-View Structural JEPA so the ONLY
    difference is good views (distinct linked nodes) vs. bad views (two corruptions of one node).
    """
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)

    n_obs = len(obs_nodes)
    node_to_local = np.full(num_nodes, -1, dtype=np.int64)
    node_to_local[obs_nodes] = np.arange(n_obs, dtype=np.int64)
    u_loc = node_to_local[obs_edges[:, 0]]
    v_loc = node_to_local[obs_edges[:, 1]]
    row = np.concatenate([u_loc, v_loc])
    col = np.concatenate([v_loc, u_loc])
    adj = sp.csr_matrix((np.ones(len(row), dtype=np.float32), (row, col)), shape=(n_obs, n_obs))

    # Give each node anonymous structural features (log-degree + RWSE) plus small id-free noise
    x_np = compute_anonymous_struct_features(adj, rw_steps=6)
    x_t = torch.tensor(x_np, dtype=torch.float32)

    class SimpleGCN(nn.Module):
        def __init__(self, in_dim: int, hid_dim: int, out_dim: int):
            super().__init__()
            self.lin1 = nn.Linear(in_dim, hid_dim)
            self.lin2 = nn.Linear(hid_dim, out_dim)

        def forward(self, x: torch.Tensor, a_sp: torch.Tensor) -> torch.Tensor:
            h = torch.sparse.mm(a_sp, x)
            h = F.gelu(self.lin1(h))
            h = torch.sparse.mm(a_sp, h)
            return self.lin2(h)

    def _norm_adj(keep_mask: np.ndarray) -> torch.Tensor:
        ku = u_loc[keep_mask]
        kv = v_loc[keep_mask]
        r = np.concatenate([ku, kv, np.arange(n_obs)])
        c = np.concatenate([kv, ku, np.arange(n_obs)])
        a = sp.csr_matrix((np.ones(len(r), dtype=np.float32), (r, c)), shape=(n_obs, n_obs))
        d = np.asarray(a.sum(axis=1)).reshape(-1)
        inv_s = 1.0 / np.sqrt(np.maximum(d, 1e-12))
        an = (sp.diags(inv_s) @ a @ sp.diags(inv_s)).tocoo()
        idx = torch.tensor(np.vstack([an.row, an.col]), dtype=torch.long)
        val = torch.tensor(an.data, dtype=torch.float32)
        return torch.sparse_coo_tensor(idx, val, (n_obs, n_obs)).coalesce()

    model = SimpleGCN(x_t.shape[1], 128, dim)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    a_full = _norm_adj(np.ones(len(u_loc), dtype=bool))

    for _ in range(epochs):
        m1 = rng.random(len(u_loc)) > edge_drop
        m2 = rng.random(len(u_loc)) > edge_drop
        a1 = _norm_adj(m1)
        a2 = _norm_adj(m2)
        x1 = x_t * (torch.rand_like(x_t) > feat_mask).float()
        x2 = x_t * (torch.rand_like(x_t) > feat_mask).float()

        z1 = model(x1, a1)
        z2 = model(x2, a2)
        # Bad view: pull two corruptions of the SAME node together
        inv_loss = F.mse_loss(z1, z2)
        reg_loss = 0.5 * (sigreg_loss(z1) + sigreg_loss(z2))
        loss = (1.0 - sigreg_weight) * inv_loss + sigreg_weight * reg_loss

        opt.zero_grad()
        loss.backward()
        opt.step()

    with torch.no_grad():
        z_final = model(x_t, a_full).numpy()

    emb = np.zeros((num_nodes, dim), dtype=np.float64)
    emb[obs_nodes] = z_final
    return emb
