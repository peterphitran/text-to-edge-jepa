"""Popularity baseline on Table 1's exact splits: score each candidate by its observed degree.

Reports MRR overall and by the existing endpoint's observed degree, in the same buckets as
run_degree_breakdown.py, so the two can be compared row for row. Ties count half, as in pgj.metrics.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from scripts.run_degree_breakdown import BUCKETS, DATASETS, bucket_label, reciprocal_ranks


def main() -> None:
    results: dict = {}
    for ds in DATASETS:
        num_nodes, edges, _, _ = load_tag_dataset(ds, text_encoder="sbert")
        degs, rrs = [], []
        for seed in [0, 1, 2]:
            sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
            rng = np.random.default_rng(seed + 99)
            cap = 3000
            if len(sp.val_new_old) > cap:
                rng.choice(len(sp.val_new_old), size=cap, replace=False)  # keep the RNG stream identical to Table 1
            test_no = sp.test_new_old[rng.choice(len(sp.test_new_old), size=cap, replace=False)] if len(sp.test_new_old) > cap else sp.test_new_old
            test_negs = sample_eval_negatives(test_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
            pop = np.log1p(sp.obs_deg.astype(np.float64))
            degs.append(sp.obs_deg[test_no[:, 0]])
            rrs.append(reciprocal_ranks(pop[test_no[:, 0]], pop[test_negs]))
        deg, rr = np.concatenate(degs), np.concatenate(rrs)
        table = {"overall": {"Popularity": float(rr.mean()), "n_edges": int(len(deg))}}
        for lo, hi in BUCKETS:
            mask = (deg >= lo) & (deg <= hi)
            if mask.any():
                table[bucket_label(lo, hi)] = {"Popularity": float(rr[mask].mean()), "n_edges": int(mask.sum())}
        results[ds] = table
    Path("outputs/popularity_baseline.json").write_text(json.dumps(results, indent=2))

    prev = json.loads(Path("outputs/degree_breakdown.json").read_text())
    for ds in DATASETS:
        print(f"\n{ds.upper()}: MRR by existing node's observed degree")
        print(f"  {'degree':>8} {'edges':>6} {'popularity':>10} {'text':>6} {'map':>6} {'fused':>6}")
        for b, row in results[ds].items():
            p = prev[ds][b]
            assert p["n_edges"] == row["n_edges"], (ds, b)
            print(f"  {b:>8} {row['n_edges']:>6} {row['Popularity']:>10.3f} {p['Text-Cosine']:>6.3f} {p['Map (pure)']:>6.3f} {p['Map + text (fused)']:>6.3f}")


if __name__ == "__main__":
    main()
