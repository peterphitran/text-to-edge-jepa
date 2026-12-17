"""Updated multi-seed benchmark suite comparing PGJ v1 (paper baseline) vs PGJ v2.

PGJ v2 combines all validated gap-closing improvements with zero manual switches:
  1. GCV-Ridge-Polar Stiefel alignment (closed-form GCV Tikhonov + polar projection Q Q^T = I_k)
  2. Uniform-node Epps-Pulley SIGReg anti-collapse (uniform_reg=True)
  3. Symmetric bilevel predictor P* + Bayesian degree-adaptive fusion on heterophilic WebKB
"""

from __future__ import annotations

import asyncio
import json
import time
from pathlib import Path

import numpy as np
import qualia
from torch_geometric.datasets import HeterophilousGraphDataset, WebKB

from pgj.alignment import (
    PlatonicAligner,
    fit_gcv_ridge_aligner,
    fit_learned_link_operator,
)
from pgj.baselines import score_text_cosine
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import evaluate_link_ranking, mutual_knn_alignment
from pgj.struct_jepa import (
    compute_spectral_struct_jepa,
    train_bilevel_sigreg_predictor_jepa,
    train_sigreg_struct_jepa,
)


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
    if len(val_no) == 0:
        return 3.0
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


def _agg(runs: list[dict], methods: list[str]) -> dict:
    out = {}
    for m in methods:
        out[m] = {}
        for k in runs[0][m]:
            vals = [r[m][k] for r in runs]
            out[m][k] = {"mean": float(np.nanmean(vals)), "std": float(np.nanstd(vals))}
    return out


def run_homophilic_v1_vs_v2() -> tuple[dict, list[dict]]:
    print("\n=== Updated Table 1: Homophilic TAGs (PGJ v1 vs PGJ v2, 3 seeds, dim=128) ===", flush=True)
    plan = [
        ("cora", ["sbert", "roberta", "llmgpt_text-embedding-3-large"]),
        ("citeseer", ["sbert", "roberta"]),
        ("wikics", ["sbert", "roberta"]),
    ]
    results = {}
    rows = []

    for ds, encs in plan:
        t0 = time.time()
        num_nodes, edges, _, _ = load_tag_dataset(ds, text_encoder=encs[0])
        text_embs = {enc: load_tag_dataset(ds, text_encoder=enc)[2] for enc in encs}

        per_enc_runs: dict[str, list[dict]] = {enc: [] for enc in encs}
        for seed in [0, 1, 2]:
            sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
            rng = np.random.default_rng(seed + 99)
            cap = 3000
            val_no = sp.val_new_old[rng.choice(len(sp.val_new_old), size=cap, replace=False)] if len(sp.val_new_old) > cap else sp.val_new_old
            test_no = sp.test_new_old[rng.choice(len(sp.test_new_old), size=cap, replace=False)] if len(sp.test_new_old) > cap else sp.test_new_old
            val_negs = sample_eval_negatives(val_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=200, seed=seed + 500)
            test_negs = sample_eval_negatives(test_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
            non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]
            sub_ids = sp.obs_nodes[rng.choice(non_iso, size=min(500, len(non_iso)), replace=False)]

            # Stage 1 (topology-only): compute ONCE per dataset per seed and reuse across all encoders!
            s_ppr, _ = compute_spectral_struct_jepa(num_nodes, sp.obs_edges, sp.obs_nodes, dim=128, mode="ppr")
            s_sig_v1 = train_sigreg_struct_jepa(
                num_nodes, sp.obs_edges, sp.obs_nodes, dim=128,
                ppr_alpha=0.85, max_steps=8, epochs=120, sigreg_weight=0.05, lr=3e-2, seed=seed,
                uniform_reg=False, num_slices=128, max_steps_per_epoch=16,
            )
            s_sig_v2 = train_sigreg_struct_jepa(
                num_nodes, sp.obs_edges, sp.obs_nodes, dim=128,
                ppr_alpha=0.85, max_steps=8, epochs=120, sigreg_weight=0.05, lr=3e-2, seed=seed,
                uniform_reg=True, num_slices=128, max_steps_per_epoch=16,
            )

            for enc in encs:
                t_emb = text_embs[enc]
                tc = evaluate_link_ranking(*score_text_cosine(t_emb, test_no, test_negs, 1, 0))
                tc["mknn10"] = float("nan")

                def _run_pair(s_emb: np.ndarray, use_gcv_polar: bool) -> tuple[dict, dict]:
                    if use_gcv_polar:
                        al, _ = fit_gcv_ridge_aligner(s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso, polar=True)
                    else:
                        al = PlatonicAligner.fit(
                            s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso,
                            mode="stiefel", text_whiten=False, struct_whiten=False, l2_norm=True,
                        )
                    tau0 = select_bayes_tau0_on_val(al, s_emb, t_emb, sp.obs_deg, sp.obs_nodes, val_no, val_negs, seed)
                    mp = evaluate_link_ranking(*al.score_new_old(s_emb, t_emb, test_no, test_negs))
                    mb = evaluate_link_ranking(*al.score_new_old_bayes_fused(s_emb, t_emb, sp.obs_deg, sp.obs_nodes, test_no, test_negs, tau0=tau0, seed=seed))
                    mk = mutual_knn_alignment(al.transform_struct(s_emb[sub_ids]), al.project_text(t_emb[sub_ids]), k=10)
                    mp["mknn10"] = mk
                    mb["mknn10"] = mk
                    return mp, mb

                ppr_v1_p, ppr_v1_b = _run_pair(s_ppr, use_gcv_polar=False)
                ppr_v2_p, ppr_v2_b = _run_pair(s_ppr, use_gcv_polar=True)
                sig_v1_p, sig_v1_b = _run_pair(s_sig_v1, use_gcv_polar=False)
                sig_v2_p, sig_v2_b = _run_pair(s_sig_v2, use_gcv_polar=True)

                per_enc_runs[enc].append({
                    "Text-Cosine": tc,
                    "Spectral-PPR v1 [Pure]": ppr_v1_p,
                    "Spectral-PPR v1 [Bayes]": ppr_v1_b,
                    "Spectral-PPR v2 (GCV-RP) [Pure]": ppr_v2_p,
                    "Spectral-PPR v2 (GCV-RP) [Bayes]": ppr_v2_b,
                    "SIGReg-JEPA v1 [Pure]": sig_v1_p,
                    "SIGReg-JEPA v1 [Bayes]": sig_v1_b,
                    "SIGReg-JEPA v2 (Unif+GCV-RP) [Pure]": sig_v2_p,
                    "SIGReg-JEPA v2 (Unif+GCV-RP) [Bayes]": sig_v2_b,
                })

        results[ds] = {}
        print(f"\n  {ds.upper()} ({time.time()-t0:.1f}s, 3 seeds):", flush=True)
        for enc in encs:
            methods = list(per_enc_runs[enc][0].keys())
            agg = _agg(per_enc_runs[enc], methods)
            results[ds][enc] = agg
            print(f"    [{enc}]", flush=True)
            for m in methods:
                mrr, mrr_s = agg[m]["mrr"]["mean"], agg[m]["mrr"]["std"]
                h10 = agg[m]["hits10"]["mean"]
                auc = agg[m]["auc"]["mean"]
                print(f"      {m:<38} | MRR={mrr:.3f}±{mrr_s:.3f} | Hits@10={h10:.3f} | AUC={auc:.3f}", flush=True)
                rows.append({
                    "benchmark": "homophilic_table1",
                    "dataset": ds.upper(),
                    "encoder": enc,
                    "method": m,
                    "mrr": mrr,
                    "mrr_std": mrr_s,
                    "hits10": h10,
                    "auc": auc,
                    "auc_std": agg[m]["auc"]["std"],
                })
    return results, rows


def run_heterophilic_v1_vs_v2() -> tuple[dict, list[dict]]:
    print("\n=== Updated Table 2: Heterophilic Graphs (PGJ v1 vs PGJ v2) ===", flush=True)
    results = {}
    rows = []

    for name in ["Wisconsin", "Cornell", "Texas"]:
        t0 = time.time()
        dw = WebKB(root="data/pyg_webkb", name=name)[0]
        ei = dw.edge_index.numpy()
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

            s_sg, _ = compute_spectral_struct_jepa(int(dw.num_nodes), sp.obs_edges, sp.obs_nodes, dim=k_use, mode="adj", signed=True)
            s_sg_n = s_sg / (np.linalg.norm(s_sg, axis=1, keepdims=True) + 1e-12)
            p_sg = fit_learned_link_operator(s_sg_n, sp.obs_edges, ridge=1.0)
            p_sg_sym = 0.5 * (p_sg + p_sg.T)

            s_neu_v1, p_neu_v1 = train_bilevel_sigreg_predictor_jepa(
                int(dw.num_nodes), sp.obs_edges, sp.obs_nodes, dim=k_use, epochs=150, seed=seed, symmetric_predictor=False
            )
            s_neu_v2, p_neu_v2 = train_bilevel_sigreg_predictor_jepa(
                int(dw.num_nodes), sp.obs_edges, sp.obs_nodes, dim=k_use, epochs=150, seed=seed, symmetric_predictor=True
            )

            al_sg_v1 = PlatonicAligner.fit(s_sg[sp.obs_nodes], xw[sp.obs_nodes], non_iso, mode="stiefel", text_whiten=False, l2_norm=True, link_op=p_sg)
            al_sg_v2, _ = fit_gcv_ridge_aligner(s_sg[sp.obs_nodes], xw[sp.obs_nodes], non_iso, polar=True, link_op=p_sg_sym)
            al_neu_v1 = PlatonicAligner.fit(s_neu_v1[sp.obs_nodes], xw[sp.obs_nodes], non_iso, mode="stiefel", text_whiten=False, l2_norm=True, link_op=p_neu_v1)
            al_neu_v2, _ = fit_gcv_ridge_aligner(s_neu_v2[sp.obs_nodes], xw[sp.obs_nodes], non_iso, polar=True, link_op=p_neu_v2)

            tau_sg = select_bayes_tau0_on_val(al_sg_v2, s_sg, xw, sp.obs_deg, sp.obs_nodes, sp.val_new_old, val_negs, seed)
            tau_neu = select_bayes_tau0_on_val(al_neu_v2, s_neu_v2, xw, sp.obs_deg, sp.obs_nodes, sp.val_new_old, val_negs, seed)

            runs.append({
                "Text-Cosine": evaluate_link_ranking(*score_text_cosine(xw, sp.test_new_old, negs, 1, 0)),
                "Signed+P_S v1 [Pure]": evaluate_link_ranking(*al_sg_v1.score_new_old(s_sg, xw, sp.test_new_old, negs)),
                "Signed+P_S v2 (GCV-RP) [Pure]": evaluate_link_ranking(*al_sg_v2.score_new_old(s_sg, xw, sp.test_new_old, negs)),
                "Signed+P_S v2 (GCV-RP) [Bayes]": evaluate_link_ranking(
                    *al_sg_v2.score_new_old_bayes_fused(s_sg, xw, sp.obs_deg, sp.obs_nodes, sp.test_new_old, negs, tau0=tau_sg, seed=seed)
                ),
                "Bilevel+P* v1 [Pure]": evaluate_link_ranking(*al_neu_v1.score_new_old(s_neu_v1, xw, sp.test_new_old, negs)),
                "Bilevel+P* v2 (Sym+GCV-RP) [Pure]": evaluate_link_ranking(*al_neu_v2.score_new_old(s_neu_v2, xw, sp.test_new_old, negs)),
                "Bilevel+P* v2 (Sym+GCV-RP) [Bayes]": evaluate_link_ranking(
                    *al_neu_v2.score_new_old_bayes_fused(s_neu_v2, xw, sp.obs_deg, sp.obs_nodes, sp.test_new_old, negs, tau0=tau_neu, seed=seed)
                ),
            })

        methods = list(runs[0].keys())
        agg = _agg(runs, methods)
        results[f"WebKB-{name}"] = agg
        print(f"\n  WebKB-{name} ({time.time()-t0:.1f}s, 5 seeds):", flush=True)
        for m in methods:
            mrr, mrr_s = agg[m]["mrr"]["mean"], agg[m]["mrr"]["std"]
            h10 = agg[m]["hits10"]["mean"]
            auc, auc_s = agg[m]["auc"]["mean"], agg[m]["auc"]["std"]
            print(f"    {m:<36} | MRR={mrr:.3f}±{mrr_s:.3f} | Hits@10={h10:.3f} | AUC={auc:.3f}±{auc_s:.3f}", flush=True)
            rows.append({
                "benchmark": "heterophilic_table2",
                "dataset": f"WebKB-{name}",
                "encoder": "BoW-1703",
                "method": m,
                "mrr": mrr,
                "mrr_std": mrr_s,
                "hits10": h10,
                "auc": auc,
                "auc_std": auc_s,
            })

    # Amazon-ratings (3 seeds, dim=256)
    t0 = time.time()
    d = HeterophilousGraphDataset(root="data/pyg_het", name="Amazon-ratings")[0]
    ei = d.edge_index.numpy()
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
        al_v1 = PlatonicAligner.fit(s_ppr[sp.obs_nodes], x[sp.obs_nodes], non_iso, mode="stiefel", text_whiten=True, whiten_reg=0.05, l2_norm=True)
        al_v2, _ = fit_gcv_ridge_aligner(s_ppr[sp.obs_nodes], x[sp.obs_nodes], non_iso, polar=True)
        tau_v1 = select_bayes_tau0_on_val(al_v1, s_ppr, x, sp.obs_deg, sp.obs_nodes, val_no, val_negs, seed)
        tau_v2 = select_bayes_tau0_on_val(al_v2, s_ppr, x, sp.obs_deg, sp.obs_nodes, val_no, val_negs, seed)

        ar_runs.append({
            "Text-Cosine": evaluate_link_ranking(*score_text_cosine(x, test_no, negs, 1, 0)),
            "PPR v1 (Manual Whiten) [Pure]": evaluate_link_ranking(*al_v1.score_new_old(s_ppr, x, test_no, negs)),
            "PPR v1 (Manual Whiten) [Bayes]": evaluate_link_ranking(*al_v1.score_new_old_bayes_fused(s_ppr, x, sp.obs_deg, sp.obs_nodes, test_no, negs, tau0=tau_v1, seed=seed)),
            "PPR v2 (Auto GCV-RP) [Pure]": evaluate_link_ranking(*al_v2.score_new_old(s_ppr, x, test_no, negs)),
            "PPR v2 (Auto GCV-RP) [Bayes]": evaluate_link_ranking(*al_v2.score_new_old_bayes_fused(s_ppr, x, sp.obs_deg, sp.obs_nodes, test_no, negs, tau0=tau_v2, seed=seed)),
        })

    methods = list(ar_runs[0].keys())
    agg = _agg(ar_runs, methods)
    results["Amazon-ratings"] = agg
    print(f"\n  Amazon-ratings ({time.time()-t0:.1f}s, 3 seeds, dim=256):", flush=True)
    for m in methods:
        mrr, mrr_s = agg[m]["mrr"]["mean"], agg[m]["mrr"]["std"]
        h10 = agg[m]["hits10"]["mean"]
        auc, auc_s = agg[m]["auc"]["mean"], agg[m]["auc"]["std"]
        print(f"    {m:<36} | MRR={mrr:.3f}±{mrr_s:.3f} | Hits@10={h10:.3f} | AUC={auc:.3f}±{auc_s:.3f}", flush=True)
        rows.append({
            "benchmark": "heterophilic_table2",
            "dataset": "Amazon-ratings",
            "encoder": "FastText-300",
            "method": m,
            "mrr": mrr,
            "mrr_std": mrr_s,
            "hits10": h10,
            "auc": auc,
            "auc_std": auc_s,
        })

    return results, rows


async def main() -> None:
    out_path = Path("outputs/updated_benchmarks_v2.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    all_res = {}
    all_rows = []

    res_het, rows_het = run_heterophilic_v1_vs_v2()
    all_res["heterophilic"] = res_het
    all_rows.extend(rows_het)
    out_path.write_text(json.dumps(all_res, indent=2))

    res_hom, rows_hom = run_homophilic_v1_vs_v2()
    all_res["homophilic"] = res_hom
    all_rows.extend(rows_hom)
    out_path.write_text(json.dumps(all_res, indent=2))
    print(f"\nSaved full v2 benchmarks to {out_path}", flush=True)

    tbl = qualia.table(
        "pgj-v2-benchmarks",
        title="PGJ v1 vs PGJ v2 (GCV-Ridge-Polar + Uniform SIGReg) multi-seed benchmarks",
        replace_own=True,
    )
    row_ids = [f"{r['benchmark']}:{r['dataset']}:{r['encoder']}:{i}" for i, r in enumerate(all_rows)]
    receipt = await tbl.write(all_rows, row_ids=row_ids)
    await tbl.flush()
    print(f"Qualia table receipt: {receipt}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
