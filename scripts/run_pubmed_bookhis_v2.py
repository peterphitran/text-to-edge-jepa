"""GPU benchmark runner completing Table 1 on PubMed (19.7k) and BookHis (41.6k) for PGJ v1 vs PGJ v2.

Matches the exact protocol of run_updated_benchmarks.py (3 seeds, dim=128, 500 strict negatives,
zero-leakage 70/15/15 splits) and appends verified rows to the shared Qualia table C-ede5ecba521a.
"""

from __future__ import annotations

import asyncio
import json
import time
from pathlib import Path

import numpy as np
import qualia
import torch

from pgj.alignment import PlatonicAligner, fit_gcv_ridge_aligner
from pgj.baselines import score_text_cosine
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import evaluate_link_ranking, mutual_knn_alignment
from pgj.struct_jepa import compute_spectral_struct_jepa, train_sigreg_struct_jepa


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
    from pgj.alignment import _chunked_neg_score

    rng = np.random.default_rng(seed)
    s_op = aligner.transform_struct(struct_emb) @ aligner.link_op.T
    q_all = aligner.project_text(text_emb)

    u_pos = val_no[:, 0]
    v_q = val_no[:, 1]
    q_v = q_all[v_q]
    st_pos = np.sum(s_op[u_pos] * q_v, axis=1)
    st_neg = _chunked_neg_score(q_v, s_op, val_no_negs)

    t_unit = np.asarray(text_emb, dtype=np.float32)
    t_unit = t_unit / (np.linalg.norm(t_unit, axis=1, keepdims=True) + 1e-12)
    tc_pos = np.sum(t_unit[u_pos] * t_unit[v_q], axis=1).astype(np.float64)
    tc_neg = _chunked_neg_score(t_unit[v_q], t_unit, val_no_negs)

    non_iso = obs_nodes[obs_deg[obs_nodes] > 0]
    n_cal = min(5000, max(500, len(non_iso) * 2))
    ru = rng.choice(non_iso, size=n_cal, replace=True)
    rv = rng.choice(non_iso, size=n_cal, replace=True)
    cal_s = np.sum(s_op[ru] * q_all[rv], axis=1)
    cal_t = np.sum(t_unit[ru] * t_unit[rv], axis=1)
    mu_s, sd_s = float(np.mean(cal_s)), float(np.std(cal_s)) + 1e-8
    mu_t, sd_t = float(np.mean(cal_t)), float(np.std(cal_t)) + 1e-8

    zs_p = (st_pos - mu_s) / sd_s
    zs_n = (st_neg - mu_s) / sd_s
    zt_p = (tc_pos - mu_t) / sd_t
    zt_n = (tc_neg - mu_t) / sd_t

    deg_p = obs_deg[u_pos].astype(np.float64)
    deg_n = obs_deg[val_no_negs].astype(np.float64)

    best_tau = 3.0
    best_mrr = -1.0
    for tau0 in [0.1, 0.5, 1.5, 3.0, 8.0, 20.0]:
        wp = deg_p / (deg_p + tau0)
        wn = deg_n / (deg_n + tau0)
        mrr = evaluate_link_ranking(wp * zs_p + (1.0 - wp) * zt_p, wn * zs_n + (1.0 - wn) * zt_n)["mrr"]
        if mrr > best_mrr:
            best_mrr = mrr
            best_tau = tau0
    return best_tau


def _agg(runs: list[dict], methods: list[str]) -> dict:
    out = {}
    for m in methods:
        out[m] = {}
        for k in ["mrr", "hits10", "auc"]:
            vals = [r[m][k] for r in runs]
            out[m][k] = {"mean": float(np.nanmean(vals)), "std": float(np.nanstd(vals))}
    return out


async def main() -> None:
    print(f"PyTorch {torch.__version__} | CUDA available: {torch.cuda.is_available()}", flush=True)
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}", flush=True)

    plan = [
        ("pubmed", ["roberta", "sbert", "llmicl_primary"], 140),
        ("bookhis", ["roberta", "sbert"], 100),
    ]
    out_path = Path("outputs/pubmed_bookhis_v2.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    results = {}
    rows = []

    for ds, encs, sig_epochs in plan:
        t0 = time.time()
        print(f"\n=== Running PGJ v1 vs PGJ v2 on {ds.upper()} ({encs}, epochs={sig_epochs}) ===", flush=True)
        num_nodes, edges, _, _ = load_tag_dataset(ds, text_encoder=encs[0])
        text_embs = {enc: load_tag_dataset(ds, text_encoder=enc)[2] for enc in encs}

        per_enc_runs: dict[str, list[dict]] = {enc: [] for enc in encs}
        for seed in [0, 1, 2]:
            ts = time.time()
            sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
            rng = np.random.default_rng(seed + 99)
            cap = 3000
            val_no = sp.val_new_old[rng.choice(len(sp.val_new_old), size=cap, replace=False)] if len(sp.val_new_old) > cap else sp.val_new_old
            test_no = sp.test_new_old[rng.choice(len(sp.test_new_old), size=cap, replace=False)] if len(sp.test_new_old) > cap else sp.test_new_old
            val_negs = sample_eval_negatives(val_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=200, seed=seed + 500)
            test_negs = sample_eval_negatives(test_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
            non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]

            s_ppr, _ = compute_spectral_struct_jepa(num_nodes, sp.obs_edges, sp.obs_nodes, dim=128, mode="ppr")
            s_sig_v1 = train_sigreg_struct_jepa(
                num_nodes, sp.obs_edges, sp.obs_nodes, dim=128,
                ppr_alpha=0.85, max_steps=8, epochs=sig_epochs, sigreg_weight=0.05, lr=3e-2, seed=seed,
                uniform_reg=False, num_slices=256, max_steps_per_epoch=256,
            )
            s_sig_v2 = train_sigreg_struct_jepa(
                num_nodes, sp.obs_edges, sp.obs_nodes, dim=128,
                ppr_alpha=0.85, max_steps=8, epochs=sig_epochs, sigreg_weight=0.05, lr=3e-2, seed=seed,
                uniform_reg=True, num_slices=256, max_steps_per_epoch=256,
            )

            for enc in encs:
                t_emb = text_embs[enc]
                tc = evaluate_link_ranking(*score_text_cosine(t_emb, test_no, test_negs, 1, 0))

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
            print(f"  {ds.upper()} seed={seed} finished in {time.time()-ts:.1f}s", flush=True)

        results[ds] = {}
        print(f"\n  {ds.upper()} summary ({time.time()-t0:.1f}s total):", flush=True)
        for enc in encs:
            methods = list(per_enc_runs[enc][0].keys())
            agg = _agg(per_enc_runs[enc], methods)
            results[ds][enc] = agg
            print(f"    [{enc}]", flush=True)
            for m in methods:
                mrr, mrr_s = agg[m]["mrr"]["mean"], agg[m]["mrr"]["std"]
                h10 = agg[m]["hits10"]["mean"]
                auc, auc_s = agg[m]["auc"]["mean"], agg[m]["auc"]["std"]
                print(f"      {m:<38} | MRR={mrr:.3f}±{mrr_s:.3f} | Hits@10={h10:.3f} | AUC={auc:.3f}±{auc_s:.3f}", flush=True)
                rows.append({
                    "benchmark": "homophilic_table1",
                    "dataset": ds.upper(),
                    "encoder": enc,
                    "method": m,
                    "mrr": mrr,
                    "mrr_std": mrr_s,
                    "hits10": h10,
                    "auc": auc,
                    "auc_std": auc_s,
                })
        out_path.write_text(json.dumps(results, indent=2))

    print(f"\nSaved PubMed + BookHis JSON to {out_path}", flush=True)

    tbl = qualia.table(table_id="C-ede5ecba521a")
    row_ids = [f"pubmed_bookhis:{r['dataset']}:{r['encoder']}:{r['method']}" for r in rows]
    receipt = await tbl.write(rows, row_ids=row_ids)
    await tbl.flush()
    print(f"Appended {len(rows)} rows to Qualia table C-ede5ecba521a: {receipt}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
