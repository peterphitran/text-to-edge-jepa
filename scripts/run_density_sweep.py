"""Does the structural map's advantage over text shrink as the observed graph gets sparser?

On WikiCS (SBERT), keep Table 1's node splits and test edges fixed, randomly keep a fraction of the
observed training edges, and rerun SIGReg-JEPA v2 and Spectral-PPR v2 (GCV-Ridge-Polar, pure and
Bayes) at each density. Text-Cosine does not depend on edges and is the reference.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

from pgj.alignment import fit_gcv_ridge_aligner
from pgj.baselines import score_text_cosine
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import evaluate_link_ranking
from pgj.struct_jepa import compute_spectral_struct_jepa, train_sigreg_struct_jepa

KEEP = [1.0, 0.5, 0.25, 0.1, 0.05]


def main() -> None:
    num_nodes, edges, t_emb, _ = load_tag_dataset("wikics", text_encoder="sbert")
    runs: dict[float, list[dict]] = {f: [] for f in KEEP}
    for seed in [0, 1, 2]:
        sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
        rng = np.random.default_rng(seed + 99)
        cap = 3000
        val_no = sp.val_new_old[rng.choice(len(sp.val_new_old), size=cap, replace=False)] if len(sp.val_new_old) > cap else sp.val_new_old
        test_no = sp.test_new_old[rng.choice(len(sp.test_new_old), size=cap, replace=False)] if len(sp.test_new_old) > cap else sp.test_new_old
        val_negs = sample_eval_negatives(val_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=200, seed=seed + 500)
        test_negs = sample_eval_negatives(test_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
        text = evaluate_link_ranking(*score_text_cosine(t_emb, test_no, test_negs, 1, 0))

        for f in KEEP:
            t0 = time.time()
            keep_rng = np.random.default_rng(10_000 + seed)
            obs_edges = sp.obs_edges if f == 1.0 else sp.obs_edges[keep_rng.random(len(sp.obs_edges)) < f]
            obs_deg = np.zeros(num_nodes, dtype=np.int64)
            np.add.at(obs_deg, obs_edges[:, 0], 1)
            np.add.at(obs_deg, obs_edges[:, 1], 1)
            non_iso = np.where(obs_deg[sp.obs_nodes] > 0)[0]
            r = {
                "Text-Cosine": text,
                "_mean_obs_degree": float(obs_deg[sp.obs_nodes].mean()),
                "_isolated_frac": float(np.mean(obs_deg[sp.obs_nodes] == 0)),
            }
            encoders = {
                "SIGReg-JEPA v2": train_sigreg_struct_jepa(
                    num_nodes, obs_edges, sp.obs_nodes, dim=128, ppr_alpha=0.85, max_steps=8, epochs=120,
                    sigreg_weight=0.05, lr=3e-2, seed=seed, uniform_reg=True, num_slices=128, max_steps_per_epoch=16,
                ),
                "Spectral-PPR v2": compute_spectral_struct_jepa(num_nodes, obs_edges, sp.obs_nodes, dim=128, mode="ppr")[0],
            }
            for name, s_emb in encoders.items():
                al, _ = fit_gcv_ridge_aligner(s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso, polar=True)
                best_tau, best_v = 3.0, -1.0
                for tau0 in [0.1, 0.5, 1.5, 3.0, 8.0, 20.0]:
                    v = evaluate_link_ranking(*al.score_new_old_bayes_fused(s_emb, t_emb, obs_deg, sp.obs_nodes, val_no, val_negs, tau0=tau0, seed=seed))["mrr"]
                    if v > best_v:
                        best_tau, best_v = tau0, v
                r[f"{name} [Pure]"] = evaluate_link_ranking(*al.score_new_old(s_emb, t_emb, test_no, test_negs))
                r[f"{name} [Bayes]"] = evaluate_link_ranking(
                    *al.score_new_old_bayes_fused(s_emb, t_emb, obs_deg, sp.obs_nodes, test_no, test_negs, tau0=best_tau, seed=seed)
                )
            runs[f].append(r)
            print(f"seed {seed} keep {f}: mean degree {r['_mean_obs_degree']:.1f} ({time.time() - t0:.0f}s)", flush=True)

    results = {}
    print("\nWIKICS SBERT density sweep (3 seeds, 500 negatives, test edges fixed)")
    for f in KEEP:
        agg = {}
        for m in runs[f][0]:
            if m.startswith("_"):
                agg[m] = float(np.mean([r[m] for r in runs[f]]))
            else:
                agg[m] = {k: {"mean": float(np.mean([r[m][k] for r in runs[f]])), "std": float(np.std([r[m][k] for r in runs[f]]))}
                          for k in ["mrr", "hits10", "auc"]}
        results[str(f)] = agg
        print(f"\n keep {f:.2f} | mean observed degree {agg['_mean_obs_degree']:.1f} | isolated {agg['_isolated_frac']:.0%}")
        for m, a in agg.items():
            if not m.startswith("_"):
                print(f"   {m:<26} MRR={a['mrr']['mean']:.3f}±{a['mrr']['std']:.3f}  AUC={a['auc']['mean']:.3f}", flush=True)
    Path("outputs/density_sweep_wikics.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
