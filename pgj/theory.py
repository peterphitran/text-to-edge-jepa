"""Synthetic latent-position / SBM / graphon verification of Theorems 1, 2, and 3."""

from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from .struct_jepa import sigreg_loss


def procrustes_distance(v_a: np.ndarray, v_b: np.ndarray) -> tuple[float, np.ndarray]:
    """Compute min_{Q in O(k)} ||V_a - V_b Q^T||_F and optimal Q."""
    cross = v_a.T @ v_b
    u, _, vt = np.linalg.svd(cross, full_matrices=False)
    q = u @ vt
    dist = float(np.linalg.norm(v_a - v_b @ q.T, "fro"))
    return dist, q


def top_k_eigvecs(k_mat: np.ndarray, k: int, by_magnitude: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """Return top-k eigenvectors (excluding trivial stationary mode if algebraic and eig~1)."""
    vals, vecs = np.linalg.eigh(k_mat)
    if by_magnitude:
        order = np.argsort(np.abs(vals))[::-1]
    else:
        order = np.argsort(vals)[::-1]
    vals = vals[order]
    vecs = vecs[:, order]
    # Drop the single trivial stationary eigenvector (lambda ~ 1, constant sign)
    if np.isclose(vals[0], 1.0, atol=1e-5) and (np.all(vecs[:, 0] >= -1e-6) or np.all(vecs[:, 0] <= 1e-6)):
        vals = vals[1:]
        vecs = vecs[:, 1:]
    return vals[:k], vecs[:, :k]


def make_random_symmetric_kernel(m: int, rng: np.random.Generator, clustered: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """Generate a random symmetric positive-pair probability matrix Pi with marginal p."""
    if clustered:
        n_blocks = max(2, min(5, m // 4))
        blocks = rng.integers(0, n_blocks, size=m)
        raw = rng.uniform(0.01, 0.1, size=(m, m))
        for b in range(n_blocks):
            idx = np.where(blocks == b)[0]
            raw[np.ix_(idx, idx)] += rng.uniform(0.5, 2.0)
    else:
        raw = rng.exponential(scale=1.0, size=(m, m))
    raw = 0.5 * (raw + raw.T)
    pi = raw / raw.sum()
    p = pi.sum(axis=1)
    d_inv_sqrt = 1.0 / np.sqrt(p)
    k_mat = (d_inv_sqrt[:, None] * pi) * d_inv_sqrt[None, :]
    return pi, k_mat


def verify_theorem1_and_2a(num_worlds: int = 300, seed: int = 0) -> dict:
    """Verify Theorem 1 (Davis-Kahan kernel mismatch) and Theorem 2a (cold-start link error)
    across 300 random finite graphon worlds."""
    rng = np.random.default_rng(seed)
    t1_emp, t1_bound = [], []
    t2_emp, t2_bound = [], []
    t1_violations = 0
    t2_violations = 0

    for w in range(num_worlds):
        m = int(rng.integers(10, 40))
        k = int(rng.integers(2, min(6, m - 2)))
        clustered = (w % 2 == 0)

        pi_s, k_s = make_random_symmetric_kernel(m, rng, clustered=clustered)
        p_s = pi_s.sum(axis=1)

        # Build a second kernel with the SAME marginal p_s by Sinkhorn-free convex mix with an independent kernel
        indep = np.outer(p_s, p_s)
        # Or mix with a permuted kernel having same marginal via doubly-stochastic perturbation
        raw_noise = rng.exponential(1.0, size=(m, m))
        raw_noise = 0.5 * (raw_noise + raw_noise.T)
        # Match marginal to p_s via fast Sinkhorn (15 iters)
        r = raw_noise.copy()
        for _ in range(25):
            r = r * (p_s / (r.sum(axis=1) + 1e-12))[:, None]
            r = r * (p_s / (r.sum(axis=0) + 1e-12))[None, :]
        r = 0.5 * (r + r.T)
        r = r / r.sum()

        mix = float(10.0 ** rng.uniform(-3.5, -0.3))
        pi_t = (1.0 - mix) * pi_s + mix * r
        p_t = pi_t.sum(axis=1)
        d_inv_s = 1.0 / np.sqrt(p_s)
        d_inv_t = 1.0 / np.sqrt(p_t)
        k_t = (d_inv_t[:, None] * pi_t) * d_inv_t[None, :]

        vals_s_all, _ = np.linalg.eigh(k_s)
        vals_s_all = np.sort(vals_s_all)[::-1][1:]  # drop trivial 1
        vals_t_all, _ = np.linalg.eigh(k_t)
        vals_t_all = np.sort(vals_t_all)[::-1][1:]

        gamma_k = float(vals_s_all[k - 1] - vals_s_all[k])
        delta_k = float(vals_s_all[k - 1] - vals_t_all[k])
        diff_f = float(np.linalg.norm(k_s - k_t, "fro"))

        if gamma_k <= 1e-4 or delta_k <= 1e-4:
            continue

        vals_s, v_s = top_k_eigvecs(k_s, k, by_magnitude=False)
        _, v_t = top_k_eigvecs(k_t, k, by_magnitude=False)

        align_err, q_opt = procrustes_distance(v_s, v_t)
        dk_bound = float(np.sqrt(2.0) * diff_f / delta_k)

        # Theorem 2a: cold-start link score RMSE with P_S = diag(vals_s)
        p_op = np.diag(vals_s)
        # Exact population RMSE over (u, v) ~ p_s x p_s:
        # Since F_S = D^{1/2} H_S = V_S, E_{u,v}[(<P_S h_S(u), Q h_T(v) - h_S(v)>)^2] = ||P_S (V_S - V_T Q^T)^T||_F^2
        # Let's ALSO compute it explicitly by enumerating all (u, v) pairs weighted by p_s(u) p_s(v)!
        h_s = d_inv_s[:, None] * v_s
        h_t_rot = d_inv_s[:, None] * (v_t @ q_opt.T)
        oracle_scores = (h_s @ p_op.T) @ h_s.T
        cold_scores = (h_s @ p_op.T) @ h_t_rot.T
        weights = np.outer(p_s, p_s)
        link_rmse = float(np.sqrt(np.sum(weights * (cold_scores - oracle_scores) ** 2)))
        link_bound = float(np.max(np.abs(vals_s)) * align_err)

        t1_emp.append(align_err)
        t1_bound.append(dk_bound)
        t2_emp.append(link_rmse)
        t2_bound.append(link_bound)
        if align_err > dk_bound + 1e-9:
            t1_violations += 1
        if link_rmse > link_bound + 1e-9:
            t2_violations += 1

    ratios_t1 = np.array(t1_emp) / (np.array(t1_bound) + 1e-12)
    ratios_t2 = np.array(t2_emp) / (np.array(t2_bound) + 1e-12)
    return {
        "n_valid_worlds": len(t1_emp),
        "theorem1_violations": t1_violations,
        "theorem1_max_ratio": float(np.max(ratios_t1)),
        "theorem1_median_ratio": float(np.median(ratios_t1)),
        "theorem2a_violations": t2_violations,
        "theorem2a_max_ratio": float(np.max(ratios_t2)),
        "theorem2a_median_ratio": float(np.median(ratios_t2)),
        "t1_emp": t1_emp,
        "t1_bound": t1_bound,
        "t2_emp": t2_emp,
        "t2_bound": t2_bound,
    }


def verify_theorem2b_nuisance(seed: int = 0) -> dict:
    """Verify Theorem 2b: Bad-View SSL encodes local nuisance whenever beta_nu > lambda_k,
    while Good-View Structural JEPA has zero nuisance leakage."""
    rng = np.random.default_rng(seed)
    m_world = 8
    m_nuis = 4
    k = 4

    # Construct an 8-state block-structured world kernel with clear k-th eigenvalue ~ 0.45
    # so we observe the sharp phase transition in rho_bad right at beta = lambda_k!
    blocks = np.array([0, 0, 1, 1, 2, 2, 3, 3])
    raw = np.full((m_world, m_world), 0.05)
    for b in range(4):
        idx = np.where(blocks == b)[0]
        raw[np.ix_(idx, idx)] = 0.65
    for i in range(m_world):
        raw[i, i] = 0.90
    pi_w = raw / raw.sum()
    p_w = pi_w.sum(axis=1)
    d_inv = 1.0 / np.sqrt(p_w)
    k_world = (d_inv[:, None] * pi_w) * d_inv[None, :]
    w_vals, _ = np.linalg.eigh(k_world)
    w_vals = np.sort(w_vals)[::-1]
    lambda_k = float(w_vals[k])  # k-th non-trivial eigenvalue (index k after trivial 1 at 0)

    # Good-view operator on Z x N: K_world kron (1/m_nuis 11^T)
    u_nuis = np.full((m_nuis, m_nuis), 1.0 / m_nuis)
    k_good = np.kron(k_world, u_nuis)
    _, v_good = top_k_eigvecs(k_good, k, by_magnitude=False)

    def _scene_explained_fraction(v: np.ndarray) -> float:
        # Reshape [M_world * M_nuis, k] -> [M_world, M_nuis, k], take E[f | z] over nuisance
        vr = v.reshape(m_world, m_nuis, k)
        cond_mean = vr.mean(axis=1)  # [M_world, k]
        # Covariance of E[f | z] under uniform nuisance & world projection
        cov_z = (cond_mean.T @ cond_mean) * m_nuis
        sv = np.linalg.svd(cov_z, compute_uv=False)
        return float(np.sum(np.sqrt(np.maximum(sv, 0.0))) / k)

    rho_good = _scene_explained_fraction(v_good)

    betas = np.linspace(0.05, 0.95, 19)
    rho_bad_list = []
    for beta in betas:
        # Bad-view operator: two corruptions of the SAME node retain world state (1-eps) and nuisance (beta)
        k_nu = beta * np.eye(m_nuis) + (1.0 - beta) * u_nuis
        k_bad = np.kron(k_world, k_nu)
        _, v_bad = top_k_eigvecs(k_bad, k, by_magnitude=False)
        rho_bad_list.append(_scene_explained_fraction(v_bad))

    return {
        "lambda_k": lambda_k,
        "rho_good": rho_good,
        "betas": betas.tolist(),
        "rho_bad": rho_bad_list,
    }


def verify_theorem3_heterophily_sweep(
    n_nodes: int = 800,
    n_blocks: int = 4,
    dim: int = 8,
    seed: int = 0,
) -> dict:
    """Verify Theorem 3 across a controlled homophily-to-heterophily SBM sweep (h in 0.05..0.95).

    Compares:
      - Text-Cosine (homophily-hardcoded)
      - Identity-Predictor JEPA (Theorem 3.1: collapses negative heterophilic eigenvalues)
      - Learned-Predictor JEPA P_S (Theorem 3.2: recovers full signed spectrum, exact + neural SIGReg!)
    """
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)

    # Latent block assignment and text modality rendering each block with independent Gaussian noise
    blocks = rng.integers(0, n_blocks, size=n_nodes)
    centers_t = rng.normal(0, 1.0, size=(n_blocks, 32))
    centers_t /= np.linalg.norm(centers_t, axis=1, keepdims=True)
    text_emb = centers_t[blocks] + rng.normal(0, 0.25, size=(n_nodes, 32))
    text_emb /= np.linalg.norm(text_emb, axis=1, keepdims=True)

    # Hold out 20% nodes as strict zero-edge cold-start test nodes
    perm = rng.permutation(n_nodes)
    n_obs = int(0.8 * n_nodes)
    obs = np.sort(perm[:n_obs])
    test = np.sort(perm[n_obs:])

    homophily_grid = [0.05, 0.15, 0.25, 0.40, 0.55, 0.70, 0.85, 0.95]
    sweep = []

    for h in homophily_grid:
        # 4-block cyclic heterophilic-to-homophilic SBM:
        # When h is low, block b connects strongly to block (b + 1) % 4 and (b - 1) % 4 (negative eigenvalues!)
        # When h is high, block b connects strongly to itself (positive eigenvalues!)
        p_in = 0.08 * h + 0.002
        p_adj = 0.04 * (1.0 - h) + 0.002
        p_opp = 0.002

        prob_mat = np.full((n_blocks, n_blocks), p_opp)
        for b in range(n_blocks):
            prob_mat[b, b] = p_in
            prob_mat[b, (b + 1) % n_blocks] = p_adj
            prob_mat[b, (b - 1) % n_blocks] = p_adj

        # Sample undirected edges
        p_edge = prob_mat[blocks[:, None], blocks[None, :]]
        upper = np.triu(rng.random((n_nodes, n_nodes)) < p_edge, k=1)
        u_all, v_all = np.where(upper)

        is_obs = np.zeros(n_nodes, dtype=bool)
        is_obs[obs] = True

        obs_mask = is_obs[u_all] & is_obs[v_all]
        u_obs, v_obs = u_all[obs_mask], v_all[obs_mask]

        # Test New-to-Existing edges (u in obs, v in test)
        m1 = is_obs[u_all] & (~is_obs[v_all])
        m2 = (~is_obs[u_all]) & is_obs[v_all]
        no_u = np.concatenate([u_all[m1], v_all[m2]])
        no_v = np.concatenate([v_all[m1], u_all[m2]])

        # Build ground-truth adjacency for strict AUC
        adj_full = upper | upper.T

        # Build normalized adjacency on obs
        loc = np.full(n_nodes, -1, dtype=np.int64)
        loc[obs] = np.arange(n_obs)
        a_obs = np.zeros((n_obs, n_obs), dtype=np.float64)
        a_obs[loc[u_obs], loc[v_obs]] = 1.0
        a_obs[loc[v_obs], loc[u_obs]] = 1.0
        deg = a_obs.sum(axis=1)
        d_inv_s = 1.0 / np.sqrt(deg + np.mean(deg) + 1e-8)
        a_norm = (d_inv_s[:, None] * a_obs) * d_inv_s[None, :]

        vals, vecs = np.linalg.eigh(a_norm)
        k_use = min(dim, n_blocks)

        # (1) Identity-predictor JEPA: top-k ALGEBRAIC eigenvalues (positive only!)
        ord_pos = np.argsort(vals)[::-1][:k_use]
        s_id = vecs[:, ord_pos] * np.sqrt(n_obs)

        # (2) Learned-predictor JEPA (Theorem 3): top-k BY MAGNITUDE |lambda| + P_S = diag(lambda)
        ord_mag = np.argsort(np.abs(vals))[::-1][:k_use]
        s_signed = vecs[:, ord_mag] * np.sqrt(n_obs)
        p_signed = np.diag(vals[ord_mag])

        # (3) Stochastic Neural SIGReg JEPA + Learned Linear Predictor P_S (end-to-end gradient descent!)
        s_neural, p_neural = _train_neural_sigreg_predictor(loc[u_obs], loc[v_obs], n_obs, k_use, seed=seed)

        # Evaluate cold-start New-to-Existing ROC-AUC for each method
        def _eval_auc(score_mat_obs_by_test: np.ndarray) -> float:
            # score_mat[i_obs, j_test]
            y_true = adj_full[np.ix_(obs, test)].reshape(-1).astype(np.int32)
            y_score = score_mat_obs_by_test.reshape(-1)
            from sklearn.metrics import roc_auc_score
            return float(roc_auc_score(y_true, y_score))

        # Baseline: raw Text-Cosine
        auc_tc = _eval_auc(text_emb[obs] @ text_emb[test].T)

        def _align_and_score(s_obs: np.ndarray, p_op: np.ndarray | None) -> float:
            sn = s_obs / (np.linalg.norm(s_obs, axis=1, keepdims=True) + 1e-12)
            t_o = text_emb[obs] - text_emb[obs].mean(axis=0, keepdims=True)
            t_o = t_o / (np.linalg.norm(t_o, axis=1, keepdims=True) + 1e-12)
            t_te = text_emb[test] - text_emb[obs].mean(axis=0, keepdims=True)
            t_te = t_te / (np.linalg.norm(t_te, axis=1, keepdims=True) + 1e-12)
            u_m, _, vt_m = np.linalg.svd(sn.T @ t_o, full_matrices=False)
            q = u_m @ vt_m
            q_te = t_te @ q.T
            q_te = q_te / (np.linalg.norm(q_te, axis=1, keepdims=True) + 1e-12)
            if p_op is None:
                return _eval_auc(sn @ q_te.T)
            return _eval_auc((sn @ p_op.T) @ q_te.T)

        auc_id = _align_and_score(s_id, None)
        auc_signed = _align_and_score(s_signed, p_signed)
        auc_neural = _align_and_score(s_neural, p_neural)

        sweep.append({
            "homophily": h,
            "min_eig": float(vals[ord_mag].min()),
            "max_eig": float(vals[ord_mag].max()),
            "auc_text_cosine": auc_tc,
            "auc_identity_jepa": auc_id,
            "auc_signed_spectral_jepa": auc_signed,
            "auc_neural_sigreg_predictor_jepa": auc_neural,
        })

    return {"sweep": sweep}


def _train_neural_sigreg_predictor(
    u_loc: np.ndarray,
    v_loc: np.ndarray,
    n_obs: int,
    dim: int,
    epochs: int = 400,
    seed: int = 0,
) -> tuple[np.ndarray, np.ndarray]:
    """Train a neural Good-View Structural JEPA with exact bilevel predictor P*(Z) and SIGReg.

    Differentiates end-to-end through the closed-form inner optimal predictor
    P*(Z) = (Z_u^T Z_u / B + eps I)^{-1} (Z_u^T Z_v / B), minimizing
        E[||P*(Z) z_u - z_v||^2] + lambda * SIGReg(Z)
    with zero negative edges and no P=0 saddle point on heterophilic graphs.
    """
    torch.manual_seed(seed)
    src = torch.tensor(np.concatenate([u_loc, v_loc]), dtype=torch.long)
    dst = torch.tensor(np.concatenate([v_loc, u_loc]), dtype=torch.long)

    emb = nn.Embedding(n_obs, dim)
    nn.init.normal_(emb.weight, std=1.0)
    opt = torch.optim.Adam(emb.parameters(), lr=5e-2)

    bs = min(2048, len(src))
    for _ in range(epochs):
        idx = torch.randint(0, len(src), (bs,))
        zu = emb(src[idx])
        zv = emb(dst[idx])

        cov_u = (zu.T @ zu) / bs + 0.05 * torch.eye(dim)
        cross = (zv.T @ zu) / bs
        p_star = torch.linalg.solve(cov_u, cross.T).T
        inv = F.mse_loss(zu @ p_star.T, zv)
        reg = 0.5 * (sigreg_loss(zu, num_slices=128) + sigreg_loss(zv, num_slices=128)) / bs
        loss = inv + 2.0 * reg

        opt.zero_grad()
        loss.backward()
        opt.step()

    with torch.no_grad():
        s_np = emb.weight.numpy().astype(np.float64)
        zu_all = emb(src)
        zv_all = emb(dst)
        a = (zu_all.T @ zu_all) / len(src) + 0.05 * torch.eye(dim)
        b = (zu_all.T @ zv_all) / len(src)
        p_np = torch.linalg.solve(a, b).T.numpy().astype(np.float64)
    return s_np, p_np
