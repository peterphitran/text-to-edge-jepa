"""Cold-start inductive link prediction baselines."""

from __future__ import annotations

import numpy as np
import scipy.sparse as sp
import torch
import torch.nn as nn
import torch.nn.functional as F

from .alignment import Whitener


def _chunked_neg_dot(q_vecs: np.ndarray, all_vecs: np.ndarray, neg_targets: np.ndarray, chunk: int = 256) -> np.ndarray:
    """Memory-safe dot product between q_vecs [E, d] and all_vecs[neg_targets] [E, K, d]."""
    e, k = neg_targets.shape
    out = np.empty((e, k), dtype=np.float64)
    for start in range(0, e, chunk):
        end = min(e, start + chunk)
        out[start:end] = np.einsum("ek,enk->en", q_vecs[start:end], all_vecs[neg_targets[start:end]])
    return out


def score_text_cosine(
    text_emb: np.ndarray,
    pos_edges: np.ndarray,
    neg_targets: np.ndarray,
    query_col: int,
    target_col: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Zero-shot raw cosine similarity of node text embeddings."""
    t = np.asarray(text_emb, dtype=np.float32)
    t = t / (np.linalg.norm(t, axis=1, keepdims=True) + 1e-12)
    q = pos_edges[:, query_col]
    p = pos_edges[:, target_col]
    pos_scores = np.sum(t[q] * t[p], axis=1).astype(np.float64)
    neg_scores = _chunked_neg_dot(t[q], t, neg_targets)
    return pos_scores, neg_scores


def score_text_whitened_cosine(
    text_emb: np.ndarray,
    obs_nodes: np.ndarray,
    pos_edges: np.ndarray,
    neg_targets: np.ndarray,
    query_col: int,
    target_col: int,
    reg: float = 0.05,
) -> tuple[np.ndarray, np.ndarray]:
    """Unsupervised centered + whitened text cosine (no graph edges used)."""
    w = Whitener.fit(text_emb[obs_nodes], reg=reg, whiten=True)
    t = w.apply(text_emb, l2_norm=True).astype(np.float32)
    q = pos_edges[:, query_col]
    p = pos_edges[:, target_col]
    pos_scores = np.sum(t[q] * t[p], axis=1).astype(np.float64)
    neg_scores = _chunked_neg_dot(t[q], t, neg_targets)
    return pos_scores, neg_scores


def score_text_knn_struct(
    struct_emb: np.ndarray,
    text_emb: np.ndarray,
    anchor_nodes: np.ndarray,
    pos_edges: np.ndarray,
    neg_targets: np.ndarray,
    query_col: int,
    target_col: int,
    is_new_old: bool,
    k_nn: int = 10,
    temp: float = 0.1,
) -> tuple[np.ndarray, np.ndarray]:
    """Cold-Brew style kNN structural imputation from text-space neighbors."""
    t = np.asarray(text_emb, dtype=np.float64)
    t = t / (np.linalg.norm(t, axis=1, keepdims=True) + 1e-12)
    s = np.asarray(struct_emb, dtype=np.float64)
    s = s / (np.linalg.norm(s, axis=1, keepdims=True) + 1e-12)

    t_anc = t[anchor_nodes]  # [M, d]
    s_anc = s[anchor_nodes]  # [M, k]
    k_use = min(k_nn, len(anchor_nodes))

    def _impute(node_ids: np.ndarray) -> np.ndarray:
        sim = t[node_ids] @ t_anc.T  # [B, M]
        top_idx = np.argpartition(-sim, kth=k_use - 1, axis=1)[:, :k_use]
        top_sim = np.take_along_axis(sim, top_idx, axis=1)
        weights = np.exp((top_sim - top_sim.max(axis=1, keepdims=True)) / temp)
        weights = weights / (weights.sum(axis=1, keepdims=True) + 1e-12)
        imp = np.einsum("bk,bkd->bd", weights, s_anc[top_idx])
        return imp / (np.linalg.norm(imp, axis=1, keepdims=True) + 1e-12)

    if is_new_old:
        v_q = pos_edges[:, query_col]
        u_p = pos_edges[:, target_col]
        imp_v = _impute(v_q)
        pos_scores = np.sum(imp_v * s[u_p], axis=1)
        neg_scores = np.einsum("ek,enk->en", imp_v, s[neg_targets])
        return pos_scores, neg_scores
    else:
        uniq = np.unique(np.concatenate([pos_edges.reshape(-1), neg_targets.reshape(-1)]))
        imp_all = np.zeros_like(s)
        imp_all[uniq] = _impute(uniq)
        v1 = pos_edges[:, query_col]
        v2 = pos_edges[:, target_col]
        pos_scores = np.sum(imp_all[v1] * imp_all[v2], axis=1)
        neg_scores = np.einsum("ek,enk->en", imp_all[v1], imp_all[neg_targets])
        return pos_scores, neg_scores


def train_and_score_supervised_mlp(
    text_emb: np.ndarray,
    obs_nodes: np.ndarray,
    obs_edges: np.ndarray,
    new_old_pos: np.ndarray,
    new_old_neg: np.ndarray,
    new_new_pos: np.ndarray,
    new_new_neg: np.ndarray,
    hidden_dim: int = 128,
    out_dim: int = 64,
    epochs: int = 150,
    lr: float = 3e-3,
    seed: int = 0,
) -> tuple[tuple[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray]]:
    """Supervised 2-layer MLP link predictor trained on E_obs with negative edge sampling."""
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)

    dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    # Standardize text strictly on obs_nodes
    mu = text_emb[obs_nodes].mean(axis=0, keepdims=True)
    sd = text_emb[obs_nodes].std(axis=0, keepdims=True) + 1e-6
    x_all = torch.tensor((text_emb - mu) / sd, dtype=torch.float32, device=dev)

    class LinkMLP(nn.Module):
        def __init__(self, in_d: int, hid_d: int, out_d: int):
            super().__init__()
            self.net = nn.Sequential(
                nn.Linear(in_d, hid_d),
                nn.GELU(),
                nn.Dropout(0.2),
                nn.Linear(hid_d, out_d),
            )

        def forward(self, x: torch.Tensor) -> torch.Tensor:
            return F.normalize(self.net(x), dim=-1)

    model = LinkMLP(x_all.shape[1], hidden_dim, out_dim).to(dev)
    temp = nn.Parameter(torch.tensor(5.0, device=dev))
    opt = torch.optim.AdamW(list(model.parameters()) + [temp], lr=lr, weight_decay=1e-4)

    u_pos = torch.tensor(obs_edges[:, 0], dtype=torch.long, device=dev)
    v_pos = torch.tensor(obs_edges[:, 1], dtype=torch.long, device=dev)
    n_e = len(obs_edges)

    model.train()
    for _ in range(epochs):
        neg_u = torch.tensor(rng.choice(obs_nodes, size=n_e * 3, replace=True), dtype=torch.long, device=dev)
        neg_v = torch.tensor(rng.choice(obs_nodes, size=n_e * 3, replace=True), dtype=torch.long, device=dev)

        z_full = model(x_all)
        pos_logits = (z_full[u_pos] * z_full[v_pos]).sum(dim=-1) * temp
        neg_logits = (z_full[neg_u] * z_full[neg_v]).sum(dim=-1) * temp

        loss = (
            F.binary_cross_entropy_with_logits(pos_logits, torch.ones_like(pos_logits))
            + F.binary_cross_entropy_with_logits(neg_logits, torch.zeros_like(neg_logits))
        )
        opt.zero_grad()
        loss.backward()
        opt.step()

    model.eval()
    with torch.no_grad():
        z_np = model(x_all).cpu().numpy()

    # New-to-Existing: query=col 1 (v_new), target=col 0 (u_obs)
    no_pos = np.sum(z_np[new_old_pos[:, 1]] * z_np[new_old_pos[:, 0]], axis=1)
    no_neg = np.einsum("ek,enk->en", z_np[new_old_pos[:, 1]], z_np[new_old_neg])

    # New-to-New: query=col 0, target=col 1
    if len(new_new_pos) > 0:
        nn_pos = np.sum(z_np[new_new_pos[:, 0]] * z_np[new_new_pos[:, 1]], axis=1)
        nn_neg = np.einsum("ek,enk->en", z_np[new_new_pos[:, 0]], z_np[new_new_neg])
    else:
        nn_pos, nn_neg = np.zeros(0), np.zeros((0, 0))

    return (no_pos, no_neg), (nn_pos, nn_neg)


def train_and_score_graphsage(
    text_emb: np.ndarray,
    obs_nodes: np.ndarray,
    obs_edges: np.ndarray,
    new_old_pos: np.ndarray,
    new_old_neg: np.ndarray,
    new_new_pos: np.ndarray,
    new_new_neg: np.ndarray,
    hidden_dim: int = 128,
    out_dim: int = 64,
    epochs: int = 150,
    lr: float = 3e-3,
    seed: int = 0,
) -> tuple[tuple[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray]]:
    """2-layer mean-aggregator GraphSAGE trained on G_obs with BCE + negative edges.

    Cold-start nodes have 0 edges so their neighbor aggregation is 0 (root self-branch only),
    matching standard inductive GraphSAGE deployment on unseen isolated nodes.
    """
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)

    n = len(text_emb)
    mu = text_emb[obs_nodes].mean(axis=0, keepdims=True)
    sd = text_emb[obs_nodes].std(axis=0, keepdims=True) + 1e-6
    x_all = torch.tensor((text_emb - mu) / sd, dtype=torch.float32)

    row = np.concatenate([obs_edges[:, 0], obs_edges[:, 1]])
    col = np.concatenate([obs_edges[:, 1], obs_edges[:, 0]])
    adj = sp.csr_matrix((np.ones(len(row), dtype=np.float32), (row, col)), shape=(n, n))
    deg = np.asarray(adj.sum(axis=1)).reshape(-1)
    d_inv = np.where(deg > 0, 1.0 / np.maximum(deg, 1e-12), 0.0)
    a_mean = (sp.diags(d_inv) @ adj).tocoo()
    a_sp = torch.sparse_coo_tensor(
        torch.tensor(np.vstack([a_mean.row, a_mean.col]), dtype=torch.long),
        torch.tensor(a_mean.data, dtype=torch.float32),
        (n, n),
    ).coalesce()

    class MeanSAGE(nn.Module):
        def __init__(self, in_d: int, hid_d: int, out_d: int):
            super().__init__()
            self.self1 = nn.Linear(in_d, hid_d)
            self.neigh1 = nn.Linear(in_d, hid_d, bias=False)
            self.self2 = nn.Linear(hid_d, out_d)
            self.neigh2 = nn.Linear(hid_d, out_d, bias=False)

        def forward(self, x: torch.Tensor, a: torch.Tensor) -> torch.Tensor:
            h = F.gelu(self.self1(x) + self.neigh1(torch.sparse.mm(a, x)))
            h = F.dropout(h, p=0.2, training=self.training)
            z = self.self2(h) + self.neigh2(torch.sparse.mm(a, h))
            return F.normalize(z, dim=-1)

    model = MeanSAGE(x_all.shape[1], hidden_dim, out_dim)
    temp = nn.Parameter(torch.tensor(5.0))
    opt = torch.optim.AdamW(list(model.parameters()) + [temp], lr=lr, weight_decay=1e-4)

    u_pos = torch.tensor(obs_edges[:, 0], dtype=torch.long)
    v_pos = torch.tensor(obs_edges[:, 1], dtype=torch.long)
    n_e = len(obs_edges)

    model.train()
    for _ in range(epochs):
        neg_u = torch.tensor(rng.choice(obs_nodes, size=n_e * 3, replace=True), dtype=torch.long)
        neg_v = torch.tensor(rng.choice(obs_nodes, size=n_e * 3, replace=True), dtype=torch.long)
        z_full = model(x_all, a_sp)
        pos_logits = (z_full[u_pos] * z_full[v_pos]).sum(dim=-1) * temp
        neg_logits = (z_full[neg_u] * z_full[neg_v]).sum(dim=-1) * temp
        loss = (
            F.binary_cross_entropy_with_logits(pos_logits, torch.ones_like(pos_logits))
            + F.binary_cross_entropy_with_logits(neg_logits, torch.zeros_like(neg_logits))
        )
        opt.zero_grad()
        loss.backward()
        opt.step()

    model.eval()
    with torch.no_grad():
        z_np = model(x_all, a_sp).numpy()

    no_pos = np.sum(z_np[new_old_pos[:, 1]] * z_np[new_old_pos[:, 0]], axis=1)
    no_neg = np.einsum("ek,enk->en", z_np[new_old_pos[:, 1]], z_np[new_old_neg])

    if len(new_new_pos) > 0:
        nn_pos = np.sum(z_np[new_new_pos[:, 0]] * z_np[new_new_pos[:, 1]], axis=1)
        nn_neg = np.einsum("ek,enk->en", z_np[new_new_pos[:, 0]], z_np[new_new_neg])
    else:
        nn_pos, nn_neg = np.zeros(0), np.zeros((0, 0))

    return (no_pos, no_neg), (nn_pos, nn_neg)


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
    """Faithful DEAL (Hao et al., IJCAI 2020) dual-encoder baseline.

    Jointly trains:
      - Attribute encoder H_a (2-layer ELU MLP on standardized text, no GCN)
      - Structure encoder H_s (lookup table over observed nodes, no GCN)
    using cosine generalized logistic ranking loss on (Z_s, Z_s), (Z_a, Z_a),
    Loose Alignment (Z_s, Z_a) across linked pairs, plus light Tight Alignment
    on observed nodes. Trained strictly on G_obs with negative edge sampling.
    """
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")

    n_all = len(text_emb)
    n_obs = len(obs_nodes)
    node_to_local = np.full(n_all, -1, dtype=np.int64)
    node_to_local[obs_nodes] = np.arange(n_obs, dtype=np.int64)

    mu = text_emb[obs_nodes].mean(axis=0, keepdims=True)
    sd = text_emb[obs_nodes].std(axis=0, keepdims=True) + 1e-6
    x_all = torch.tensor((text_emb - mu) / sd, dtype=torch.float32, device=dev)
    x_obs = x_all[torch.tensor(obs_nodes, dtype=torch.long, device=dev)]

    class AttrEncoder(nn.Module):
        def __init__(self, in_d: int, hid_d: int, out_d: int):
            super().__init__()
            self.net = nn.Sequential(
                nn.Linear(in_d, hid_d),
                nn.ELU(),
                nn.Dropout(0.2),
                nn.Linear(hid_d, out_d),
            )

        def forward(self, x: torch.Tensor) -> torch.Tensor:
            return F.normalize(self.net(x), dim=-1)

    h_a = AttrEncoder(x_all.shape[1], hidden_dim, out_dim).to(dev)
    h_s = nn.Embedding(n_obs, out_dim).to(dev)
    nn.init.normal_(h_s.weight, std=0.1)
    gamma = nn.Parameter(torch.tensor(6.0, device=dev))
    bias = nn.Parameter(torch.tensor(0.0, device=dev))

    opt = torch.optim.AdamW(
        list(h_a.parameters()) + list(h_s.parameters()) + [gamma, bias],
        lr=lr,
        weight_decay=1e-4,
    )
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs, eta_min=lr * 0.05)

    u_loc = node_to_local[obs_edges[:, 0]]
    v_loc = node_to_local[obs_edges[:, 1]]
    u_pos = torch.tensor(u_loc, dtype=torch.long, device=dev)
    v_pos = torch.tensor(v_loc, dtype=torch.long, device=dev)
    n_e = len(obs_edges)
    obs_deg_loc = np.bincount(np.concatenate([u_loc, v_loc]), minlength=n_obs)
    non_iso_t = torch.tensor(np.where(obs_deg_loc > 0)[0], dtype=torch.long, device=dev)

    def _pair_loss(z1: torch.Tensor, z2: torch.Tensor, nu: torch.Tensor, nv: torch.Tensor) -> torch.Tensor:
        pos_s = (z1[u_pos] * z2[v_pos]).sum(dim=-1) * gamma + bias
        neg_s = (z1[nu] * z2[nv]).sum(dim=-1) * gamma + bias
        return (
            F.binary_cross_entropy_with_logits(pos_s, torch.ones_like(pos_s))
            + F.binary_cross_entropy_with_logits(neg_s, torch.zeros_like(neg_s))
        )

    h_a.train()
    h_s.train()
    for _ in range(epochs):
        nu = torch.tensor(rng.integers(0, n_obs, size=n_e * neg_ratio), dtype=torch.long, device=dev)
        nv = torch.tensor(rng.integers(0, n_obs, size=n_e * neg_ratio), dtype=torch.long, device=dev)

        za = h_a(x_obs)
        zs = F.normalize(h_s.weight, dim=-1)

        loss_s = _pair_loss(zs, zs, nu, nv)
        loss_a = _pair_loss(za, za, nu, nv)
        loss_loose = 0.5 * (_pair_loss(zs, za, nu, nv) + _pair_loss(za, zs, nu, nv))
        loss_tight = (1.0 - (zs[non_iso_t] * za[non_iso_t]).sum(dim=-1)).mean()

        loss = loss_s + loss_a + loss_loose + 0.2 * loss_tight
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()

    h_a.eval()
    h_s.eval()
    with torch.no_grad():
        z_attr = h_a(x_all).cpu().numpy().astype(np.float64)
        zs_obs = F.normalize(h_s.weight, dim=-1).cpu().numpy().astype(np.float64)
        zs_obs[obs_deg_loc == 0] = 0.0
        z_struct = np.zeros((n_all, out_dim), dtype=np.float64)
        z_struct[obs_nodes] = zs_obs

    return z_attr, z_struct


def score_deal_new_old(
    z_attr: np.ndarray,
    z_struct: np.ndarray,
    pos_edges: np.ndarray,
    neg_targets: np.ndarray,
    alpha_struct: float = 1.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Score cold-start New-to-Existing links for DEAL."""
    u_pos = pos_edges[:, 0]
    v_q = pos_edges[:, 1]
    q_v = z_attr[v_q]
    target_emb = alpha_struct * z_struct + (1.0 - alpha_struct) * z_attr
    pos_scores = np.sum(q_v * target_emb[u_pos], axis=1)
    neg_scores = _chunked_neg_dot(q_v, target_emb, neg_targets)
    return pos_scores, neg_scores

