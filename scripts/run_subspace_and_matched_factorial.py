"""Stage 1: Subspace-cap vs GCV-Ridge / Ridge-Polar Stiefel + Strict Matched-Steps Factorial.

Part 1 answers: Is hard PCA subspace capping the best solution, or does closed-form GCV
Tikhonov shrinkage (GCV-Ridge / GCV-Ridge-Polar Stiefel) beat hard truncation across both
scarce-anchor BoW (WebKB), anisotropic FastText (Amazon-ratings), and isotropic transformers?

Part 2 runs a strict step-matched (480 optimizer steps for every cell) Architecture x View
factorial on Cora and WikiCS (SBERT, 3 seeds).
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
    fit_auto_shrink_aligner,
    fit_gcv_ridge_aligner,
    fit_learned_link_operator,
)
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import evaluate_link_ranking, mutual_knn_alignment
from pgj.struct_jepa import (
    compute_spectral_struct_jepa,
    train_matched_view_control,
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


def run_part1_alignment_regularizers() -> tuple[dict, list[dict]]:
    print("\n=== Part 1: Hard Subspace Cap vs GCV-Ridge vs GCV-Ridge-Polar Stiefel ===", flush=True)
    configs = []
    for name in ["Wisconsin", "Cornell", "Texas"]:
        dw = WebKB(root="data/pyg_webkb", name=name)[0]
        ei = dw.edge_index.numpy()
        u, v = np.minimum(ei[0], ei[1]), np.maximum(ei[0], ei[1])
        edges = np.unique(np.stack([u[u != v], v[u != v]], axis=1), axis=0)
        configs.append((f"WebKB-{name}", "BoW-1703", int(dw.num_nodes), edges, dw.x.numpy().astype(np.float32), 32, "adj", True, [0, 1, 2, 3, 4]))

    d_ar = HeterophilousGraphDataset(root="data/pyg_het", name="Amazon-ratings")[0]
    ei = d_ar.edge_index.numpy()
    u, v = np.minimum(ei[0], ei[1]), np.maximum(ei[0], ei[1])
    ar_edges = np.unique(np.stack([u[u != v], v[u != v]], axis=1), axis=0)
    configs.append(("Amazon-ratings", "FastText-300", int(d_ar.num_nodes), ar_edges, d_ar.x.numpy().astype(np.float32), 256, "ppr", False, [0, 1, 2]))

    for ds, enc in [("cora", "sbert"), ("cora", "roberta"), ("cora", "llmgpt_text-embedding-3-large"), ("wikics", "sbert")]:
        n, e, t, _ = load_tag_dataset(ds, text_encoder=enc)
        configs.append((ds.upper(), enc, n, e, t, 128, "ppr", False, [0, 1, 2]))

    results = {}
    rows = []

    for ds_name, enc_name, num_nodes, edges, t_emb, dim, mode, signed, seeds in configs:
        t0 = time.time()
        runs = []
        diag_rp = []
        for seed in seeds:
            sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
            if len(sp.test_new_old) == 0:
                continue
            rng = np.random.default_rng(seed + 99)
            cap = 3000
            val_no = sp.val_new_old[rng.choice(len(sp.val_new_old), size=cap, replace=False)] if len(sp.val_new_old) > cap else sp.val_new_old
            test_no = sp.test_new_old[rng.choice(len(sp.test_new_old), size=cap, replace=False)] if len(sp.test_new_old) > cap else sp.test_new_old
            n_neg = 100 if ds_name.startswith("WebKB") else 500
            val_negs = sample_eval_negatives(val_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=min(200, n_neg), seed=seed + 500)
            test_negs = sample_eval_negatives(test_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=n_neg, seed=seed + 1000)
            non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]
            sub_ids = sp.obs_nodes[rng.choice(non_iso, size=min(500, len(non_iso)), replace=False)]

            k_use = min(dim, len(non_iso) - 2)
            s_emb, _ = compute_spectral_struct_jepa(num_nodes, sp.obs_edges, sp.obs_nodes, dim=k_use, mode=mode, signed=signed)
            link_op = None
            if signed:
                s_n = s_emb / (np.linalg.norm(s_emb, axis=1, keepdims=True) + 1e-12)
                p_sg = fit_learned_link_operator(s_n, sp.obs_edges, ridge=1.0)
                link_op = 0.5 * (p_sg + p_sg.T)

            al_unw = PlatonicAligner.fit(
                s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso,
                mode="stiefel", text_whiten=False, struct_whiten=False, l2_norm=True, link_op=link_op,
            )
            al_cap, _ = fit_auto_shrink_aligner(s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso, mode="stiefel", link_op=link_op)
            al_ridge, d_r = fit_gcv_ridge_aligner(s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso, polar=False, link_op=link_op)
            al_rp, _ = fit_gcv_ridge_aligner(s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso, polar=True, link_op=link_op)
            diag_rp.append(d_r)

            aligners = {
                "Unwhitened Stiefel": al_unw,
                "AutoShrink (Hard Cap)": al_cap,
                "GCV-Ridge (Soft)": al_ridge,
                "GCV-Ridge-Polar Stiefel": al_rp,
            }
            run_r = {}
            for a_name, al_obj in aligners.items():
                tau0 = select_bayes_tau0_on_val(al_obj, s_emb, t_emb, sp.obs_deg, sp.obs_nodes, val_no, val_negs, seed)
                m_pure = evaluate_link_ranking(*al_obj.score_new_old(s_emb, t_emb, test_no, test_negs))
                m_bayes = evaluate_link_ranking(*al_obj.score_new_old_bayes_fused(s_emb, t_emb, sp.obs_deg, sp.obs_nodes, test_no, test_negs, tau0=tau0, seed=seed))
                mk = mutual_knn_alignment(al_obj.transform_struct(s_emb[sub_ids]), al_obj.project_text(t_emb[sub_ids]), k=10)
                run_r[f"{a_name} [Pure]"] = {**m_pure, "mknn10": mk}
                run_r[f"{a_name} [Bayes]"] = {**m_bayes, "mknn10": mk}
            runs.append(run_r)

        methods = list(runs[0].keys())
        agg = _agg(runs, methods)
        key = f"{ds_name} | {enc_name}"
        d_mean = {k: float(np.mean([x[k] for x in diag_rp])) for k in diag_rp[0]}
        results[key] = {"metrics": agg, "gcv_diag": d_mean}
        print(
            f"\n  {key} ({time.time()-t0:.1f}s) [GCV lam/mean_s2={d_mean['lam_over_mean_sig2']:.2f}, eff_df={d_mean['eff_df']:.1f} ({100*d_mean['eff_df_frac']:.1f}% of m)]:",
            flush=True,
        )
        for m in methods:
            mrr, mrr_s = agg[m]["mrr"]["mean"], agg[m]["mrr"]["std"]
            auc, auc_s = agg[m]["auc"]["mean"], agg[m]["auc"]["std"]
            h10 = agg[m]["hits10"]["mean"]
            mk = agg[m]["mknn10"]["mean"]
            print(f"    {m:<34} | MRR={mrr:.3f}±{mrr_s:.3f} | Hits@10={h10:.3f} | AUC={auc:.3f}±{auc_s:.3f} | M10NN={mk:.3f}", flush=True)
            rows.append({
                "suite": "part1_alignment_regularizers",
                "dataset": ds_name,
                "encoder": enc_name,
                "method": m,
                "mrr": mrr,
                "mrr_std": mrr_s,
                "hits10": h10,
                "auc": auc,
                "auc_std": auc_s,
                "mknn10": mk,
            })
    return results, rows


def run_part2_strict_matched_factorial() -> tuple[dict, list[dict]]:
    print("\n=== Part 2: Strict Step-Matched (480 steps) Architecture x View Factorial (3 seeds) ===", flush=True)
    results = {}
    rows = []

    for ds in ["cora", "wikics"]:
        t0 = time.time()
        num_nodes, edges, t_emb, _ = load_tag_dataset(ds, text_encoder="sbert")
        runs = []
        for seed in [0, 1, 2]:
            sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
            rng = np.random.default_rng(seed + 99)
            test_no = sp.test_new_old[rng.choice(len(sp.test_new_old), size=3000, replace=False)] if len(sp.test_new_old) > 3000 else sp.test_new_old
            test_negs = sample_eval_negatives(test_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
            non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]
            sub_ids = sp.obs_nodes[rng.choice(non_iso, size=min(500, len(non_iso)), replace=False)]

            # Exact matched step budget: 120 epochs x 4 steps/epoch = 480 gradient steps for every cell
            models = {
                "AnonGCN + BadView (480 steps)": train_matched_view_control(
                    num_nodes, sp.obs_edges, sp.obs_nodes, arch="anon_gcn", view="bad", dim=128,
                    epochs=120, steps_per_epoch=4, lr=1e-2, sigreg_weight=0.15, seed=seed,
                ),
                "AnonGCN + GoodView (480 steps)": train_matched_view_control(
                    num_nodes, sp.obs_edges, sp.obs_nodes, arch="anon_gcn", view="good", dim=128,
                    epochs=120, steps_per_epoch=4, lr=1e-2, sigreg_weight=0.15, seed=seed,
                ),
                "EmbGCN + BadView (480 steps)": train_matched_view_control(
                    num_nodes, sp.obs_edges, sp.obs_nodes, arch="emb_gcn", view="bad", dim=128,
                    epochs=120, steps_per_epoch=4, lr=1e-2, sigreg_weight=0.15, seed=seed,
                ),
                "EmbGCN + GoodView (480 steps, w=0.15)": train_matched_view_control(
                    num_nodes, sp.obs_edges, sp.obs_nodes, arch="emb_gcn", view="good", dim=128,
                    epochs=120, steps_per_epoch=4, lr=1e-2, sigreg_weight=0.15, seed=seed,
                ),
                "EmbGCN + GoodView (480 steps, w=0.05)": train_matched_view_control(
                    num_nodes, sp.obs_edges, sp.obs_nodes, arch="emb_gcn", view="good", dim=128,
                    epochs=120, steps_per_epoch=4, lr=1e-2, sigreg_weight=0.05, seed=seed,
                ),
                "EmbTable + GoodView Uniform-Reg (480 steps)": train_sigreg_struct_jepa(
                    num_nodes, sp.obs_edges, sp.obs_nodes, dim=128,
                    ppr_alpha=0.85, max_steps=8, epochs=60, sigreg_weight=0.05, lr=3e-2, seed=seed,
                    uniform_reg=True, num_slices=128, max_steps_per_epoch=8,
                ),
            }

            run_r = {}
            for m_name, s_emb in models.items():
                al = PlatonicAligner.fit(
                    s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso,
                    mode="stiefel", text_whiten=False, struct_whiten=False, l2_norm=True,
                )
                met = evaluate_link_ranking(*al.score_new_old(s_emb, t_emb, test_no, test_negs))
                met["mknn10"] = mutual_knn_alignment(al.transform_struct(s_emb[sub_ids]), al.project_text(t_emb[sub_ids]), k=10)
                run_r[m_name] = met
            runs.append(run_r)

        methods = list(runs[0].keys())
        agg = _agg(runs, methods)
        results[ds] = agg
        print(f"\n  {ds.upper()} SBERT ({time.time()-t0:.1f}s, 3 seeds, Pure Q, 480 steps):", flush=True)
        for m in methods:
            mrr, mrr_s = agg[m]["mrr"]["mean"], agg[m]["mrr"]["std"]
            auc, auc_s = agg[m]["auc"]["mean"], agg[m]["auc"]["std"]
            h10 = agg[m]["hits10"]["mean"]
            mk = agg[m]["mknn10"]["mean"]
            print(f"    {m:<46} | MRR={mrr:.3f}±{mrr_s:.3f} | Hits@10={h10:.3f} | AUC={auc:.3f} | M10NN={mk:.3f}", flush=True)
            rows.append({
                "suite": "part2_strict_matched_factorial",
                "dataset": ds.upper(),
                "encoder": "sbert",
                "method": m,
                "mrr": mrr,
                "mrr_std": mrr_s,
                "hits10": h10,
                "auc": auc,
                "auc_std": auc_s,
                "mknn10": mk,
            })
    return results, rows


async def main() -> None:
    out_path = Path("outputs/subspace_and_matched_factorial.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    all_res = {}
    all_rows = []

    res1, rows1 = run_part1_alignment_regularizers()
    all_res["part1_alignment_regularizers"] = res1
    all_rows.extend(rows1)
    out_path.write_text(json.dumps(all_res, indent=2))

    res2, rows2 = run_part2_strict_matched_factorial()
    all_res["part2_strict_matched_factorial"] = res2
    all_rows.extend(rows2)
    out_path.write_text(json.dumps(all_res, indent=2))
    print(f"\nSaved results to {out_path}", flush=True)

    clean_rows = []
    row_ids = []
    for i, r in enumerate(all_rows):
        clean_rows.append({
            "suite": str(r["suite"]),
            "dataset": str(r["dataset"]),
            "encoder": str(r["encoder"]),
            "method": str(r["method"]),
            "mrr": float(r["mrr"]),
            "mrr_std": float(r["mrr_std"]),
            "hits10": float(r["hits10"]),
            "auc": float(r["auc"]),
            "auc_std": float(r["auc_std"]),
            "mknn10": float(r["mknn10"]),
        })
        row_ids.append(f"{r['suite']}:{r['dataset']}:{r['encoder']}:{i}")

    tbl = qualia.table(
        "pgj-subspace-and-factorial",
        title="Subspace cap vs GCV-Ridge-Polar and step-matched BadView factorial",
        replace_own=True,
    )
    receipt = await tbl.write(clean_rows, row_ids=row_ids)
    await tbl.flush()
    print(f"Qualia table receipt: {receipt}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
