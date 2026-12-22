"""Fully crossed Architecture x View control, including the missing EmbTable + BadView cell.

Every cell runs through train_matched_view_control for exactly 480 optimizer steps, with the
same splits, negatives, and pure-Q scoring as Part 2 of run_subspace_and_matched_factorial.py.
Two training settings are crossed with the views: the EmbGCN factorial's (lr 1e-2, SIGReg
weight 0.15) and SIGReg v2's (lr 3e-2, weight 0.05). Each trained encoder is scored with and
without SIGReg v2's post-training degree-smoothed propagation step. The original EmbTable +
GoodView cell (train_sigreg_struct_jepa) is rerun as a reproduction check, and the good-view
cells are also run with SIGReg on uniformly sampled nodes, as that trainer does (the bad view
already regularizes a uniform node sample).
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp_lib

from pgj.alignment import PlatonicAligner
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import evaluate_link_ranking, mutual_knn_alignment
from pgj.struct_jepa import train_matched_view_control, train_sigreg_struct_jepa

SETTINGS = {"factorial": {"lr": 1e-2, "sigreg_weight": 0.15}, "v2": {"lr": 3e-2, "sigreg_weight": 0.05}}


def degree_smooth(emb: np.ndarray, obs_edges: np.ndarray, obs_nodes: np.ndarray) -> np.ndarray:
    """The post-training propagation step of train_sigreg_struct_jepa, applied to any encoder."""
    num_nodes = emb.shape[0]
    n_obs = len(obs_nodes)
    loc = np.full(num_nodes, -1, dtype=np.int64)
    loc[obs_nodes] = np.arange(n_obs)
    u, v = loc[obs_edges[:, 0]], loc[obs_edges[:, 1]]
    adj = sp_lib.csr_matrix(
        (np.ones(2 * len(u), dtype=np.float64), (np.concatenate([u, v]), np.concatenate([v, u]))), shape=(n_obs, n_obs)
    )
    deg = np.asarray(adj.sum(axis=1)).reshape(-1)
    iso = deg == 0
    z = emb[obs_nodes].copy()
    z[iso] = 0.0
    mean_deg = float(np.mean(deg[~iso])) if np.any(~iso) else 1.0
    z_s = 0.5 * z + 0.5 * (sp_lib.diags(1.0 / (deg + mean_deg + 1e-12)) @ adj @ z)
    z_s[iso] = 0.0
    out = np.zeros_like(emb)
    out[obs_nodes] = z_s
    return out


def main() -> None:
    out_path = Path("outputs/embtable_view_control.json")
    results: dict = {}
    for ds in ["cora", "wikics"]:
        num_nodes, edges, t_emb, _ = load_tag_dataset(ds, text_encoder="sbert")
        runs = []
        for seed in [0, 1, 2]:
            t0 = time.time()
            sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
            rng = np.random.default_rng(seed + 99)
            test_no = (
                sp.test_new_old[rng.choice(len(sp.test_new_old), size=3000, replace=False)]
                if len(sp.test_new_old) > 3000
                else sp.test_new_old
            )
            test_negs = sample_eval_negatives(test_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
            non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]
            sub_ids = sp.obs_nodes[rng.choice(non_iso, size=min(500, len(non_iso)), replace=False)]

            encoders = {}
            for s_name, cfg in SETTINGS.items():
                for arch, arch_lbl in [("emb_table", "EmbTable"), ("emb_gcn", "EmbGCN")]:
                    for view in ["bad", "good"]:
                        encoders[f"{arch_lbl} + {view.capitalize()}View [{s_name}]"] = train_matched_view_control(
                            num_nodes, sp.obs_edges, sp.obs_nodes, arch=arch, view=view, dim=128,
                            epochs=120, steps_per_epoch=4, seed=seed, **cfg,
                        )
            for arch, arch_lbl in [("emb_table", "EmbTable"), ("emb_gcn", "EmbGCN")]:
                encoders[f"{arch_lbl} + GoodView [v2 + uniform-node SIGReg]"] = train_matched_view_control(
                    num_nodes, sp.obs_edges, sp.obs_nodes, arch=arch, view="good", dim=128,
                    epochs=120, steps_per_epoch=4, seed=seed, uniform_reg=True, **SETTINGS["v2"],
                )
            encoders["EmbTable + GoodView [original SIGReg v2 trainer]"] = train_sigreg_struct_jepa(
                num_nodes, sp.obs_edges, sp.obs_nodes, dim=128,
                ppr_alpha=0.85, max_steps=8, epochs=60, sigreg_weight=0.05, lr=3e-2, seed=seed,
                uniform_reg=True, num_slices=128, max_steps_per_epoch=8,
            )

            run_r = {}
            for name, emb in encoders.items():
                # The original trainer already smooths internally, so it is scored only as is.
                variants = {name: emb} if "original" in name else {
                    f"{name} no-smooth": emb,
                    f"{name} +smooth": degree_smooth(emb, sp.obs_edges, sp.obs_nodes),
                }
                for v_name, s_emb in variants.items():
                    al = PlatonicAligner.fit(
                        s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso,
                        mode="stiefel", text_whiten=False, struct_whiten=False, l2_norm=True,
                    )
                    met = evaluate_link_ranking(*al.score_new_old(s_emb, t_emb, test_no, test_negs))
                    met["mknn10"] = mutual_knn_alignment(
                        al.transform_struct(s_emb[sub_ids]), al.project_text(t_emb[sub_ids]), k=10
                    )
                    run_r[v_name] = met
            runs.append(run_r)
            print(f"{ds} seed {seed} done in {time.time() - t0:.0f}s", flush=True)

        agg = {}
        for m in runs[0]:
            agg[m] = {
                k: {"mean": float(np.mean([r[m][k] for r in runs])), "std": float(np.std([r[m][k] for r in runs]))}
                for k in runs[0][m]
            }
        results[ds] = agg
        print(f"\n{ds.upper()} SBERT (3 seeds, pure Q, 480 steps)")
        for m, a in agg.items():
            print(f"  {m:<62} MRR={a['mrr']['mean']:.3f}±{a['mrr']['std']:.3f}  AUC={a['auc']['mean']:.3f}", flush=True)
        out_path.write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
