"""Zero-pair (m = 0) unpaired geometric alignment via Entropic Gromov-Wasserstein + Sinkhorn-Procrustes."""

from __future__ import annotations

import numpy as np
from sklearn.cluster import MiniBatchKMeans

from .alignment import PlatonicAligner, Whitener


def _sinkhorn(cost: np.ndarray, p: np.ndarray, q: np.ndarray, eps: float = 0.05, n_iter: int = 40) -> np.ndarray:
    """Log-stabilized Sinkhorn optimal transport returning coupling Gamma in Pi(p, q)."""
    log_k = -cost / max(eps, 1e-6)
    log_p = np.log(np.maximum(p, 1e-12))
    log_q = np.log(np.maximum(q, 1e-12))
    u = np.zeros_like(p)
    v = np.zeros_like(q)
    for _ in range(n_iter):
        # Row normalization
        m_row = np.max(log_k + v[None, :], axis=1)
        u = log_p - (m_row + np.log(np.sum(np.exp(log_k + v[None, :] - m_row[:, None]), axis=1) + 1e-12))
        # Col normalization
        m_col = np.max(log_k + u[:, None], axis=0)
        v = log_q - (m_col + np.log(np.sum(np.exp(log_k + u[:, None] - m_col[None, :]), axis=0) + 1e-12))
    return np.exp(log_k + u[:, None] + v[None, :])


def _entropic_gw(
    c_s: np.ndarray,
    c_t: np.ndarray,
    p: np.ndarray,
    q: np.ndarray,
    eps: float = 0.02,
    n_outer: int = 25,
    rng: np.random.Generator | None = None,
) -> tuple[np.ndarray, float]:
    """Entropic Gromov-Wasserstein matching between two distance matrices C_S [L, L] and C_T [L, L]."""
    l_s, l_t = len(p), len(q)
    if rng is None:
        gamma = np.outer(p, q)
    else:
        # Random doubly-stochastic perturbation around outer(p, q) to escape local minima
        noise = rng.uniform(0.5, 1.5, size=(l_s, l_t))
        gamma = _sinkhorn(-np.log(noise), p, q, eps=0.5, n_iter=10)

    const_c = (c_s ** 2 @ p)[:, None] + (c_t ** 2 @ q)[None, :]
    for _ in range(n_outer):
        grad_cost = const_c - 2.0 * (c_s @ gamma @ c_t.T)
        # Scale cost for numerical stability
        scale = float(np.std(grad_cost)) + 1e-8
        gamma = _sinkhorn(grad_cost / scale, p, q, eps=eps, n_iter=30)

    # Exact GW objective (strictly unsupervised, used to select best restart!)
    loss = float(np.sum((const_c - 2.0 * (c_s @ gamma @ c_t.T)) * gamma))
    return gamma, loss


def fit_unpaired_geometric_aligner(
    struct_all_obs: np.ndarray,
    text_all_obs: np.ndarray,
    non_iso_local: np.ndarray,
    subspace_dim: int = 16,
    num_landmarks: int = 120,
    num_restarts: int = 8,
    refine_iters: int = 15,
    seed: int = 0,
) -> tuple[PlatonicAligner, dict]:
    """Fit an orthogonal rotation Q in O(r) with ZERO paired nodes (m = 0).

    1. Independently project unlabeled structure and unlabeled text to top-r PCA modes.
    2. Cluster each point cloud into L k-means++ landmarks representing community geometry.
    3. Solve Entropic Gromov-Wasserstein across multiple random restarts, picking the
       lowest unsupervised GW loss (zero labels, zero pairs).
    4. Extract initial Q via SVD Procrustes on the GW coupling and refine via unpaired
       Sinkhorn-Procrustes on an unlabeled subsample of nodes.
    """
    rng = np.random.default_rng(seed)
    s_raw = np.asarray(struct_all_obs[non_iso_local], dtype=np.float64)
    t_raw = np.asarray(text_all_obs[non_iso_local], dtype=np.float64)

    k_s = s_raw.shape[1]
    d_t = t_raw.shape[1]
    r = min(subspace_dim, k_s, d_t)

    # Independent unsupervised top-r PCA bases (no pairing used!)
    mean_s = s_raw.mean(axis=0)
    sc = s_raw - mean_s
    ev_s, evec_s = np.linalg.eigh((sc.T @ sc) / max(1, len(sc) - 1))
    basis_s = evec_s[:, np.argsort(ev_s)[::-1][:r]]

    mean_t = t_raw.mean(axis=0)
    tc = t_raw - mean_t
    if d_t >= 1024:
        from sklearn.utils.extmath import randomized_svd
        _, _, vt = randomized_svd(tc.astype(np.float32), n_components=r, n_iter=4, random_state=seed)
        basis_t = vt.T.astype(np.float64)
    else:
        ev_t, evec_t = np.linalg.eigh((tc.T @ tc) / max(1, len(tc) - 1))
        basis_t = evec_t[:, np.argsort(ev_t)[::-1][:r]]

    sw = Whitener(mean=mean_s, transform=basis_s)
    tw = Whitener(mean=mean_t, transform=basis_t)

    s_u = sw.apply(s_raw, l2_norm=True)
    t_u = tw.apply(t_raw, l2_norm=True)

    # Cluster each modality independently into L landmarks (destroying all node-ID correspondence!)
    l_use = min(num_landmarks, len(s_u) // 4)
    km_s = MiniBatchKMeans(n_clusters=l_use, random_state=seed, n_init=3, batch_size=512).fit(s_u)
    km_t = MiniBatchKMeans(n_clusters=l_use, random_state=seed + 17, n_init=3, batch_size=512).fit(t_u)

    cent_s = km_s.cluster_centers_
    cent_s /= np.linalg.norm(cent_s, axis=1, keepdims=True) + 1e-12
    cent_t = km_t.cluster_centers_
    cent_t /= np.linalg.norm(cent_t, axis=1, keepdims=True) + 1e-12

    p_s = np.bincount(km_s.labels_, minlength=l_use).astype(np.float64)
    p_s = (p_s + 1e-6) / (p_s.sum() + 1e-6 * l_use)
    p_t = np.bincount(km_t.labels_, minlength=l_use).astype(np.float64)
    p_t = (p_t + 1e-6) / (p_t.sum() + 1e-6 * l_use)

    # Pairwise cosine distance matrices within each modality
    c_s = np.clip(1.0 - cent_s @ cent_s.T, 0.0, 2.0)
    c_t = np.clip(1.0 - cent_t @ cent_t.T, 0.0, 2.0)

    best_gamma = None
    best_loss = float("inf")
    for rs in range(num_restarts):
        r_rng = None if rs == 0 else np.random.default_rng(seed + 100 + rs)
        gamma, gw_loss = _entropic_gw(c_s, c_t, p_s, p_t, eps=0.03, n_outer=25, rng=r_rng)
        if gw_loss < best_loss:
            best_loss = gw_loss
            best_gamma = gamma

    # Initial rotation Q from GW landmark coupling
    cross = cent_s.T @ best_gamma @ cent_t
    u, _, vt = np.linalg.svd(cross, full_matrices=False)
    q = u @ vt

    # Unpaired Sinkhorn-Procrustes refinement on two independently shuffled subsamples (ZERO pairing!)
    n_ref = min(600, len(s_u))
    s_ref = s_u[rng.choice(len(s_u), size=n_ref, replace=False)]
    t_ref = t_u[rng.choice(len(t_u), size=n_ref, replace=False)]
    uni = np.full(n_ref, 1.0 / n_ref)
    for _ in range(refine_iters):
        sim = s_ref @ (t_ref @ q.T).T  # [n_ref, n_ref]
        cost = 1.0 - sim
        g_ref = _sinkhorn(cost, uni, uni, eps=0.05, n_iter=25)
        u, _, vt = np.linalg.svd(s_ref.T @ g_ref @ t_ref, full_matrices=False)
        q = u @ vt

    aligner = PlatonicAligner(
        text_whitener=tw,
        struct_whitener=sw,
        Q=q,
        link_op=np.eye(r, dtype=np.float64),
        l2_norm=True,
        mode="stiefel",
    )
    return aligner, {"gw_loss": best_loss, "subspace_dim": r, "num_landmarks": l_use}
