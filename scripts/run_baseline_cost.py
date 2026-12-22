"""Wall-clock training cost of DEAL and LEAP on one split, timed like scripts/run_cost_comparison.py.

Each baseline retrains the setting its comparison chose on validation (run_deal_comparison, run_leap_comparison,
or run_chrono_arxiv for arXiv), with the same validation edges and negatives, so LEAP's early stopping runs
exactly as it did there. DEAL trains for a fixed number of epochs, so its whole 8-setting search is timed too.
On arXiv, PGJ and the two-tower are timed in the same process by run_cost_comparison.measure.
"""

from __future__ import annotations

import time

import numpy as np
import torch

from pgj.data import sample_eval_negatives
from scripts import run_cost_comparison as rc
from scripts import run_deal_comparison as dc
from scripts import run_leap_comparison as lc
from scripts.deal_baseline import score_deal_new_old, train_deal_encoders
from scripts.leap_baseline import train_leap


def sync() -> None:
    if torch.cuda.is_available():
        torch.cuda.synchronize()


def timed(fn):
    sync()
    t0 = time.perf_counter()
    out = fn()
    sync()
    return out, time.perf_counter() - t0


def measure(ds: str, seed: int, deal_cfg: dict, leap_cfg: dict) -> dict:
    if torch.cuda.is_available():
        warm = torch.randn(4096, 1024, device="cuda")
        _ = (warm @ warm.T).sum().item()  # pay GPU start-up before any timer runs
    num_nodes, edges, t_emb, _ = lc.load_tag_dataset(ds, text_encoder="sbert")
    sp = lc.make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
    rng = np.random.default_rng(seed + 99)
    cap = 3000
    val_no = sp.val_new_old[rng.choice(len(sp.val_new_old), size=cap, replace=False)] if len(sp.val_new_old) > cap else sp.val_new_old
    val_negs = sample_eval_negatives(val_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=200, seed=seed + 500)

    def deal_fit(cfg: dict) -> None:
        za, zs = train_deal_encoders(t_emb, sp.obs_nodes, sp.obs_edges, hidden_dim=256, out_dim=128, seed=seed, **cfg)
        for a in dc.ALPHA_GRID:
            score_deal_new_old(za, zs, val_no, val_negs, alpha_struct=a)

    deal_per_cfg = {f"{c['lr']}/{c['epochs']}": timed(lambda c=c: deal_fit(c))[1] for c in dc.DEAL_GRID}

    val_new = np.unique(val_no[:, 1])

    def val_score(embed) -> float:
        return float(lc.reciprocal_ranks(*lc.leap_scores(embed(val_new), val_no, val_negs)).mean())

    leap, t_leap = timed(lambda: train_leap(t_emb.astype(np.float32), sp.obs_nodes, sp.obs_edges, val_score, seed=seed,
                                            max_epochs=10000, patience=40, **leap_cfg))
    r = {
        "nodes": num_nodes,
        "obs_edges": int(len(sp.obs_edges)),
        "deal_best_config": f"{deal_cfg['lr']}/{deal_cfg['epochs']}",
        "deal_best_seconds": deal_per_cfg[f"{deal_cfg['lr']}/{deal_cfg['epochs']}"],
        "deal_grid_seconds": sum(deal_per_cfg.values()),
        "deal_per_config": deal_per_cfg,
        "leap_config": leap_cfg,
        "leap_best_seconds": t_leap,
        "leap_best_epoch": leap["epoch"],
        "leap_trained_epochs": min(leap["epoch"] + 40 * 25, 10000),  # patience 40 checks, one every 25 epochs
    }
    if ds == "arxiv":
        r["pgj_tower"] = rc.measure(ds, "sbert", seed)
    print(f"{ds} seed {seed}: DEAL best {r['deal_best_seconds']:.1f}s, grid {r['deal_grid_seconds']:.1f}s; "
          f"LEAP best {t_leap:.1f}s (best epoch {leap['epoch']})", flush=True)
    return r
