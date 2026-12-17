"""Centering, whitening, orthogonal/Stiefel Procrustes alignment, and link scoring."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class Whitener:
    mean: np.ndarray          # [d]
    transform: np.ndarray     # [d, r] maps centered x -> whitened z in R^r

    @classmethod
    def fit(
        cls,
        x: np.ndarray,
        reg: float = 1e-2,
        max_dim: int | None = None,
        whiten: bool = True,
    ) -> "Whitener":
        x64 = np.asarray(x, dtype=np.float64)
        mean = x64.mean(axis=0)
        xc = x64 - mean
        n, d = xc.shape
        if not whiten:
            if max_dim is None or max_dim >= d:
                return cls(mean=mean, transform=np.eye(d, dtype=np.float64))
            if d >= 1024:
                from sklearn.utils.extmath import randomized_svd
                _, _, vt = randomized_svd(xc.astype(np.float32), n_components=max_dim, n_iter=4, random_state=0)
                return cls(mean=mean, transform=vt.T.astype(np.float64))
            cov = (xc.T @ xc) / max(1, n - 1)
            eigvals, eigvecs = np.linalg.eigh(cov)
            order = np.argsort(eigvals)[::-1][:max_dim]
            return cls(mean=mean, transform=eigvecs[:, order])

        cov = (xc.T @ xc) / max(1, n - 1)
        eigvals, eigvecs = np.linalg.eigh(cov)
        order = np.argsort(eigvals)[::-1]
        eigvals = np.maximum(eigvals[order], 0.0)
        eigvecs = eigvecs[:, order]

        if max_dim is not None and max_dim < d:
            eigvals = eigvals[:max_dim]
            eigvecs = eigvecs[:, :max_dim]

        scale = float(np.mean(eigvals)) if len(eigvals) > 0 else 1.0
        eps = reg * max(scale, 1e-8)
        inv_sqrt = 1.0 / np.sqrt(eigvals + eps)
        transform = eigvecs * inv_sqrt[None, :]
        return cls(mean=mean, transform=transform)

    def apply(self, x: np.ndarray, l2_norm: bool = False) -> np.ndarray:
        z = (np.asarray(x, dtype=np.float64) - self.mean) @ self.transform
        if l2_norm:
            z = z / (np.linalg.norm(z, axis=1, keepdims=True) + 1e-12)
        return z


def _chunked_neg_score(
    q_vecs: np.ndarray,
    target_vecs: np.ndarray,
    neg_targets: np.ndarray,
    chunk: int = 256,
) -> np.ndarray:
    e, k_n = neg_targets.shape
    out = np.empty((e, k_n), dtype=np.float64)
    for start in range(0, e, chunk):
        end = min(e, start + chunk)
        out[start:end] = np.einsum("ek,enk->en", q_vecs[start:end], target_vecs[neg_targets[start:end]])
    return out


@dataclass
class PlatonicAligner:
    """Single semi-orthogonal Stiefel map Q (Q Q^T = I_k) from text space into structural JEPA space."""

    text_whitener: Whitener
    struct_whitener: Whitener
    Q: np.ndarray
    link_op: np.ndarray
    l2_norm: bool = True
    mode: str = "stiefel"

    @classmethod
    def fit(
        cls,
        struct_all_obs: np.ndarray,
        text_all_obs: np.ndarray,
        anchor_local_idx: np.ndarray,
        mode: str = "stiefel",
        text_whiten: bool = True,
        struct_whiten: bool = False,
        whiten_reg: float = 0.05,
        text_max_dim: int | None = None,
        ridge_alpha: float = 10.0,
        l2_norm: bool = True,
        link_op: np.ndarray | None = None,
    ) -> "PlatonicAligner":
        """Fit whitening on unlabeled observed nodes and alignment Q strictly on anchors."""
        tw = Whitener.fit(text_all_obs, reg=whiten_reg, max_dim=text_max_dim, whiten=text_whiten)
        sw = Whitener.fit(struct_all_obs, reg=whiten_reg, whiten=struct_whiten)

        t_anc = tw.apply(text_all_obs[anchor_local_idx], l2_norm=l2_norm)
        s_anc = sw.apply(struct_all_obs[anchor_local_idx], l2_norm=l2_norm)
        k = s_anc.shape[1]

        if mode == "stiefel":
            cross = s_anc.T @ t_anc
            u, _, vt = np.linalg.svd(cross, full_matrices=False)
            q = u @ vt
        elif mode == "ridge":
            r_t = t_anc.shape[1]
            a = t_anc.T @ t_anc + ridge_alpha * np.eye(r_t, dtype=np.float64)
            b = t_anc.T @ s_anc
            q = np.linalg.solve(a, b).T
        else:
            raise ValueError(f"Unknown alignment mode: {mode}")

        op = np.eye(k, dtype=np.float64) if link_op is None else np.asarray(link_op, dtype=np.float64)
        return cls(
            text_whitener=tw,
            struct_whitener=sw,
            Q=q,
            link_op=op,
            l2_norm=l2_norm,
            mode=mode,
        )

    def project_text(self, text_emb: np.ndarray) -> np.ndarray:
        t = self.text_whitener.apply(text_emb, l2_norm=self.l2_norm)
        proj = t @ self.Q.T
        if self.l2_norm and self.mode == "stiefel":
            proj = proj / (np.linalg.norm(proj, axis=1, keepdims=True) + 1e-12)
        return proj

    def transform_struct(self, struct_emb: np.ndarray) -> np.ndarray:
        return self.struct_whitener.apply(struct_emb, l2_norm=self.l2_norm)

    def score_new_old(
        self,
        struct_all_nodes: np.ndarray,
        text_all_nodes: np.ndarray,
        pos_edges: np.ndarray,
        neg_targets: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray]:
        """Score cold-start New-to-Existing links (pos_edges[:, 0] = u_obs, pos_edges[:, 1] = v_new)."""
        s_op = self.transform_struct(struct_all_nodes) @ self.link_op.T
        q_all = self.project_text(text_all_nodes)
        q_v = q_all[pos_edges[:, 1]]
        pos_scores = np.sum(s_op[pos_edges[:, 0]] * q_v, axis=1)
        neg_scores = _chunked_neg_score(q_v, s_op, neg_targets)
        return pos_scores, neg_scores

    def score_new_new(
        self,
        text_all_nodes: np.ndarray,
        pos_edges: np.ndarray,
        neg_targets: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray]:
        """Score cold-start New-to-New links between two unseen 0-edge nodes."""
        q_all = self.project_text(text_all_nodes)
        q_op = q_all @ self.link_op.T
        v1 = pos_edges[:, 0]
        v2 = pos_edges[:, 1]
        pos_scores = np.sum(q_op[v1] * q_all[v2], axis=1)
        neg_scores = _chunked_neg_score(q_op[v1], q_all, neg_targets)
        return pos_scores, neg_scores

    def score_new_old_fused(
        self,
        struct_all_nodes: np.ndarray,
        text_all_nodes: np.ndarray,
        obs_deg: np.ndarray,
        pos_edges: np.ndarray,
        neg_targets: np.ndarray,
        tau0: float = 3.0,
        obs_nodes: np.ndarray | None = None,
    ) -> tuple[np.ndarray, np.ndarray]:
        """Embedding-space degree-adaptive fusion for cold-start New-to-Existing links."""
        s_all = self.transform_struct(struct_all_nodes)
        q_raw = self.project_text(text_all_nodes)
        ref = obs_nodes if obs_nodes is not None else np.where(obs_deg > 0)[0]
        q_centered = q_raw - q_raw[ref].mean(axis=0, keepdims=True)
        q_all = q_centered / (np.linalg.norm(q_centered, axis=1, keepdims=True) + 1e-12)

        w = (obs_deg.astype(np.float64) / (obs_deg.astype(np.float64) + tau0))[:, None]
        fused = w * s_all + (1.0 - w) * q_all
        fused = fused / (np.linalg.norm(fused, axis=1, keepdims=True) + 1e-12)
        fused_op = fused @ self.link_op.T

        q_v = q_all[pos_edges[:, 1]]
        pos_scores = np.sum(fused_op[pos_edges[:, 0]] * q_v, axis=1)
        neg_scores = _chunked_neg_score(q_v, fused_op, neg_targets)
        return pos_scores, neg_scores

    def score_new_old_bayes_fused(
        self,
        struct_all_nodes: np.ndarray,
        text_all_nodes: np.ndarray,
        obs_deg: np.ndarray,
        obs_nodes: np.ndarray,
        pos_edges: np.ndarray,
        neg_targets: np.ndarray,
        tau0: float = 3.0,
        seed: int = 0,
    ) -> tuple[np.ndarray, np.ndarray]:
        """Bayesian score-level degree-adaptive fusion calibrated strictly on random pairs in obs_nodes."""
        rng = np.random.default_rng(seed)
        s_op = self.transform_struct(struct_all_nodes) @ self.link_op.T
        q_all = self.project_text(text_all_nodes)

        u_pos = pos_edges[:, 0]
        v_q = pos_edges[:, 1]
        q_v = q_all[v_q]
        st_pos = np.sum(s_op[u_pos] * q_v, axis=1)
        st_neg = _chunked_neg_score(q_v, s_op, neg_targets)

        t_unit = np.asarray(text_all_nodes, dtype=np.float32)
        t_unit = t_unit / (np.linalg.norm(t_unit, axis=1, keepdims=True) + 1e-12)
        tc_pos = np.sum(t_unit[u_pos] * t_unit[v_q], axis=1).astype(np.float64)
        tc_neg = _chunked_neg_score(t_unit[v_q], t_unit, neg_targets)

        non_iso = obs_nodes[obs_deg[obs_nodes] > 0]
        n_cal = min(5000, max(500, len(non_iso) * 2))
        ru = rng.choice(non_iso, size=n_cal, replace=True)
        rv = rng.choice(non_iso, size=n_cal, replace=True)
        cal_s = np.sum(s_op[ru] * q_all[rv], axis=1)
        cal_t = np.sum(t_unit[ru] * t_unit[rv], axis=1)
        mu_s, sd_s = float(np.mean(cal_s)), float(np.std(cal_s)) + 1e-8
        mu_t, sd_t = float(np.mean(cal_t)), float(np.std(cal_t)) + 1e-8

        zs_p = (st_pos - mu_s) / sd_s
        zs_n = (st_neg - mu_s) / sd_s
        zt_p = (tc_pos - mu_t) / sd_t
        zt_n = (tc_neg - mu_t) / sd_t

        wp = obs_deg[u_pos].astype(np.float64) / (obs_deg[u_pos].astype(np.float64) + tau0)
        wn = obs_deg[neg_targets].astype(np.float64) / (obs_deg[neg_targets].astype(np.float64) + tau0)
        return wp * zs_p + (1.0 - wp) * zt_p, wn * zs_n + (1.0 - wn) * zt_n


def fit_subspace_stiefel_aligner(
    struct_all_obs: np.ndarray,
    text_all_obs: np.ndarray,
    anchor_local_idx: np.ndarray,
    subspace_dim: int | None = None,
    link_op: np.ndarray | None = None,
) -> PlatonicAligner:
    """Low-anchor Platonic aligner restricting both spaces to top-r PCA modes before fitting Q."""
    m = len(anchor_local_idx)
    k = struct_all_obs.shape[1]
    d = text_all_obs.shape[1]
    r = min(k, d, max(8, m // 2)) if subspace_dim is None else min(k, d, subspace_dim)

    x64 = np.asarray(text_all_obs, dtype=np.float64)
    mean_t = x64.mean(axis=0)
    xc = x64 - mean_t
    if r < d:
        cov = (xc.T @ xc) / max(1, len(xc) - 1)
        eigvals, eigvecs = np.linalg.eigh(cov)
        basis_t = eigvecs[:, np.argsort(eigvals)[::-1][:r]]
    else:
        basis_t = np.eye(d, dtype=np.float64)

    s64 = np.asarray(struct_all_obs, dtype=np.float64)
    mean_s = s64.mean(axis=0)
    sc = s64 - mean_s
    if r < k:
        cov_s = (sc.T @ sc) / max(1, len(sc) - 1)
        ev_s, evec_s = np.linalg.eigh(cov_s)
        basis_s = evec_s[:, np.argsort(ev_s)[::-1][:r]]
    else:
        basis_s = np.eye(k, dtype=np.float64)

    tw = Whitener(mean=mean_t, transform=basis_t)
    sw = Whitener(mean=mean_s, transform=basis_s)

    t_anc = tw.apply(text_all_obs[anchor_local_idx], l2_norm=True)
    s_anc = sw.apply(struct_all_obs[anchor_local_idx], l2_norm=True)

    u, _, vt = np.linalg.svd(s_anc.T @ t_anc, full_matrices=False)
    q = u @ vt

    op = np.eye(r, dtype=np.float64) if link_op is None else np.asarray(link_op, dtype=np.float64)
    return PlatonicAligner(
        text_whitener=tw,
        struct_whitener=sw,
        Q=q,
        link_op=op,
        l2_norm=True,
        mode="stiefel",
    )


def fit_learned_link_operator(
    struct_emb: np.ndarray,
    obs_edges: np.ndarray,
    ridge: float = 1.0,
) -> np.ndarray:
    """Fit linear structural predictor P_S minimizing sum_{(u,v) in E_obs} ||P_S s_u - s_v||^2."""
    u = obs_edges[:, 0]
    v = obs_edges[:, 1]
    src = np.concatenate([u, v])
    dst = np.concatenate([v, u])
    s_src = struct_emb[src]
    s_dst = struct_emb[dst]
    k = s_src.shape[1]
    a = s_src.T @ s_src + ridge * np.eye(k, dtype=np.float64)
    b = s_src.T @ s_dst
    return np.linalg.solve(a, b).T
