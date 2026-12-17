"""Unified final multi-seed benchmark suite for the Platonic Graph JEPA paper.

Produces outputs/final_benchmarks.json with:
  1. Main 5-dataset 2x2 Good/Bad View Table (3 seeds, dim=128) using fixed uncapped
     SIGReg-JEPA and zero-leakage Bayesian score-level degree-adaptive fusion.
  2. Multi-seed (5 seeds) real semantic heterophilic benchmarks (Wisconsin, Cornell, Texas)
     and 3-seed Amazon-ratings (dim=256, PPR + whitened FastText).
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
from torch_geometric.datasets import HeterophilousGraphDataset, WebKB

from pgj.alignment import PlatonicAligner, fit_gcv_ridge_aligner, fit_learned_link_operator
from pgj.baselines import (
    score_text_cosine,
    score_text_knn_struct,
    score_text_whitened_cosine,
    train_and_score_graphsage,
    train_and_score_supervised_mlp,
)
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import evaluate_link_ranking, linear_cka, mutual_knn_alignment
from pgj.struct_jepa import (
    compute_spectral_struct_jepa,
    train_badview_struct_ssl,
    train_bilevel_sigreg_predictor_jepa,
    train_matched_view_control,
    train_sigreg_struct_jepa,
)


def load_text_cached(dataset: str, encoder: str, data_dir: Path = Path("data/raw")) -> np.ndarray:
    import torch

    if encoder == "platonic_wiki_bert_l":
        p = data_dir / dataset / "platonic_wiki_bert_l_x.pt"
        return torch.load(p, weights_only=False).numpy().astype(np.float32)
    _, _, emb, _ = load_tag_dataset(dataset, text_encoder=encoder, data_dir=data_dir)
    return emb


def select_bayes_tau0_on_val(
    aligner: PlatonicAligner,
    struct_emb: np.ndarray,
    text_emb: np.ndarray,
    obs_deg: np.ndarray,
    obs_nodes: np.ndarray,
    val_no: np.ndarray,
    val_no_negs: np.ndarray,
    seed: int,
) -> float:
    best_tau = 3.0
    best_mrr = -1.0
    for tau0 in [0.1, 0.5, 1.5, 3.0, 8.0, 20.0]:
        sc = aligner.score_new_old_bayes_fused(
            struct_emb, text_emb, obs_deg, obs_nodes, val_no, val_no_negs, tau0=tau0, seed=seed
        )
        mrr = evaluate_link_ranking(*sc)["mrr"]
        if mrr > best_mrr:
            best_mrr = mrr
            best_tau = tau0
    return best_tau


def run_main_dataset(
    dataset: str,
    text_encoders: list[str],
    dim: int = 128,
    seeds: list[int] = [0, 1, 2],
    max_eval: int = 3000,
) -> dict:
    num_nodes, edges, _, _ = load_tag_dataset(dataset, text_encoder="sbert")
    text_embs = {enc: load_text_cached(dataset, enc) for enc in text_encoders}

    seed_results = []
    for seed in seeds:
        t0 = time.time()
        split = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
        rng = np.random.default_rng(seed + 99)

        def _cap(arr: np.ndarray) -> np.ndarray:
            return arr[rng.choice(len(arr), size=max_eval, replace=False)] if len(arr) > max_eval else arr

        val_no = _cap(split.val_new_old)
        test_no = _cap(split.test_new_old)
        test_nn = _cap(split.test_new_new)

        val_no_negs = sample_eval_negatives(val_no, split.obs_nodes, split.all_adj, 1, 0, num_neg=200, seed=seed + 500)
        test_no_negs = sample_eval_negatives(test_no, split.obs_nodes, split.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
        test_nn_negs = sample_eval_negatives(test_nn, split.test_nodes, split.all_adj, 0, 1, num_neg=500, seed=seed + 2000)

        non_iso = np.where(split.obs_deg[split.obs_nodes] > 0)[0]
        sub_loc = rng.choice(non_iso, size=min(500, len(non_iso)), replace=False)
        sub_ids = split.obs_nodes[sub_loc]

        # Pure topology structural encoders (PGJ v2: uniform-node SIGReg + matched-capacity BadView control)
        s_ppr, _ = compute_spectral_struct_jepa(num_nodes, split.obs_edges, split.obs_nodes, dim=dim, mode="ppr")
        sig_epochs = 100 if num_nodes > 25000 else 140
        s_sig = train_sigreg_struct_jepa(
            num_nodes, split.obs_edges, split.obs_nodes, dim=dim,
            ppr_alpha=0.85, max_steps=8, epochs=sig_epochs, sigreg_weight=0.05, lr=3e-2, seed=seed,
            uniform_reg=True,
        )
        s_bad = train_badview_struct_ssl(
            num_nodes, split.obs_edges, split.obs_nodes, dim=dim, epochs=120, seed=seed,
        )
        s_bad_emb = train_matched_view_control(
            num_nodes, split.obs_edges, split.obs_nodes, arch="emb_gcn", view="bad",
            dim=dim, epochs=120, steps_per_epoch=4, lr=1e-2, sigreg_weight=0.15, seed=seed,
        )
        struct_encoders = {
            "Spectral-PPR": s_ppr,
            "SIGReg-JEPA": s_sig,
            "BadView-EmbGCN": s_bad_emb,
            "BadView-SSL": s_bad,
        }

        s_out: dict = {}
        for enc_name, t_emb in text_embs.items():
            er: dict = {}
            er["Text-Cosine"] = {
                "new_old": evaluate_link_ranking(*score_text_cosine(t_emb, test_no, test_no_negs, 1, 0)),
                "new_new": evaluate_link_ranking(*score_text_cosine(t_emb, test_nn, test_nn_negs, 0, 1)),
            }

            mlp_no, mlp_nn = train_and_score_supervised_mlp(
                t_emb, split.obs_nodes, split.obs_edges,
                test_no, test_no_negs, test_nn, test_nn_negs,
                out_dim=dim, epochs=120, seed=seed,
            )
            er["Sup-MLP-Link"] = {
                "new_old": evaluate_link_ranking(*mlp_no),
                "new_new": evaluate_link_ranking(*mlp_nn),
            }

            if enc_name == "sbert":
                er["Text-kNN-Struct"] = {
                    "new_old": evaluate_link_ranking(*score_text_knn_struct(
                        s_ppr, t_emb, split.obs_nodes[non_iso], test_no, test_no_negs, 1, 0, is_new_old=True, k_nn=10
                    )),
                    "new_new": evaluate_link_ranking(*score_text_knn_struct(
                        s_ppr, t_emb, split.obs_nodes[non_iso], test_nn, test_nn_negs, 0, 1, is_new_old=False, k_nn=10
                    )),
                }
                if num_nodes <= 15000:
                    sg_no, sg_nn = train_and_score_graphsage(
                        t_emb, split.obs_nodes, split.obs_edges,
                        test_no, test_no_negs, test_nn, test_nn_negs,
                        out_dim=dim, epochs=120, seed=seed,
                    )
                    er["GraphSAGE-ColdStart"] = {
                        "new_old": evaluate_link_ranking(*sg_no),
                        "new_new": evaluate_link_ranking(*sg_nn),
                    }

            for s_name, s_emb in struct_encoders.items():
                al, _ = fit_gcv_ridge_aligner(
                    s_emb[split.obs_nodes], t_emb[split.obs_nodes], non_iso, polar=True,
                )
                tau0 = select_bayes_tau0_on_val(al, s_emb, t_emb, split.obs_deg, split.obs_nodes, val_no, val_no_negs, seed)
                no_pure = evaluate_link_ranking(*al.score_new_old(s_emb, t_emb, test_no, test_no_negs))
                no_bayes = evaluate_link_ranking(
                    *al.score_new_old_bayes_fused(s_emb, t_emb, split.obs_deg, split.obs_nodes, test_no, test_no_negs, tau0=tau0, seed=seed)
                )
                nn_pure = evaluate_link_ranking(*al.score_new_new(t_emb, test_nn, test_nn_negs))
                mknn = mutual_knn_alignment(al.transform_struct(s_emb[sub_ids]), al.project_text(t_emb[sub_ids]), k=10)
                cka = linear_cka(al.transform_struct(s_emb[sub_ids]), al.project_text(t_emb[sub_ids]))
                er[s_name] = {
                    "pure_no": no_pure,
                    "bayes_no": no_bayes,
                    "pure_nn": nn_pure,
                    "tau0": tau0,
                    "mknn10": mknn,
                    "cka": cka,
                }
            s_out[enc_name] = er

        print(f"  {dataset} seed={seed} done in {time.time()-t0:.1f}s", flush=True)
        seed_results.append(s_out)

    # Aggregate mean / std across seeds
    agg: dict = {}
    for enc_name in text_encoders:
        agg[enc_name] = {}
        for m in seed_results[0][enc_name]:
            if m in ("Text-Cosine", "Sup-MLP-Link", "Text-kNN-Struct", "GraphSAGE-ColdStart"):
                agg[enc_name][m] = {
                    reg: {
                        met: {
                            "mean": float(np.nanmean([sr[enc_name][m][reg][met] for sr in seed_results])),
                            "std": float(np.nanstd([sr[enc_name][m][reg][met] for sr in seed_results])),
                        }
                        for met in ["mrr", "hits10", "auc"]
                    }
                    for reg in ["new_old", "new_new"]
                }
            else:
                agg[enc_name][m] = {
                    reg: {
                        met: {
                            "mean": float(np.nanmean([sr[enc_name][m][reg][met] for sr in seed_results])),
                            "std": float(np.nanstd([sr[enc_name][m][reg][met] for sr in seed_results])),
                        }
                        for met in ["mrr", "hits10", "auc"]
                    }
                    for reg in ["pure_no", "bayes_no", "pure_nn"]
                }
                for ex in ["mknn10", "cka", "tau0"]:
                    vals = [sr[enc_name][m][ex] for sr in seed_results]
                    agg[enc_name][m][ex] = {"mean": float(np.nanmean(vals)), "std": float(np.nanstd(vals))}
    return agg


def run_heterophilic_multiseed() -> dict:
    out: dict = {}
    # 5-seed WebKB (Wisconsin, Cornell, Texas)
    for name in ["Wisconsin", "Cornell", "Texas"]:
        dw = WebKB(root="data/pyg_webkb", name=name)[0]
        ei = dw.edge_index.numpy()
        hom = float((dw.y[ei[0]] == dw.y[ei[1]]).float().mean())
        u, v = np.minimum(ei[0], ei[1]), np.maximum(ei[0], ei[1])
        edges = np.unique(np.stack([u[u != v], v[u != v]], axis=1), axis=0)
        xw = dw.x.numpy().astype(np.float32)

        runs = []
        for seed in [0, 1, 2, 3, 4]:
            sp = make_cold_start_split(int(dw.num_nodes), edges, seed=seed)
            if len(sp.test_new_old) == 0:
                continue
            val_negs = sample_eval_negatives(sp.val_new_old, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=100, seed=seed + 500)
            negs = sample_eval_negatives(sp.test_new_old, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=100, seed=seed + 1000)
            non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]
            k_use = min(32, len(non_iso) - 2)

            s_id, _ = compute_spectral_struct_jepa(int(dw.num_nodes), sp.obs_edges, sp.obs_nodes, dim=k_use, mode="adj", signed=False)
            s_sg, eig_sg = compute_spectral_struct_jepa(int(dw.num_nodes), sp.obs_edges, sp.obs_nodes, dim=k_use, mode="adj", signed=True)
            p_sg = fit_learned_link_operator(s_sg / (np.linalg.norm(s_sg, axis=1, keepdims=True) + 1e-12), sp.obs_edges, ridge=1.0)
            p_sg = 0.5 * (p_sg + p_sg.T)
            s_neu, p_neu = train_bilevel_sigreg_predictor_jepa(
                int(dw.num_nodes), sp.obs_edges, sp.obs_nodes, dim=k_use, epochs=150, seed=seed, symmetric_predictor=True
            )

            al_id, _ = fit_gcv_ridge_aligner(s_id[sp.obs_nodes], xw[sp.obs_nodes], non_iso, polar=True)
            al_sg, _ = fit_gcv_ridge_aligner(s_sg[sp.obs_nodes], xw[sp.obs_nodes], non_iso, polar=True, link_op=p_sg)
            al_neu, _ = fit_gcv_ridge_aligner(s_neu[sp.obs_nodes], xw[sp.obs_nodes], non_iso, polar=True, link_op=p_neu)

            tau_sg = select_bayes_tau0_on_val(al_sg, s_sg, xw, sp.obs_deg, sp.obs_nodes, sp.val_new_old, val_negs, seed)
            tau_neu = select_bayes_tau0_on_val(al_neu, s_neu, xw, sp.obs_deg, sp.obs_nodes, sp.val_new_old, val_negs, seed)

            runs.append({
                "Text-Cosine": evaluate_link_ranking(*score_text_cosine(xw, sp.test_new_old, negs, 1, 0)),
                "Identity-JEPA": evaluate_link_ranking(*al_id.score_new_old(s_id, xw, sp.test_new_old, negs)),
                "Signed+P_S": evaluate_link_ranking(*al_sg.score_new_old(s_sg, xw, sp.test_new_old, negs)),
                "Signed+P_S (Bayes)": evaluate_link_ranking(
                    *al_sg.score_new_old_bayes_fused(s_sg, xw, sp.obs_deg, sp.obs_nodes, sp.test_new_old, negs, tau0=tau_sg, seed=seed)
                ),
                "Neural-Bilevel+P*": evaluate_link_ranking(*al_neu.score_new_old(s_neu, xw, sp.test_new_old, negs)),
                "Neural-Bilevel+P* (Bayes)": evaluate_link_ranking(
                    *al_neu.score_new_old_bayes_fused(s_neu, xw, sp.obs_deg, sp.obs_nodes, sp.test_new_old, negs, tau0=tau_neu, seed=seed)
                ),
            })

        out[name] = {
            "homophily": hom,
            "num_nodes": int(dw.num_nodes),
            "results": {
                m: {
                    met: {
                        "mean": float(np.nanmean([r[m][met] for r in runs])),
                        "std": float(np.nanstd([r[m][met] for r in runs])),
                    }
                    for met in ["mrr", "hits10", "auc"]
                }
                for m in runs[0]
            },
        }
        print(f"  {name} (5 seeds, hom={hom:.3f}): " + " | ".join(
            f"{m}: MRR={out[name]['results'][m]['mrr']['mean']:.3f} AUC={out[name]['results'][m]['auc']['mean']:.3f}"
            for m in out[name]["results"]
        ), flush=True)

    # 3-seed Amazon-ratings (dim=256, PPR + whitened FastText)
    d = HeterophilousGraphDataset(root="data/pyg_het", name="Amazon-ratings")[0]
    ei = d.edge_index.numpy()
    hom = float((d.y[ei[0]] == d.y[ei[1]]).float().mean())
    u, v = np.minimum(ei[0], ei[1]), np.maximum(ei[0], ei[1])
    edges = np.unique(np.stack([u[u != v], v[u != v]], axis=1), axis=0)
    x = d.x.numpy().astype(np.float32)

    ar_runs = []
    for seed in [0, 1, 2]:
        sp = make_cold_start_split(int(d.num_nodes), edges, seed=seed)
        rng = np.random.default_rng(seed + 99)
        val_no = sp.val_new_old[rng.choice(len(sp.val_new_old), size=3000, replace=False)]
        test_no = sp.test_new_old[rng.choice(len(sp.test_new_old), size=3000, replace=False)]
        val_negs = sample_eval_negatives(val_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=200, seed=seed + 500)
        negs = sample_eval_negatives(test_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
        non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]
        s_ppr, _ = compute_spectral_struct_jepa(int(d.num_nodes), sp.obs_edges, sp.obs_nodes, dim=256, mode="ppr")
        al, _ = fit_gcv_ridge_aligner(s_ppr[sp.obs_nodes], x[sp.obs_nodes], non_iso, polar=True)
        tau0 = select_bayes_tau0_on_val(al, s_ppr, x, sp.obs_deg, sp.obs_nodes, val_no, val_negs, seed)
        ar_runs.append({
            "Text-Cosine": evaluate_link_ranking(*score_text_cosine(x, test_no, negs, 1, 0)),
            "Text-Whitened": evaluate_link_ranking(*score_text_whitened_cosine(x, sp.obs_nodes, test_no, negs, 1, 0)),
            "Platonic-PPR-Pure": evaluate_link_ranking(*al.score_new_old(s_ppr, x, test_no, negs)),
            "Platonic-PPR-Bayes": evaluate_link_ranking(*al.score_new_old_bayes_fused(s_ppr, x, sp.obs_deg, sp.obs_nodes, test_no, negs, tau0=tau0, seed=seed)),
        })
    out["Amazon-ratings"] = {
        "homophily": hom,
        "num_nodes": int(d.num_nodes),
        "results": {
            m: {
                met: {
                    "mean": float(np.nanmean([r[m][met] for r in ar_runs])),
                    "std": float(np.nanstd([r[m][met] for r in ar_runs])),
                }
                for met in ["mrr", "hits10", "auc"]
            }
            for m in ar_runs[0]
        },
    }
    print("  Amazon-ratings (3 seeds, dim=256): " + " | ".join(
        f"{m}: MRR={out['Amazon-ratings']['results'][m]['mrr']['mean']:.3f} AUC={out['Amazon-ratings']['results'][m]['auc']['mean']:.3f}"
        for m in out["Amazon-ratings"]["results"]
    ), flush=True)
    return out


def main() -> None:
    out_path = Path("outputs/final_benchmarks.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final: dict = {"main": {}, "heterophilic": {}}

    print("=== Running Multi-Seed Heterophilic Suite ===", flush=True)
    final["heterophilic"] = run_heterophilic_multiseed()
    out_path.write_text(json.dumps(final, indent=2))

    plan = [
        ("cora", ["roberta", "sbert", "llmicl_primary", "llmgpt_text-embedding-3-large", "platonic_wiki_bert_l"]),
        ("citeseer", ["roberta", "sbert", "llmicl_primary", "llmgpt_text-embedding-3-large", "platonic_wiki_bert_l"]),
        ("wikics", ["roberta", "sbert", "llmicl_primary", "llmgpt_text-embedding-3-large", "platonic_wiki_bert_l"]),
        ("pubmed", ["roberta", "sbert", "llmicl_primary"]),
        ("bookhis", ["roberta", "sbert"]),
    ]
    for ds, encs in plan:
        print(f"\n=== Running Unified Main Benchmark: {ds.upper()} ===", flush=True)
        final["main"][ds] = run_main_dataset(ds, encs, dim=128, seeds=[0, 1, 2])
        out_path.write_text(json.dumps(final, indent=2))
        for enc in encs:
            r = final["main"][ds][enc]
            print(
                f"  {enc:<30} | TC={r['Text-Cosine']['new_old']['mrr']['mean']:.3f} "
                f"MLP={r['Sup-MLP-Link']['new_old']['mrr']['mean']:.3f} | "
                f"PPR(p={r['Spectral-PPR']['pure_no']['mrr']['mean']:.3f},b={r['Spectral-PPR']['bayes_no']['mrr']['mean']:.3f}) | "
                f"SIGReg(p={r['SIGReg-JEPA']['pure_no']['mrr']['mean']:.3f},b={r['SIGReg-JEPA']['bayes_no']['mrr']['mean']:.3f}) | "
                f"Bad={r['BadView-SSL']['pure_no']['mrr']['mean']:.3f}",
                flush=True,
            )

    print(f"\nAll unified final benchmarks saved to {out_path}", flush=True)


if __name__ == "__main__":
    main()
