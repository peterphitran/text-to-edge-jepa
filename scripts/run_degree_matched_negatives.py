"""Degree-matched negatives: does the map still beat text when popularity cannot help?

Table 1's exact splits and trained SIGReg-JEPA v2 maps. For each test edge (u existing, v new),
100 negatives are drawn from the observed nodes whose observed degree is closest to u's (a window of
at least 300 nodes in degree order), excluding v's true neighbors. 100 uniformly random negatives
are scored alongside for reference. MRR is reported overall and by u's observed degree.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from pgj.alignment import fit_gcv_ridge_aligner
from pgj.baselines import score_text_cosine
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import evaluate_link_ranking
from pgj.struct_jepa import train_sigreg_struct_jepa
from scripts.run_degree_breakdown import BUCKETS, DATASETS, bucket_label, reciprocal_ranks

K = 100
WINDOW = 3 * K


def degree_matched_negatives(
    pos: np.ndarray, obs_nodes: np.ndarray, obs_deg: np.ndarray, all_adj: list[set[int]], seed: int
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    order = obs_nodes[np.argsort(obs_deg[obs_nodes], kind="stable")]
    sorted_deg = obs_deg[order]
    out = np.empty((len(pos), K), dtype=np.int64)
    for i, (u, v) in enumerate(pos):
        d = obs_deg[u]
        lo, hi = np.searchsorted(sorted_deg, d, "left"), np.searchsorted(sorted_deg, d, "right")
        while hi - lo < WINDOW and (lo > 0 or hi < len(order)):
            # grow toward whichever side has the closer degree
            left_gap = d - sorted_deg[lo - 1] if lo > 0 else np.inf
            right_gap = sorted_deg[hi] - d if hi < len(order) else np.inf
            if left_gap <= right_gap:
                lo -= 1
            else:
                hi += 1
        pool = order[lo:hi]
        forbidden = all_adj[int(v)]
        pool = pool[[(int(n) != int(u)) and (int(n) != int(v)) and (int(n) not in forbidden) for n in pool]]
        out[i] = rng.choice(pool, size=K, replace=len(pool) < K)
    return out


def main() -> None:
    results: dict = {}
    for ds in DATASETS:
        num_nodes, edges, t_emb, _ = load_tag_dataset(ds, text_encoder="sbert")
        acc: dict[str, list[np.ndarray]] = {}
        degs, neg_deg_gap = [], []
        for seed in [0, 1, 2]:
            sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
            rng = np.random.default_rng(seed + 99)
            cap = 3000
            val_no = sp.val_new_old[rng.choice(len(sp.val_new_old), size=cap, replace=False)] if len(sp.val_new_old) > cap else sp.val_new_old
            test_no = sp.test_new_old[rng.choice(len(sp.test_new_old), size=cap, replace=False)] if len(sp.test_new_old) > cap else sp.test_new_old
            val_negs = sample_eval_negatives(val_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=200, seed=seed + 500)
            neg_sets = {
                "random": sample_eval_negatives(test_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=K, seed=seed + 1000),
                "matched": degree_matched_negatives(test_no, sp.obs_nodes, sp.obs_deg, sp.all_adj, seed + 2000),
            }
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

            pop = np.log1p(sp.obs_deg.astype(np.float64))
            degs.append(sp.obs_deg[test_no[:, 0]])
            m_negs = neg_sets["matched"]
            neg_deg_gap.append(np.abs(np.log1p(sp.obs_deg[m_negs]).mean(1) - np.log1p(sp.obs_deg[test_no[:, 0]])))
            for nk, negs in neg_sets.items():
                scores = {
                    "Popularity": (pop[test_no[:, 0]], pop[negs]),
                    "Text-Cosine": score_text_cosine(t_emb, test_no, negs, 1, 0),
                    "Map (pure)": al.score_new_old(s_sig, t_emb, test_no, negs),
                    "Map + text (fused)": al.score_new_old_bayes_fused(s_sig, t_emb, sp.obs_deg, sp.obs_nodes, test_no, negs, tau0=best_tau, seed=seed),
                }
                for mname, sc in scores.items():
                    acc.setdefault(f"{nk}|{mname}", []).append(reciprocal_ranks(*sc))
            print(f"{ds} seed {seed} done", flush=True)

        deg = np.concatenate(degs)
        rr = {k: np.concatenate(v) for k, v in acc.items()}
        table = {}
        for b, mask in [("overall", np.ones(len(deg), bool))] + [
            (bucket_label(lo, hi), (deg >= lo) & (deg <= hi)) for lo, hi in BUCKETS
        ]:
            if mask.any():
                table[b] = {k: float(v[mask].mean()) for k, v in rr.items()} | {"n_edges": int(mask.sum())}
        table["_mean_abs_logdeg_gap_matched"] = float(np.concatenate(neg_deg_gap).mean())
        results[ds] = table
        print(f"\n{ds.upper()} SBERT, {K} negatives (3 seeds pooled); mean |log-degree gap| of matched negatives: {table['_mean_abs_logdeg_gap_matched']:.3f}")
        print(f"  {'degree':>8} {'edges':>6} | {'random: pop':>11} {'text':>6} {'map':>6} {'fused':>6} | {'matched: pop':>12} {'text':>6} {'map':>6} {'fused':>6}")
        for b, row in table.items():
            if b.startswith("_"):
                continue
            r = [row[f"random|{m}"] for m in ["Popularity", "Text-Cosine", "Map (pure)", "Map + text (fused)"]]
            m = [row[f"matched|{m}"] for m in ["Popularity", "Text-Cosine", "Map (pure)", "Map + text (fused)"]]
            print(f"  {b:>8} {row['n_edges']:>6} | {r[0]:>11.3f} {r[1]:>6.3f} {r[2]:>6.3f} {r[3]:>6.3f} | {m[0]:>12.3f} {m[1]:>6.3f} {m[2]:>6.3f} {m[3]:>6.3f}", flush=True)
        Path("outputs/degree_matched_negatives.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
