"""Cross-graph transfer (Table 11) with the baselines it lacked, on exactly the splits of
run_pillar2_hard_regimes.run_exp_2c_cross_graph_transfer.

Every projection baseline goes through the same pipeline as Q_src and Q_tgt (center by the fitting
graph's text mean, L2-normalize, project to k = 64, L2-normalize, dot product):
  Text cosine            raw target text cosine (no projection)
  Centered text cosine   target text centered by the target's observed-node mean (no labels)
  PCA (target)           top-64 principal directions of the target's observed-node text (no edges)
  PCA (source)           top-64 principal directions of the source's observed-node text
  Random subspace        a random 64-dim orthonormal subspace, mean over 5 draws, target-centered
  Q_src / Q_tgt          the source- and target-fitted Stiefel maps, as in Table 11

    uv run python scripts/run_cross_graph_baselines.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pgj.alignment import PlatonicAligner, Whitener  # noqa: E402
from pgj.baselines import score_text_cosine  # noqa: E402
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives  # noqa: E402
from pgj.metrics import evaluate_link_ranking  # noqa: E402
from pgj.struct_jepa import compute_spectral_struct_jepa  # noqa: E402

PAIRS = [
    ("cora", "citeseer", "sbert"),
    ("citeseer", "cora", "sbert"),
    ("wikics", "cora", "sbert"),
    ("cora", "wikics", "sbert"),
    ("cora", "citeseer", "llmgpt_text-embedding-3-large"),
    ("wikics", "cora", "llmgpt_text-embedding-3-large"),
]
SEEDS = [0, 1, 2]
K = 64
N_RANDOM = 5
METHODS = ["Text cosine", "Centered text cosine", "PCA (target)", "PCA (source)", "Random subspace", "Q_src", "Q_tgt"]


def subspace_aligner(text_fit: np.ndarray, basis: np.ndarray | None) -> PlatonicAligner:
    """basis [K, d] with orthonormal rows; None keeps the full space (centered cosine)."""
    d = text_fit.shape[1]
    tw = Whitener(mean=text_fit.astype(np.float64).mean(axis=0), transform=np.eye(d))
    q = np.eye(d) if basis is None else basis
    return PlatonicAligner(text_whitener=tw, struct_whitener=tw, Q=q, link_op=np.eye(q.shape[0]), l2_norm=True, mode="stiefel")


def pca_basis(x: np.ndarray, k: int) -> np.ndarray:
    xc = x.astype(np.float64) - x.astype(np.float64).mean(axis=0)
    _, _, vt = np.linalg.svd(xc, full_matrices=False)
    return vt[:k]


def run_pair(src_ds: str, tgt_ds: str, enc: str) -> dict:
    n_src, e_src, t_src, _ = load_tag_dataset(src_ds, text_encoder=enc)
    n_tgt, e_tgt, t_tgt, _ = load_tag_dataset(tgt_ds, text_encoder=enc)
    per_seed = {m: [] for m in METHODS}
    for seed in SEEDS:
        sp_src = make_cold_start_split(n_src, e_src, obs_frac=0.85, val_frac=0.05, seed=seed)
        non_iso_src = np.where(sp_src.obs_deg[sp_src.obs_nodes] > 0)[0]
        s_src, _ = compute_spectral_struct_jepa(n_src, sp_src.obs_edges, sp_src.obs_nodes, dim=K, mode="ppr")
        al_src = PlatonicAligner.fit(s_src[sp_src.obs_nodes], t_src[sp_src.obs_nodes], non_iso_src,
                                     mode="stiefel", text_whiten=False, l2_norm=True)

        sp_tgt = make_cold_start_split(n_tgt, e_tgt, obs_frac=0.70, val_frac=0.15, seed=seed)
        rng = np.random.default_rng(seed + 99)
        test_nn = sp_tgt.test_new_new
        if len(test_nn) > 2000:
            test_nn = test_nn[rng.choice(len(test_nn), size=2000, replace=False)]
        nn_negs = sample_eval_negatives(test_nn, sp_tgt.test_nodes, sp_tgt.all_adj, 0, 1, num_neg=500, seed=seed + 2000)

        non_iso_tgt = np.where(sp_tgt.obs_deg[sp_tgt.obs_nodes] > 0)[0]
        s_tgt, _ = compute_spectral_struct_jepa(n_tgt, sp_tgt.obs_edges, sp_tgt.obs_nodes, dim=K, mode="ppr")
        al_tgt = PlatonicAligner.fit(s_tgt[sp_tgt.obs_nodes], t_tgt[sp_tgt.obs_nodes], non_iso_tgt,
                                     mode="stiefel", text_whiten=False, l2_norm=True)

        t_obs_tgt, t_obs_src = t_tgt[sp_tgt.obs_nodes], t_src[sp_src.obs_nodes]

        def mrr(al: PlatonicAligner) -> float:
            return float(evaluate_link_ranking(*al.score_new_new(t_tgt, test_nn, nn_negs))["mrr"])

        rrng = np.random.default_rng(seed + 7)
        rand = []
        for _ in range(N_RANDOM):
            g, _ = np.linalg.qr(rrng.standard_normal((t_tgt.shape[1], K)))
            rand.append(mrr(subspace_aligner(t_obs_tgt, g.T)))
        per_seed["Text cosine"].append(float(evaluate_link_ranking(*score_text_cosine(t_tgt, test_nn, nn_negs, 0, 1))["mrr"]))
        per_seed["Centered text cosine"].append(mrr(subspace_aligner(t_obs_tgt, None)))
        per_seed["PCA (target)"].append(mrr(subspace_aligner(t_obs_tgt, pca_basis(t_obs_tgt, K))))
        # source PCA: centered and projected exactly like Q_src (source mean)
        per_seed["PCA (source)"].append(mrr(subspace_aligner(t_obs_src, pca_basis(t_obs_src, K))))
        per_seed["Random subspace"].append(float(np.mean(rand)))
        per_seed["Q_src"].append(mrr(al_src))
        per_seed["Q_tgt"].append(mrr(al_tgt))
    out = {m: {"mean": float(np.mean(v)), "std": float(np.std(v)), "seeds": v} for m, v in per_seed.items()}
    print(f"{src_ds}->{tgt_ds} ({enc}): " + "  ".join(f"{m}={out[m]['mean']:.3f}" for m in METHODS), flush=True)
    return out


def main() -> None:
    res = {f"{s}->{t} ({e})": run_pair(s, t, e) for s, t, e in PAIRS}
    (ROOT / "outputs/cross_graph_baselines.json").write_text(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
