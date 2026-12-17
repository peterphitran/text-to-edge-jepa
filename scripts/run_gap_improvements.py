"""Controlled before/after benchmarks for four gap-closing improvements to Platonic Graph JEPA.

Suites:
  A (Gap 1): WebKB (Wisconsin, Cornell, Texas; 5 seeds) — Subspace-Q, AutoShrink-Q,
             Bayesian fusion, and Symmetric Bilevel P* vs original baselines.
  B (Gap 2): Matched-architecture 2x2+1 BadView vs GoodView factorial on Cora & WikiCS (3 seeds)
             disentangling encoder capacity (AnonGCN vs EmbGCN vs EmbTable) from view design.
  C (Gap 3): Automatic spectrum-adaptive shrinkage whitening (AutoShrink-Stiefel) vs
             Unwhitened and Full-Whiten across 6 diverse text feature spectra (3 seeds).
  D (Gap 4): Uniform vs degree-weighted SIGReg marginal alignment on Cora & WikiCS (3 seeds).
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
    fit_learned_link_operator,
    fit_subspace_stiefel_aligner,
)
from pgj.baselines import score_text_cosine, score_text_whitened_cosine
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import evaluate_link_ranking, mutual_knn_alignment
from pgj.struct_jepa import (
    compute_spectral_struct_jepa,
    train_bilevel_sigreg_predictor_jepa,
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
        keys = list(runs[0][m].keys())
        for k in keys:
            vals = [r[m][k] for r in runs]
            out[m][k] = {
                "mean": float(np.nanmean(vals)),
                "std": float(np.nanstd(vals)),
            }
    return out


# ---------------------------------------------------------------------------
# Suite A (Gap 1): WebKB Subspace-Q, AutoShrink-Q, Bayes Fusion & Symmetric P*
# ---------------------------------------------------------------------------
def run_suite_a_webkb() -> tuple[dict, list[dict]]:
    print("\n=== Suite A (Gap 1): WebKB Overfitting & Symmetric Bilevel P* (5 seeds) ===", flush=True)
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
            negs = sample_eval_negatives(sp.test_new_old, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=100, seed=seed + 1000)
            val_negs = sample_eval_negatives(sp.val_new_old, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=100, seed=seed + 500)
            non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]
            k_use = min(32, len(non_iso) - 2)

            s_sg, _ = compute_spectral_struct_jepa(int(dw.num_nodes), sp.obs_edges, sp.obs_nodes, dim=k_use, mode="adj", signed=True)
            s_sg_norm = s_sg / (np.linalg.norm(s_sg, axis=1, keepdims=True) + 1e-12)
            p_sg = fit_learned_link_operator(s_sg_norm, sp.obs_edges, ridge=1.0)
            p_sg_sym = 0.5 * (p_sg + p_sg.T)

            s_neu_base, p_neu_base = train_bilevel_sigreg_predictor_jepa(
                int(dw.num_nodes), sp.obs_edges, sp.obs_nodes, dim=k_use, epochs=150, seed=seed, symmetric_predictor=False
            )
            s_neu_sym, p_neu_sym = train_bilevel_sigreg_predictor_jepa(
                int(dw.num_nodes), sp.obs_edges, sp.obs_nodes, dim=k_use, epochs=150, seed=seed, symmetric_predictor=True
            )

            # Baseline aligner (original run_final_benchmarks.py: 32 x 1703 on ~130 anchors)
            al_sg_base = PlatonicAligner.fit(s_sg[sp.obs_nodes], xw[sp.obs_nodes], non_iso, mode="stiefel", text_whiten=False, l2_norm=True, link_op=p_sg)
            al_neu_base = PlatonicAligner.fit(s_neu_base[sp.obs_nodes], xw[sp.obs_nodes], non_iso, mode="stiefel", text_whiten=False, l2_norm=True, link_op=p_neu_base)

            # Improved aligners: Subspace-Q / AutoShrink-Q + Sym P_S + Bayes fusion
            al_sg_sub = fit_subspace_stiefel_aligner(s_sg[sp.obs_nodes], xw[sp.obs_nodes], non_iso, subspace_dim=k_use, link_op=p_sg_sym)
            al_sg_auto, _ = fit_auto_shrink_aligner(s_sg[sp.obs_nodes], xw[sp.obs_nodes], non_iso, mode="stiefel", link_op=p_sg_sym)
            al_neu_sym_auto, _ = fit_auto_shrink_aligner(s_neu_sym[sp.obs_nodes], xw[sp.obs_nodes], non_iso, mode="stiefel", link_op=p_neu_sym)

            tau_auto = select_bayes_tau0_on_val(al_sg_auto, s_sg, xw, sp.obs_deg, sp.obs_nodes, sp.val_new_old, val_negs, seed)
            tau_neu = select_bayes_tau0_on_val(al_neu_sym_auto, s_neu_sym, xw, sp.obs_deg, sp.obs_nodes, sp.val_new_old, val_negs, seed)

            runs.append({
                "Text-Cosine": evaluate_link_ranking(*score_text_cosine(xw, sp.test_new_old, negs, 1, 0)),
                "Signed+P_S (Baseline)": evaluate_link_ranking(*al_sg_base.score_new_old(s_sg, xw, sp.test_new_old, negs)),
                "Signed+P_S + Subspace-Q": evaluate_link_ranking(*al_sg_sub.score_new_old(s_sg, xw, sp.test_new_old, negs)),
                "Signed+P_S + AutoShrink-Q": evaluate_link_ranking(*al_sg_auto.score_new_old(s_sg, xw, sp.test_new_old, negs)),
                "Signed+P_S + AutoShrink-Q + Bayes": evaluate_link_ranking(
                    *al_sg_auto.score_new_old_bayes_fused(s_sg, xw, sp.obs_deg, sp.obs_nodes, sp.test_new_old, negs, tau0=tau_auto, seed=seed)
                ),
                "Bilevel+P* (Baseline)": evaluate_link_ranking(*al_neu_base.score_new_old(s_neu_base, xw, sp.test_new_old, negs)),
                "Bilevel-Sym+P* + AutoShrink-Q": evaluate_link_ranking(*al_neu_sym_auto.score_new_old(s_neu_sym, xw, sp.test_new_old, negs)),
                "Bilevel-Sym+P* + AutoShrink-Q + Bayes": evaluate_link_ranking(
                    *al_neu_sym_auto.score_new_old_bayes_fused(s_neu_sym, xw, sp.obs_deg, sp.obs_nodes, sp.test_new_old, negs, tau0=tau_neu, seed=seed)
                ),
            })

        methods = list(runs[0].keys())
        agg = _agg(runs, methods)
        results[name] = agg
        print(f"\n  WebKB-{name} ({time.time()-t0:.1f}s, 5 seeds):", flush=True)
        for m in methods:
            mrr, mrr_s = agg[m]["mrr"]["mean"], agg[m]["mrr"]["std"]
            auc, auc_s = agg[m]["auc"]["mean"], agg[m]["auc"]["std"]
            h10 = agg[m]["hits10"]["mean"]
            print(f"    {m:<40} | MRR={mrr:.3f}±{mrr_s:.3f} | Hits@10={h10:.3f} | AUC={auc:.3f}±{auc_s:.3f}", flush=True)
            rows.append({
                "suite": "gap1_webkb",
                "dataset": f"WebKB-{name}",
                "encoder": "BoW-1703",
                "method": m,
                "mrr": mrr,
                "mrr_std": mrr_s,
                "hits10": h10,
                "auc": auc,
                "auc_std": auc_s,
                "mknn10": float("nan"),
            })
    return results, rows


# ---------------------------------------------------------------------------
# Suite B (Gap 2): Matched-Architecture BadView vs GoodView Factorial
# ---------------------------------------------------------------------------
def run_suite_b_badview_factorial() -> tuple[dict, list[dict]]:
    print("\n=== Suite B (Gap 2): Matched-Architecture BadView vs GoodView Factorial (3 seeds) ===", flush=True)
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

            epochs = 120
            models = {
                "AnonGCN + BadView (Orig BadView-SSL)": train_matched_view_control(
                    num_nodes, sp.obs_edges, sp.obs_nodes, arch="anon_gcn", view="bad", dim=128, epochs=epochs, lr=5e-3, sigreg_weight=0.25, seed=seed
                ),
                "AnonGCN + GoodView (PPR)": train_matched_view_control(
                    num_nodes, sp.obs_edges, sp.obs_nodes, arch="anon_gcn", view="good", dim=128, epochs=epochs, lr=5e-3, sigreg_weight=0.25, seed=seed
                ),
                "EmbGCN + BadView (Matched Cap.)": train_matched_view_control(
                    num_nodes, sp.obs_edges, sp.obs_nodes, arch="emb_gcn", view="bad", dim=128, epochs=epochs, lr=1e-2, sigreg_weight=0.15, seed=seed
                ),
                "EmbGCN + GoodView (Matched Cap.)": train_matched_view_control(
                    num_nodes, sp.obs_edges, sp.obs_nodes, arch="emb_gcn", view="good", dim=128, epochs=epochs, lr=1e-2, sigreg_weight=0.15, seed=seed
                ),
                "EmbTable + GoodView (Orig SIGReg-JEPA)": train_sigreg_struct_jepa(
                    num_nodes, sp.obs_edges, sp.obs_nodes, dim=128, ppr_alpha=0.85, max_steps=8, epochs=120, sigreg_weight=0.05, lr=3e-2, seed=seed,
                    num_slices=128, max_steps_per_epoch=16,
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
        print(f"\n  {ds.upper()} SBERT ({time.time()-t0:.1f}s, 3 seeds, Pure Q):", flush=True)
        for m in methods:
            mrr, mrr_s = agg[m]["mrr"]["mean"], agg[m]["mrr"]["std"]
            auc, auc_s = agg[m]["auc"]["mean"], agg[m]["auc"]["std"]
            h10 = agg[m]["hits10"]["mean"]
            mk = agg[m]["mknn10"]["mean"]
            print(f"    {m:<40} | MRR={mrr:.3f}±{mrr_s:.3f} | Hits@10={h10:.3f} | AUC={auc:.3f} | M10NN={mk:.3f}", flush=True)
            rows.append({
                "suite": "gap2_badview_factorial",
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


# ---------------------------------------------------------------------------
# Suite C (Gap 3): Automatic Spectrum-Adaptive Shrinkage Whitening
# ---------------------------------------------------------------------------
def run_suite_c_auto_whitening() -> tuple[dict, list[dict]]:
    print("\n=== Suite C (Gap 3): AutoShrink-Stiefel vs Unwhitened vs Full-Whiten (3 seeds) ===", flush=True)
    results = {}
    rows = []

    configs = []
    d_ar = HeterophilousGraphDataset(root="data/pyg_het", name="Amazon-ratings")[0]
    ei = d_ar.edge_index.numpy()
    u, v = np.minimum(ei[0], ei[1]), np.maximum(ei[0], ei[1])
    ar_edges = np.unique(np.stack([u[u != v], v[u != v]], axis=1), axis=0)
    configs.append(("Amazon-ratings", "FastText-300", int(d_ar.num_nodes), ar_edges, d_ar.x.numpy().astype(np.float32), 256, "ppr", False))

    for ds, enc in [("cora", "sbert"), ("cora", "roberta"), ("cora", "llmgpt_text-embedding-3-large"), ("wikics", "sbert")]:
        n, e, t, _ = load_tag_dataset(ds, text_encoder=enc)
        configs.append((ds.upper(), enc, n, e, t, 128, "ppr", False))

    dw = WebKB(root="data/pyg_webkb", name="Wisconsin")[0]
    ei_w = dw.edge_index.numpy()
    uw, vw = np.minimum(ei_w[0], ei_w[1]), np.maximum(ei_w[0], ei_w[1])
    w_edges = np.unique(np.stack([uw[uw != vw], vw[uw != vw]], axis=1), axis=0)
    configs.append(("WebKB-Wisconsin", "BoW-1703", int(dw.num_nodes), w_edges, dw.x.numpy().astype(np.float32), 32, "adj", True))

    for ds_name, enc_name, num_nodes, edges, t_emb, dim, mode, signed in configs:
        t0 = time.time()
        runs = []
        diags = []
        for seed in [0, 1, 2]:
            sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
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
            al_full = PlatonicAligner.fit(
                s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso,
                mode="stiefel", text_whiten=True, struct_whiten=False, whiten_reg=0.05, l2_norm=True, link_op=link_op,
            )
            al_auto, diag = fit_auto_shrink_aligner(
                s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso,
                mode="stiefel", link_op=link_op,
            )
            diags.append(diag)

            tau_unw = select_bayes_tau0_on_val(al_unw, s_emb, t_emb, sp.obs_deg, sp.obs_nodes, val_no, val_negs, seed)
            tau_auto = select_bayes_tau0_on_val(al_auto, s_emb, t_emb, sp.obs_deg, sp.obs_nodes, val_no, val_negs, seed)

            def _eval(al_obj: PlatonicAligner, fused_tau: float | None = None) -> dict:
                if fused_tau is None:
                    m = evaluate_link_ranking(*al_obj.score_new_old(s_emb, t_emb, test_no, test_negs))
                else:
                    m = evaluate_link_ranking(*al_obj.score_new_old_bayes_fused(s_emb, t_emb, sp.obs_deg, sp.obs_nodes, test_no, test_negs, tau0=fused_tau, seed=seed))
                m["mknn10"] = mutual_knn_alignment(al_obj.transform_struct(s_emb[sub_ids]), al_obj.project_text(t_emb[sub_ids]), k=10)
                return m

            runs.append({
                "Unwhitened Stiefel (Pure)": _eval(al_unw),
                "Full-Whiten Stiefel (Pure)": _eval(al_full),
                "AutoShrink Stiefel (Pure)": _eval(al_auto),
                "Unwhitened Stiefel (Bayes)": _eval(al_unw, tau_unw),
                "AutoShrink Stiefel (Bayes)": _eval(al_auto, tau_auto),
            })

        methods = list(runs[0].keys())
        agg = _agg(runs, methods)
        key = f"{ds_name} | {enc_name}"
        d_mean = {k: float(np.mean([x[k] for x in diags])) for k in diags[0]}
        results[key] = {"metrics": agg, "spectral_diag": d_mean}
        print(
            f"\n  {key} ({time.time()-t0:.1f}s) [c10={d_mean['c10']:.3f}, s_oas={d_mean['s_oas']:.3f}, gamma={d_mean['gamma']:.3f}, r_cap={int(d_mean['r_cap'])}]:",
            flush=True,
        )
        for m in methods:
            mrr, mrr_s = agg[m]["mrr"]["mean"], agg[m]["mrr"]["std"]
            auc, auc_s = agg[m]["auc"]["mean"], agg[m]["auc"]["std"]
            h10 = agg[m]["hits10"]["mean"]
            mk = agg[m]["mknn10"]["mean"]
            print(f"    {m:<32} | MRR={mrr:.3f}±{mrr_s:.3f} | Hits@10={h10:.3f} | AUC={auc:.3f} | M10NN={mk:.3f}", flush=True)
            rows.append({
                "suite": "gap3_auto_whitening",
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


# ---------------------------------------------------------------------------
# Suite D (Gap 4): Uniform vs Degree-Weighted SIGReg Marginal Alignment
# ---------------------------------------------------------------------------
def run_suite_d_marginal_alignment() -> tuple[dict, list[dict]]:
    print("\n=== Suite D (Gap 4): Uniform vs Degree-Weighted SIGReg Marginal Alignment (3 seeds) ===", flush=True)
    results = {}
    rows = []

    for ds, enc in [("cora", "sbert"), ("cora", "roberta"), ("wikics", "sbert")]:
        t0 = time.time()
        num_nodes, edges, t_emb, _ = load_tag_dataset(ds, text_encoder=enc)
        runs = []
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

            variants = {
                "SIGReg-JEPA (Baseline: Deg-Weighted)": (False, False),
                "SIGReg-JEPA (Uniform-Reg)": (True, False),
                "SIGReg-JEPA (Uniform-Start + Reg)": (True, True),
            }
            run_r = {}
            for v_name, (u_reg, u_start) in variants.items():
                s_emb = train_sigreg_struct_jepa(
                    num_nodes, sp.obs_edges, sp.obs_nodes, dim=128,
                    ppr_alpha=0.85, max_steps=8, epochs=120, sigreg_weight=0.05, lr=3e-2, seed=seed,
                    uniform_reg=u_reg, uniform_start=u_start,
                    num_slices=128, max_steps_per_epoch=16,
                )
                al = PlatonicAligner.fit(
                    s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso,
                    mode="stiefel", text_whiten=False, struct_whiten=False, l2_norm=True,
                )
                tau0 = select_bayes_tau0_on_val(al, s_emb, t_emb, sp.obs_deg, sp.obs_nodes, val_no, val_negs, seed)
                m_pure = evaluate_link_ranking(*al.score_new_old(s_emb, t_emb, test_no, test_negs))
                m_bayes = evaluate_link_ranking(*al.score_new_old_bayes_fused(s_emb, t_emb, sp.obs_deg, sp.obs_nodes, test_no, test_negs, tau0=tau0, seed=seed))
                mk = mutual_knn_alignment(al.transform_struct(s_emb[sub_ids]), al.project_text(t_emb[sub_ids]), k=10)
                run_r[f"{v_name} [Pure]"] = {**m_pure, "mknn10": mk}
                run_r[f"{v_name} [Bayes]"] = {**m_bayes, "mknn10": mk}
            runs.append(run_r)

        methods = list(runs[0].keys())
        agg = _agg(runs, methods)
        key = f"{ds.upper()} | {enc}"
        results[key] = agg
        print(f"\n  {key} ({time.time()-t0:.1f}s, 3 seeds):", flush=True)
        for m in methods:
            mrr, mrr_s = agg[m]["mrr"]["mean"], agg[m]["mrr"]["std"]
            auc, auc_s = agg[m]["auc"]["mean"], agg[m]["auc"]["std"]
            h10 = agg[m]["hits10"]["mean"]
            mk = agg[m]["mknn10"]["mean"]
            print(f"    {m:<48} | MRR={mrr:.3f}±{mrr_s:.3f} | Hits@10={h10:.3f} | AUC={auc:.3f} | M10NN={mk:.3f}", flush=True)
            rows.append({
                "suite": "gap4_marginal_alignment",
                "dataset": ds.upper(),
                "encoder": enc,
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
    out_path = Path("outputs/gap_improvements.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    all_results = {}
    all_rows = []

    res_a, rows_a = run_suite_a_webkb()
    all_results["suite_a_webkb"] = res_a
    all_rows.extend(rows_a)
    out_path.write_text(json.dumps(all_results, indent=2))

    res_c, rows_c = run_suite_c_auto_whitening()
    all_results["suite_c_auto_whitening"] = res_c
    all_rows.extend(rows_c)
    out_path.write_text(json.dumps(all_results, indent=2))

    res_b, rows_b = run_suite_b_badview_factorial()
    all_results["suite_b_badview_factorial"] = res_b
    all_rows.extend(rows_b)
    out_path.write_text(json.dumps(all_results, indent=2))

    res_d, rows_d = run_suite_d_marginal_alignment()
    all_results["suite_d_marginal_alignment"] = res_d
    all_rows.extend(rows_d)
    out_path.write_text(json.dumps(all_results, indent=2))
    print(f"\nSaved full JSON results to {out_path}", flush=True)

    # Record structured comparison table into Qualia knowledge graph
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
            "mknn10": None if np.isnan(r["mknn10"]) else float(r["mknn10"]),
        })
        row_ids.append(f"{r['suite']}:{r['dataset']}:{r['encoder']}:{i}")

    tbl = qualia.table(
        "pgj-gap-improvements",
        title="Gap-closing improvements vs baseline across benchmarks",
        replace_own=True,
    )
    receipt = await tbl.write(clean_rows, row_ids=row_ids)
    await tbl.flush()
    print(f"Qualia table receipt: {receipt}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
