"""Go/No-Go Feasibility Pilot for Platonic Graph Alignment on Cold-Start Inductive Link Prediction."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from pgj.alignment import PlatonicAligner, fit_learned_link_operator
from pgj.baselines import (
    score_text_cosine,
    score_text_knn_struct,
    score_text_whitened_cosine,
    train_and_score_graphsage,
    train_and_score_supervised_mlp,
)
from pgj.data import (
    load_tag_dataset,
    make_cold_start_split,
    sample_eval_negatives,
)
from pgj.metrics import (
    evaluate_link_ranking,
    linear_cka,
    mutual_knn_alignment,
)
from pgj.struct_jepa import (
    compute_spectral_struct_jepa,
    train_badview_struct_ssl,
    train_sigreg_struct_jepa,
)


def run_single_seed(
    dataset: str,
    text_encoder: str,
    dim: int,
    seed: int,
    num_neg: int = 500,
    run_neural_struct: bool = True,
    run_sup_baselines: bool = True,
) -> dict:
    num_nodes, edges, text_emb, _ = load_tag_dataset(dataset, text_encoder=text_encoder)
    split = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)

    # Strict evaluation negatives on test set
    # New-to-Existing: query = col 1 (v_test), target = col 0 (u_obs in V_obs)
    no_negs = sample_eval_negatives(
        split.test_new_old,
        split.obs_nodes,
        split.all_adj,
        query_col=1,
        target_col=0,
        num_neg=num_neg,
        seed=seed + 1000,
    )
    # New-to-New: query = col 0 (v1 in V_test), target = col 1 (v2 in V_test)
    nn_negs = sample_eval_negatives(
        split.test_new_new,
        split.test_nodes,
        split.all_adj,
        query_col=0,
        target_col=1,
        num_neg=num_neg,
        seed=seed + 2000,
    )

    # Non-isolated observed nodes are valid anchors with non-trivial structural representations
    obs_deg_local = split.obs_deg[split.obs_nodes]
    non_iso_local = np.where(obs_deg_local > 0)[0]
    frac_iso = float(np.mean(obs_deg_local == 0))

    results: dict[str, dict] = {
        "_meta": {
            "num_nodes": num_nodes,
            "num_obs": len(split.obs_nodes),
            "num_obs_edges": len(split.obs_edges),
            "num_test_new_old": len(split.test_new_old),
            "num_test_new_new": len(split.test_new_new),
            "obs_isolated_frac": frac_iso,
        }
    }

    def _record(name: str, no_scores: tuple, nn_scores: tuple, extra: dict | None = None):
        r_no = evaluate_link_ranking(no_scores[0], no_scores[1])
        r_nn = evaluate_link_ranking(nn_scores[0], nn_scores[1])
        entry = {"new_old": r_no, "new_new": r_nn}
        if extra:
            entry.update(extra)
        results[name] = entry

    # 1. Text-Cosine (zero-shot raw text similarity)
    _record(
        "Text-Cosine",
        score_text_cosine(text_emb, split.test_new_old, no_negs, query_col=1, target_col=0),
        score_text_cosine(text_emb, split.test_new_new, nn_negs, query_col=0, target_col=1),
    )

    # 2. Text-Whitened-Cosine (unsupervised text whitening, zero graph edges)
    _record(
        "Text-Whitened",
        score_text_whitened_cosine(
            text_emb, split.obs_nodes, split.test_new_old, no_negs, query_col=1, target_col=0
        ),
        score_text_whitened_cosine(
            text_emb, split.obs_nodes, split.test_new_new, nn_negs, query_col=0, target_col=1
        ),
    )

    # 3. Spectral Good-View Structural JEPA (PPR multi-hop kernel)
    s_ppr, eig_ppr = compute_spectral_struct_jepa(
        num_nodes, split.obs_edges, split.obs_nodes, dim=dim, mode="ppr", ppr_alpha=0.85
    )

    # Cold-Brew style kNN structural imputation baseline
    anchor_nodes_all = split.obs_nodes[non_iso_local]
    _record(
        "Text-kNN-Struct",
        score_text_knn_struct(
            s_ppr, text_emb, anchor_nodes_all, split.test_new_old, no_negs,
            query_col=1, target_col=0, is_new_old=True, k_nn=10,
        ),
        score_text_knn_struct(
            s_ppr, text_emb, anchor_nodes_all, split.test_new_new, nn_negs,
            query_col=0, target_col=1, is_new_old=False, k_nn=10,
        ),
    )

    # Alignment helper
    def _eval_platonic(
        tag: str,
        struct_emb: np.ndarray,
        mode: str = "stiefel",
        text_whiten: bool = True,
        use_link_op: bool = False,
        anchor_idx: np.ndarray | None = None,
    ):
        anc = non_iso_local if anchor_idx is None else anchor_idx
        link_op = None
        if use_link_op:
            # Fit P_S strictly on observed edges using normalized structural embeddings
            s_norm = struct_emb / (np.linalg.norm(struct_emb, axis=1, keepdims=True) + 1e-12)
            link_op = fit_learned_link_operator(s_norm, split.obs_edges, ridge=1.0)

        aligner = PlatonicAligner.fit(
            struct_all_obs=struct_emb[split.obs_nodes],
            text_all_obs=text_emb[split.obs_nodes],
            anchor_local_idx=anc,
            mode=mode,
            text_whiten=text_whiten,
            struct_whiten=False,
            whiten_reg=0.05,
            l2_norm=True,
            link_op=link_op,
        )
        no_sc = aligner.score_new_old(struct_emb, text_emb, split.test_new_old, no_negs)
        nn_sc = aligner.score_new_new(text_emb, split.test_new_new, nn_negs)

        # Measure alignment quality on a 500-node subsample of non-isolated observed nodes
        rng_sub = np.random.default_rng(seed + 77)
        sub_loc = rng_sub.choice(non_iso_local, size=min(500, len(non_iso_local)), replace=False)
        sub_ids = split.obs_nodes[sub_loc]
        s_sub = aligner.transform_struct(struct_emb[sub_ids])
        q_sub = aligner.project_text(text_emb[sub_ids])
        mknn = mutual_knn_alignment(s_sub, q_sub, k=10)
        cka = linear_cka(s_sub, q_sub)
        _record(tag, no_sc, nn_sc, extra={"mknn10": mknn, "cka": cka})

    _eval_platonic("Platonic-PPR (Stiefel-Whiten)", s_ppr, mode="stiefel", text_whiten=True)
    _eval_platonic("Platonic-PPR (Stiefel-Raw)", s_ppr, mode="stiefel", text_whiten=False)
    _eval_platonic("Platonic-PPR + P_S (Stiefel)", s_ppr, mode="stiefel", text_whiten=True, use_link_op=True)
    _eval_platonic("Platonic-PPR (Ridge-Control)", s_ppr, mode="ridge", text_whiten=True)

    # 1-hop Spectral Adjacency (good-view edge kernel vs multi-hop PPR)
    s_adj, _ = compute_spectral_struct_jepa(
        num_nodes, split.obs_edges, split.obs_nodes, dim=dim, mode="adj"
    )
    _eval_platonic("Platonic-Adj1Hop (Stiefel)", s_adj, mode="stiefel", text_whiten=True)

    # 4. Stochastic Neural Good-View SIGReg Structural JEPA & Bad-View Structural SSL control
    if run_neural_struct:
        s_sigreg = train_sigreg_struct_jepa(
            num_nodes, split.obs_edges, split.obs_nodes, dim=dim, walk_len=3, epochs=200, seed=seed
        )
        _eval_platonic("Platonic-SIGReg-JEPA (GoodView)", s_sigreg, mode="stiefel", text_whiten=True)

        s_bad = train_badview_struct_ssl(
            num_nodes, split.obs_edges, split.obs_nodes, dim=dim, epochs=150, seed=seed
        )
        _eval_platonic("Platonic-BadView-SSL (Control)", s_bad, mode="stiefel", text_whiten=True)

    # 5. Anchor-count scaling on Spectral-PPR (m = 32, 64, 128, 256)
    rng_anc = np.random.default_rng(seed + 555)
    for m in [32, 64, 128, 256]:
        if m < len(non_iso_local):
            anc_sub = rng_anc.choice(non_iso_local, size=m, replace=False)
            _eval_platonic(f"Platonic-PPR (m={m})", s_ppr, mode="stiefel", text_whiten=True, anchor_idx=anc_sub)

    # 6. Supervised Baselines (trained with negative edge sampling on E_obs)
    if run_sup_baselines:
        mlp_no, mlp_nn = train_and_score_supervised_mlp(
            text_emb, split.obs_nodes, split.obs_edges,
            split.test_new_old, no_negs, split.test_new_new, nn_negs,
            out_dim=dim, epochs=150, seed=seed,
        )
        _record("Sup-MLP-Link", mlp_no, mlp_nn)

        sage_no, sage_nn = train_and_score_graphsage(
            text_emb, split.obs_nodes, split.obs_edges,
            split.test_new_old, no_negs, split.test_new_new, nn_negs,
            out_dim=dim, epochs=150, seed=seed,
        )
        _record("GraphSAGE-ColdStart", sage_no, sage_nn)

    return results


def aggregate_seeds(seed_runs: list[dict]) -> dict:
    methods = [k for k in seed_runs[0].keys() if k != "_meta"]
    summary = {}
    for m in methods:
        summary[m] = {}
        for regime in ["new_old", "new_new"]:
            summary[m][regime] = {}
            for metric in ["mrr", "hits10", "hits50", "auc"]:
                vals = [r[m][regime][metric] for r in seed_runs]
                summary[m][regime][metric] = {
                    "mean": float(np.nanmean(vals)),
                    "std": float(np.nanstd(vals)),
                }
        for extra in ["mknn10", "cka"]:
            if extra in seed_runs[0][m]:
                vals = [r[m][extra] for r in seed_runs]
                summary[m][extra] = {
                    "mean": float(np.nanmean(vals)),
                    "std": float(np.nanstd(vals)),
                }
    summary["_meta"] = seed_runs[0]["_meta"]
    return summary


def print_table(dataset: str, text_encoder: str, summary: dict) -> None:
    meta = summary["_meta"]
    print(f"\n=== {dataset.upper()} | text={text_encoder} | N={meta['num_nodes']} | E_obs={meta['num_obs_edges']} | test_no={meta['num_test_new_old']} | test_nn={meta['num_test_new_new']} | obs_iso={meta['obs_isolated_frac']:.1%} ===")
    header = f"{'Method':<34} | {'NO MRR':>11} | {'NO H@10':>11} | {'NO AUC':>11} | {'NN MRR':>11} | {'NN H@10':>11} | {'mKNN10':>6}"
    print(header)
    print("-" * len(header))
    for method, vals in summary.items():
        if method == "_meta":
            continue
        no = vals["new_old"]
        nn = vals["new_new"]
        mknn = f"{vals['mknn10']['mean']:.3f}" if "mknn10" in vals else "  -   "
        print(
            f"{method:<34} | "
            f"{no['mrr']['mean']:.3f}+/-{no['mrr']['std']:.3f} | "
            f"{no['hits10']['mean']:.3f}+/-{no['hits10']['std']:.3f} | "
            f"{no['auc']['mean']:.3f}+/-{no['auc']['std']:.3f} | "
            f"{nn['mrr']['mean']:.3f}+/-{nn['mrr']['std']:.3f} | "
            f"{nn['hits10']['mean']:.3f}+/-{nn['hits10']['std']:.3f} | "
            f"{mknn:>6}"
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--datasets", nargs="+", default=["cora", "citeseer", "pubmed", "wikics"])
    parser.add_argument("--text-encoder", default="sbert")
    parser.add_argument("--dim", type=int, default=64)
    parser.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    parser.add_argument("--no-neural-struct", action="store_true")
    parser.add_argument("--no-sup-baselines", action="store_true")
    parser.add_argument("--out", type=str, default="outputs/pilot_v1.json")
    args = parser.parse_args()

    all_out = {}
    t0 = time.time()
    for ds in args.datasets:
        runs = []
        for s in args.seeds:
            runs.append(
                run_single_seed(
                    ds,
                    text_encoder=args.text_encoder,
                    dim=args.dim,
                    seed=s,
                    run_neural_struct=not args.no_neural_struct,
                    run_sup_baselines=not args.no_sup_baselines,
                )
            )
        summary = aggregate_seeds(runs)
        print_table(ds, args.text_encoder, summary)
        all_out[f"{ds}:{args.text_encoder}"] = summary

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(all_out, indent=2))
    print(f"\nSaved results to {out_path} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
