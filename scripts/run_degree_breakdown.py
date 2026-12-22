"""Cold-start MRR broken down by the observed degree of the existing endpoint, on native graphs.

Uses Table 1's exact splits and negatives. For each test edge (u existing, v new), the reciprocal
rank of u among v's candidates is recorded for Text-Cosine, SIGReg-JEPA v2 pure, and SIGReg-JEPA v2
Bayes, then grouped by u's degree in the observed graph. Ranks follow pgj.metrics (ties count half).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from pgj.alignment import fit_gcv_ridge_aligner
from pgj.baselines import score_text_cosine
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import TIE_ATOL, evaluate_link_ranking
from pgj.struct_jepa import train_sigreg_struct_jepa

DATASETS = ["cora", "citeseer", "pubmed", "wikics"]
BUCKETS = [(0, 0), (1, 1), (2, 3), (4, 7), (8, 15), (16, 10**9)]


def reciprocal_ranks(pos: np.ndarray, neg: np.ndarray) -> np.ndarray:
    diff = neg - pos[:, None]
    greater = (diff > TIE_ATOL).sum(axis=1)
    equal = (np.abs(diff) <= TIE_ATOL).sum(axis=1)
    return 1.0 / (1.0 + greater + 0.5 * equal)


def bucket_label(lo: int, hi: int) -> str:
    return str(lo) if lo == hi else (f"{lo}+" if hi >= 10**9 else f"{lo}-{hi}")


def main() -> None:
    results: dict = {}
    for ds in DATASETS:
        num_nodes, edges, t_emb, _ = load_tag_dataset(ds, text_encoder="sbert")
        per_edge: dict[str, list[np.ndarray]] = {"deg": [], "Text-Cosine": [], "Map (pure)": [], "Map + text (fused)": []}
        for seed in [0, 1, 2]:
            sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
            rng = np.random.default_rng(seed + 99)
            cap = 3000
            val_no = sp.val_new_old[rng.choice(len(sp.val_new_old), size=cap, replace=False)] if len(sp.val_new_old) > cap else sp.val_new_old
            test_no = sp.test_new_old[rng.choice(len(sp.test_new_old), size=cap, replace=False)] if len(sp.test_new_old) > cap else sp.test_new_old
            val_negs = sample_eval_negatives(val_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=200, seed=seed + 500)
            test_negs = sample_eval_negatives(test_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
            non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]

            s_sig = train_sigreg_struct_jepa(
                num_nodes, sp.obs_edges, sp.obs_nodes, dim=128, ppr_alpha=0.85, max_steps=8, epochs=120,
                sigreg_weight=0.05, lr=3e-2, seed=seed, uniform_reg=True, num_slices=128, max_steps_per_epoch=16,
            )
            al, _ = fit_gcv_ridge_aligner(s_sig[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso, polar=True)
            best_tau, best_v = 3.0, -1.0
            for tau0 in [0.1, 0.5, 1.5, 3.0, 8.0, 20.0]:
                v = evaluate_link_ranking(*al.score_new_old_bayes_fused(s_sig, t_emb, sp.obs_deg, sp.obs_nodes, val_no, val_negs, tau0=tau0, seed=seed))["mrr"]
                if v > best_v:
                    best_tau, best_v = tau0, v

            per_edge["deg"].append(sp.obs_deg[test_no[:, 0]])
            per_edge["Text-Cosine"].append(reciprocal_ranks(*score_text_cosine(t_emb, test_no, test_negs, 1, 0)))
            per_edge["Map (pure)"].append(reciprocal_ranks(*al.score_new_old(s_sig, t_emb, test_no, test_negs)))
            per_edge["Map + text (fused)"].append(reciprocal_ranks(
                *al.score_new_old_bayes_fused(s_sig, t_emb, sp.obs_deg, sp.obs_nodes, test_no, test_negs, tau0=best_tau, seed=seed)
            ))
            print(f"{ds} seed {seed} done", flush=True)

        deg = np.concatenate(per_edge["deg"])
        rr = {m: np.concatenate(v) for m, v in per_edge.items() if m != "deg"}
        table = {"overall": {m: float(v.mean()) for m, v in rr.items()} | {"n_edges": int(len(deg))}}
        for lo, hi in BUCKETS:
            mask = (deg >= lo) & (deg <= hi)
            if mask.sum() == 0:
                continue
            table[bucket_label(lo, hi)] = {m: float(v[mask].mean()) for m, v in rr.items()} | {"n_edges": int(mask.sum())}
        results[ds] = table
        print(f"\n{ds.upper()} SBERT: MRR by the existing node's observed degree (3 seeds pooled)")
        print(f"  {'degree':>8} {'edges':>7} {'text':>7} {'map':>7} {'fused':>7}  map/text")
        for b, row in table.items():
            print(f"  {b:>8} {row['n_edges']:>7} {row['Text-Cosine']:>7.3f} {row['Map (pure)']:>7.3f} {row['Map + text (fused)']:>7.3f}  {row['Map (pure)'] / row['Text-Cosine']:.2f}", flush=True)
        Path("outputs/degree_breakdown.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
