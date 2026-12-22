"""Wall-clock training cost of each cold-start scorer on one split (seed 0).

Times everything a method needs before scoring test edges: encoder training, alignment, and
choosing fusion weights on validation. The two-tower is timed for its whole 8-setting search and
for one run of the setting that search picked.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_two_tower_baseline as tt  # noqa: E402
from pgj.alignment import fit_gcv_ridge_aligner  # noqa: E402
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives  # noqa: E402
from pgj.metrics import evaluate_link_ranking  # noqa: E402
from pgj.struct_jepa import compute_spectral_struct_jepa, train_sigreg_struct_jepa  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sigreg_settings import sigreg_args  # noqa: E402

PLAN = [("cora", "sbert"), ("citeseer", "sbert"), ("wikics", "sbert")]


def sync() -> None:
    if tt.DEV.type == "mps":
        torch.mps.synchronize()
    elif tt.DEV.type == "cuda":
        torch.cuda.synchronize()


def timed(fn):
    sync()
    t0 = time.perf_counter()
    out = fn()
    sync()
    return out, time.perf_counter() - t0


def measure(ds: str, enc: str, seed: int = 0) -> dict:
    """Time every method on one seed's split of one dataset."""
    warm = torch.randn(4096, 1024, device=tt.DEV)
    _ = (warm @ warm.T).sum().item()  # pay GPU start-up before any timer runs
    num_nodes, edges, t_emb, _ = load_tag_dataset(ds, text_encoder=enc)
    sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
    rng = np.random.default_rng(seed + 99)
    val_no = sp.val_new_old[rng.choice(len(sp.val_new_old), size=3000, replace=False)] if len(sp.val_new_old) > 3000 else sp.val_new_old
    val_negs = sample_eval_negatives(val_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=200, seed=seed + 500)
    non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]

    def pgj_fit(struct_fn):
        s = struct_fn()
        al, _ = fit_gcv_ridge_aligner(s[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso, polar=True)
        for tau0 in tt.TAU_GRID:
            evaluate_link_ranking(*al.score_new_old_bayes_fused(s, t_emb, sp.obs_deg, sp.obs_nodes, val_no, val_negs, tau0=tau0, seed=seed))

    sigreg = lambda: train_sigreg_struct_jepa(  # noqa: E731
        num_nodes, sp.obs_edges, sp.obs_nodes, dim=128, ppr_alpha=0.85, max_steps=8,
        sigreg_weight=0.05, lr=3e-2, seed=seed, uniform_reg=True, **sigreg_args(ds),
    )
    spectral = lambda: compute_spectral_struct_jepa(num_nodes, sp.obs_edges, sp.obs_nodes, dim=128, mode="ppr")[0]  # noqa: E731
    _, t_sig = timed(lambda: pgj_fit(sigreg))
    _, t_spec = timed(lambda: pgj_fit(spectral))

    x64 = t_emb.astype(np.float64)
    mu, sd = x64[sp.obs_nodes].mean(0), x64[sp.obs_nodes].std(0) + 1e-6
    x = torch.tensor((x64 - mu) / sd, dtype=torch.float32, device=tt.DEV)
    per_cfg = {}
    for loss_kind, hid, lr in tt.GRID:
        (v, _), t = timed(lambda: tt.train_tower(x, sp.obs_nodes, sp.obs_edges, loss_kind, hid, lr, val_no, val_negs, seed))
        per_cfg[f"{loss_kind}/{hid}/{lr}"] = {"val_mrr": v, "seconds": t}
    best = max(per_cfg, key=lambda k: per_cfg[k]["val_mrr"])
    d_in = t_emb.shape[1]
    hid = int(best.split("/")[1])
    r = {
        "device": str(tt.DEV),
        "nodes": num_nodes,
        "obs_edges": int(len(sp.obs_edges)),
        "sigreg_seconds": t_sig,
        "spectral_seconds": t_spec,
        "tower_best_config": best,
        "tower_best_seconds": per_cfg[best]["seconds"],
        "tower_grid_seconds": sum(c["seconds"] for c in per_cfg.values()),
        "tower_per_config": per_cfg,
        "sigreg_params": len(sp.obs_nodes) * 128,
        "tower_params": d_in * hid + hid + hid * 128 + 128,
    }
    print(f"{ds}/{enc}: SIGReg {t_sig:.1f}s, Spectral {t_spec:.1f}s, tower best {r['tower_best_seconds']:.1f}s, "
          f"tower grid {r['tower_grid_seconds']:.1f}s; params SIGReg {r['sigreg_params']:,} vs tower {r['tower_params']:,}", flush=True)
    return r


def main() -> None:
    out = {f"{ds}/{enc}": measure(ds, enc) for ds, enc in PLAN}
    Path("outputs/cost_comparison.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
