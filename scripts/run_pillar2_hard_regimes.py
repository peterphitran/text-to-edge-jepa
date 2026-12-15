"""Pillar 2 Hard Real-World Regimes:
  2A: Real Heterophilic Graphs (Roman-empire, Amazon-ratings, Questions) with Signed + Bilevel Predictor JEPA
  2B: Zero-Pair (m = 0) Unpaired Geometric Alignment + Low-Anchor Scaling Curve (m = 0, 16, 32, 64, 128, 256, all)
  2C: Cross-Graph Platonic Hub Transfer (disjoint graphs sharing a frozen text encoder)
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
from torch_geometric.datasets import HeterophilousGraphDataset

from pgj.alignment import (
    PlatonicAligner,
    fit_learned_link_operator,
    fit_subspace_stiefel_aligner,
)
from pgj.baselines import score_text_cosine, train_and_score_supervised_mlp
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import evaluate_link_ranking, mutual_knn_alignment
from pgj.struct_jepa import (
    compute_spectral_struct_jepa,
    train_bilevel_sigreg_predictor_jepa,
)
from pgj.unpaired import fit_unpaired_geometric_aligner


def load_pyg_heterophilic(name: str) -> tuple[int, np.ndarray, np.ndarray, float]:
    d = HeterophilousGraphDataset(root="data/pyg_het", name=name)[0]
    ei = d.edge_index.detach().cpu().numpy()
    hom = float((d.y[ei[0]] == d.y[ei[1]]).float().mean())
    u = np.minimum(ei[0], ei[1])
    v = np.maximum(ei[0], ei[1])
    mask = u != v
    edges = np.unique(np.stack([u[mask], v[mask]], axis=1), axis=0)
    x = d.x.detach().cpu().float().numpy()
    return int(d.num_nodes), edges, x, hom


def run_exp_2a_heterophilic(seeds: list[int] = [0, 1, 2], dim: int = 64, max_eval: int = 3000) -> dict:
    print("\n================ EXP 2A: REAL HETEROPHILIC GRAPHS ================", flush=True)
    out = {}
    for name in ["Roman-empire", "Amazon-ratings"]:
        num_nodes, edges, x_emb, hom = load_pyg_heterophilic(name)
        print(f"\n--- {name} (N={num_nodes}, E={len(edges)}, d={x_emb.shape[1]}, homophily={hom:.3f}) ---", flush=True)
        seed_runs = []
        for seed in seeds:
            split = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
            rng = np.random.default_rng(seed + 99)
            test_no = split.test_new_old
            test_nn = split.test_new_new
            if len(test_no) > max_eval:
                test_no = test_no[rng.choice(len(test_no), size=max_eval, replace=False)]
            if len(test_nn) > max_eval:
                test_nn = test_nn[rng.choice(len(test_nn), size=max_eval, replace=False)]

            no_negs = sample_eval_negatives(test_no, split.obs_nodes, split.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
            nn_negs = sample_eval_negatives(test_nn, split.test_nodes, split.all_adj, 0, 1, num_neg=500, seed=seed + 2000)
            non_iso = np.where(split.obs_deg[split.obs_nodes] > 0)[0]

            r: dict = {}
            r["Text-Cosine"] = {
                "no": evaluate_link_ranking(*score_text_cosine(x_emb, test_no, no_negs, 1, 0)),
                "nn": evaluate_link_ranking(*score_text_cosine(x_emb, test_nn, nn_negs, 0, 1)),
            }

            mlp_no, mlp_nn = train_and_score_supervised_mlp(
                x_emb, split.obs_nodes, split.obs_edges, test_no, no_negs, test_nn, nn_negs,
                out_dim=dim, epochs=120, seed=seed,
            )
            r["Sup-MLP-Link"] = {
                "no": evaluate_link_ranking(*mlp_no),
                "nn": evaluate_link_ranking(*mlp_nn),
            }

            # 1. Identity-predictor JEPA (algebraic positive eigenvalues only)
            s_id, _ = compute_spectral_struct_jepa(num_nodes, split.obs_edges, split.obs_nodes, dim=dim, mode="adj", signed=False)
            al_id = PlatonicAligner.fit(s_id[split.obs_nodes], x_emb[split.obs_nodes], non_iso, mode="stiefel", text_whiten=False, l2_norm=True)
            r["Platonic-Identity (pos eigs)"] = {
                "no": evaluate_link_ranking(*al_id.score_new_old(s_id, x_emb, test_no, no_negs)),
                "nn": evaluate_link_ranking(*al_id.score_new_new(x_emb, test_nn, nn_negs)),
            }

            # 2. Signed Spectral JEPA (top-|lambda| modes + learned signed predictor P_S)
            s_sig, eig_sig = compute_spectral_struct_jepa(num_nodes, split.obs_edges, split.obs_nodes, dim=dim, mode="adj", signed=True)
            s_norm = s_sig / (np.linalg.norm(s_sig, axis=1, keepdims=True) + 1e-12)
            p_s = fit_learned_link_operator(s_norm, split.obs_edges, ridge=1.0)
            al_sig = PlatonicAligner.fit(
                s_sig[split.obs_nodes], x_emb[split.obs_nodes], non_iso,
                mode="stiefel", text_whiten=False, l2_norm=True, link_op=p_s,
            )
            r["Platonic-Signed + P_S"] = {
                "no": evaluate_link_ranking(*al_sig.score_new_old(s_sig, x_emb, test_no, no_negs)),
                "nn": evaluate_link_ranking(*al_sig.score_new_new(x_emb, test_nn, nn_negs)),
                "no_bayes": evaluate_link_ranking(
                    *al_sig.score_new_old_bayes_fused(s_sig, x_emb, split.obs_deg, split.obs_nodes, test_no, no_negs, tau0=3.0, seed=seed)
                ),
                "n_neg_eigs": int(np.sum(eig_sig < 0)),
            }

            # 3. Neural Bilevel SIGReg + P*(Z) Predictor-JEPA (zero negative edges!)
            s_neu, p_neu = train_bilevel_sigreg_predictor_jepa(
                num_nodes, split.obs_edges, split.obs_nodes, dim=dim, epochs=120, seed=seed
            )
            al_neu = PlatonicAligner.fit(
                s_neu[split.obs_nodes], x_emb[split.obs_nodes], non_iso,
                mode="stiefel", text_whiten=False, l2_norm=True, link_op=p_neu,
            )
            r["Platonic-Neural-SIGReg+P*"] = {
                "no": evaluate_link_ranking(*al_neu.score_new_old(s_neu, x_emb, test_no, no_negs)),
                "nn": evaluate_link_ranking(*al_neu.score_new_new(x_emb, test_nn, nn_negs)),
                "no_bayes": evaluate_link_ranking(
                    *al_neu.score_new_old_bayes_fused(s_neu, x_emb, split.obs_deg, split.obs_nodes, test_no, no_negs, tau0=3.0, seed=seed)
                ),
            }
            seed_runs.append(r)

        agg = {}
        for m in seed_runs[0]:
            agg[m] = {}
            for reg in ["no", "nn", "no_bayes"]:
                if reg in seed_runs[0][m]:
                    agg[m][reg] = {
                        met: {
                            "mean": float(np.nanmean([sr[m][reg][met] for sr in seed_runs])),
                            "std": float(np.nanstd([sr[m][reg][met] for sr in seed_runs])),
                        }
                        for met in ["mrr", "hits10", "auc"]
                    }
            if "n_neg_eigs" in seed_runs[0][m]:
                agg[m]["n_neg_eigs"] = float(np.mean([sr[m]["n_neg_eigs"] for sr in seed_runs]))
            no_s = agg[m]["no"]
            nn_s = agg[m]["nn"]
            extra = f" | Bayes NO MRR={agg[m]['no_bayes']['mrr']['mean']:.3f} AUC={agg[m]['no_bayes']['auc']['mean']:.3f}" if "no_bayes" in agg[m] else ""
            print(
                f"  {m:<30} | NO MRR={no_s['mrr']['mean']:.3f} H@10={no_s['hits10']['mean']:.3f} AUC={no_s['auc']['mean']:.3f} "
                f"| NN MRR={nn_s['mrr']['mean']:.3f} AUC={nn_s['auc']['mean']:.3f}{extra}",
                flush=True,
            )
        out[name] = {"homophily": hom, "results": agg}
    return out


def run_exp_2b_zero_pair_and_anchors(seeds: list[int] = [0, 1, 2], max_eval: int = 3000) -> dict:
    print("\n================ EXP 2B: ZERO-PAIR (m=0) & ANCHOR SCALING ================", flush=True)
    out = {}
    for ds, enc, r_unpaired in [
        ("cora", "llmgpt_text-embedding-3-large", 16),
        ("cora", "sbert", 16),
        ("wikics", "llmicl_primary", 16),
        ("wikics", "sbert", 16),
    ]:
        num_nodes, edges, t_emb, _ = load_tag_dataset(ds, text_encoder=enc)
        print(f"\n--- {ds.upper()} ({enc}, unpaired r={r_unpaired}) ---", flush=True)
        seed_runs = []
        for seed in seeds:
            split = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
            rng = np.random.default_rng(seed + 99)
            test_no = split.test_new_old
            if len(test_no) > max_eval:
                test_no = test_no[rng.choice(len(test_no), size=max_eval, replace=False)]
            no_negs = sample_eval_negatives(test_no, split.obs_nodes, split.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
            non_iso = np.where(split.obs_deg[split.obs_nodes] > 0)[0]

            s_ppr, _ = compute_spectral_struct_jepa(num_nodes, split.obs_edges, split.obs_nodes, dim=128, mode="ppr")

            r_seed: dict = {}
            # Chance baseline: random orthogonal Q in O(r)
            al_zero, gw_info = fit_unpaired_geometric_aligner(
                s_ppr[split.obs_nodes], t_emb[split.obs_nodes], non_iso,
                subspace_dim=r_unpaired, num_landmarks=100, num_restarts=10, refine_iters=15, seed=seed,
            )
            # Random rotation control in the EXACT same r-dim subspace
            q_rand, _ = np.linalg.qr(rng.normal(size=(r_unpaired, r_unpaired)))
            al_rand = PlatonicAligner(
                text_whitener=al_zero.text_whitener,
                struct_whitener=al_zero.struct_whitener,
                Q=q_rand,
                link_op=al_zero.link_op,
                l2_norm=True,
                mode="stiefel",
            )
            r_seed["Random-Q (chance)"] = evaluate_link_ranking(*al_rand.score_new_old(s_ppr, t_emb, test_no, no_negs))
            r_seed["Zero-Pair GW (m=0)"] = evaluate_link_ranking(*al_zero.score_new_old(s_ppr, t_emb, test_no, no_negs))

            # Oracle ceiling in the exact same r-dim subspace (all anchors)
            al_r_all = fit_subspace_stiefel_aligner(
                s_ppr[split.obs_nodes], t_emb[split.obs_nodes], non_iso, subspace_dim=r_unpaired
            )
            r_seed[f"Subspace-All (r={r_unpaired})"] = evaluate_link_ranking(*al_r_all.score_new_old(s_ppr, t_emb, test_no, no_negs))

            # Anchor scaling curve
            for m in [16, 32, 64, 128, 256]:
                if m < len(non_iso):
                    anc = rng.choice(non_iso, size=m, replace=False)
                    al_m = fit_subspace_stiefel_aligner(s_ppr[split.obs_nodes], t_emb[split.obs_nodes], anc)
                    r_seed[f"Anchors m={m}"] = evaluate_link_ranking(*al_m.score_new_old(s_ppr, t_emb, test_no, no_negs))

            # Full 128-dim all anchors
            al_full = PlatonicAligner.fit(
                s_ppr[split.obs_nodes], t_emb[split.obs_nodes], non_iso, mode="stiefel", text_whiten=False, l2_norm=True
            )
            r_seed["Full-128 All Anchors"] = evaluate_link_ranking(*al_full.score_new_old(s_ppr, t_emb, test_no, no_negs))
            seed_runs.append(r_seed)

        agg = {}
        for k_name in seed_runs[0]:
            agg[k_name] = {
                met: {
                    "mean": float(np.nanmean([sr[k_name][met] for sr in seed_runs])),
                    "std": float(np.nanstd([sr[k_name][met] for sr in seed_runs])),
                }
                for met in ["mrr", "hits10", "auc"]
            }
            print(
                f"  {k_name:<24} | NO MRR={agg[k_name]['mrr']['mean']:.3f}+/-{agg[k_name]['mrr']['std']:.3f} "
                f"| H@10={agg[k_name]['hits10']['mean']:.3f} | AUC={agg[k_name]['auc']['mean']:.3f}",
                flush=True,
            )
        out[f"{ds}:{enc}"] = agg
    return out


def run_exp_2c_cross_graph_transfer(seeds: list[int] = [0, 1, 2]) -> dict:
    print("\n================ EXP 2C: CROSS-GRAPH PLATONIC HUB TRANSFER ================", flush=True)
    # Fit Q_A purely on Source Graph A (zero Target Graph B edges/nodes seen!),
    # apply Q_A zero-shot to Target Graph B's New-to-New cold-start links,
    # and compare against raw Text-Cosine and Target-fitted Q_B!
    out = {}
    pairs = [
        ("cora", "citeseer", "sbert"),
        ("citeseer", "cora", "sbert"),
        ("wikics", "cora", "sbert"),
        ("cora", "wikics", "sbert"),
        ("cora", "citeseer", "llmgpt_text-embedding-3-large"),
        ("wikics", "cora", "llmgpt_text-embedding-3-large"),
    ]
    for src_ds, tgt_ds, enc in pairs:
        n_src, e_src, t_src, _ = load_tag_dataset(src_ds, text_encoder=enc)
        n_tgt, e_tgt, t_tgt, _ = load_tag_dataset(tgt_ds, text_encoder=enc)

        seed_runs = []
        for seed in seeds:
            # Fit Q_src on full observed split of Source Graph A
            sp_src = make_cold_start_split(n_src, e_src, obs_frac=0.85, val_frac=0.05, seed=seed)
            non_iso_src = np.where(sp_src.obs_deg[sp_src.obs_nodes] > 0)[0]
            s_src, _ = compute_spectral_struct_jepa(n_src, sp_src.obs_edges, sp_src.obs_nodes, dim=64, mode="ppr")
            al_src = PlatonicAligner.fit(
                s_src[sp_src.obs_nodes], t_src[sp_src.obs_nodes], non_iso_src,
                mode="stiefel", text_whiten=False, l2_norm=True,
            )

            # Evaluate zero-shot on Target Graph B held-out test links (zero B edges used by al_src!)
            sp_tgt = make_cold_start_split(n_tgt, e_tgt, obs_frac=0.70, val_frac=0.15, seed=seed)
            rng = np.random.default_rng(seed + 99)
            test_nn = sp_tgt.test_new_new
            if len(test_nn) > 2000:
                test_nn = test_nn[rng.choice(len(test_nn), size=2000, replace=False)]
            nn_negs = sample_eval_negatives(test_nn, sp_tgt.test_nodes, sp_tgt.all_adj, 0, 1, num_neg=500, seed=seed + 2000)

            # Target-fitted Q_tgt oracle (uses Target Graph B edges)
            non_iso_tgt = np.where(sp_tgt.obs_deg[sp_tgt.obs_nodes] > 0)[0]
            s_tgt, _ = compute_spectral_struct_jepa(n_tgt, sp_tgt.obs_edges, sp_tgt.obs_nodes, dim=64, mode="ppr")
            al_tgt = PlatonicAligner.fit(
                s_tgt[sp_tgt.obs_nodes], t_tgt[sp_tgt.obs_nodes], non_iso_tgt,
                mode="stiefel", text_whiten=False, l2_norm=True,
            )

            seed_runs.append({
                "Text-Cosine": evaluate_link_ranking(*score_text_cosine(t_tgt, test_nn, nn_negs, 0, 1)),
                "ZeroShot-Transfer (Q_src)": evaluate_link_ranking(*al_src.score_new_new(t_tgt, test_nn, nn_negs)),
                "InDomain (Q_tgt)": evaluate_link_ranking(*al_tgt.score_new_new(t_tgt, test_nn, nn_negs)),
            })

        agg = {
            k: {
                met: float(np.nanmean([sr[k][met] for sr in seed_runs]))
                for met in ["mrr", "hits10", "auc"]
            }
            for k in seed_runs[0]
        }
        key = f"{src_ds}->{tgt_ds} ({enc})"
        out[key] = agg
        print(
            f"  {key:<48} | TC MRR={agg['Text-Cosine']['mrr']:.3f} H10={agg['Text-Cosine']['hits10']:.3f} "
            f"| Q_src(0-shot) MRR={agg['ZeroShot-Transfer (Q_src)']['mrr']:.3f} H10={agg['ZeroShot-Transfer (Q_src)']['hits10']:.3f} "
            f"| Q_tgt MRR={agg['InDomain (Q_tgt)']['mrr']:.3f} H10={agg['InDomain (Q_tgt)']['hits10']:.3f}",
            flush=True,
        )
    return out


def main() -> None:
    t0 = time.time()
    res = {
        "exp_2a_heterophilic": run_exp_2a_heterophilic(seeds=[0, 1, 2], dim=64),
        "exp_2b_zero_pair_anchors": run_exp_2b_zero_pair_and_anchors(seeds=[0, 1, 2]),
        "exp_2c_cross_graph": run_exp_2c_cross_graph_transfer(seeds=[0, 1, 2]),
    }
    out_path = Path("outputs/pillar2_hard_regimes.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(res, indent=2))
    print(f"\nSaved Pillar 2 results to {out_path} in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
