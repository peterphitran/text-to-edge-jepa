"""Verify fixed SIGReg Structural JEPA, Degree-Adaptive Platonic Fusion, and Low-Anchor Subspace Procrustes."""

from __future__ import annotations

import numpy as np

from pgj.alignment import PlatonicAligner, fit_subspace_stiefel_aligner
from pgj.baselines import score_text_cosine
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import evaluate_link_ranking, linear_cka, mutual_knn_alignment
from pgj.struct_jepa import compute_spectral_struct_jepa, train_sigreg_struct_jepa


def effective_rank(x: np.ndarray) -> float:
    xc = x - x.mean(axis=0, keepdims=True)
    s = np.linalg.svd(xc, compute_uv=False)
    p = (s ** 2) / (np.sum(s ** 2) + 1e-12)
    p = p[p > 1e-12]
    return float(np.exp(-np.sum(p * np.log(p))))


def run_check(dataset: str, text_encoder: str = "sbert", dim: int = 128, seed: int = 0) -> None:
    num_nodes, edges, text_emb, _ = load_tag_dataset(dataset, text_encoder=text_encoder)
    split = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)

    rng = np.random.default_rng(seed + 99)
    test_no = split.test_new_old
    test_nn = split.test_new_new
    if len(test_no) > 4000:
        test_no = test_no[rng.choice(len(test_no), size=4000, replace=False)]
    if len(test_nn) > 4000:
        test_nn = test_nn[rng.choice(len(test_nn), size=4000, replace=False)]

    no_negs = sample_eval_negatives(test_no, split.obs_nodes, split.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
    nn_negs = sample_eval_negatives(test_nn, split.test_nodes, split.all_adj, 0, 1, num_neg=500, seed=seed + 2000)
    obs_deg_local = split.obs_deg[split.obs_nodes]
    non_iso_local = np.where(obs_deg_local > 0)[0]

    print(f"\n=== {dataset.upper()} (dim={dim}, avg_deg={obs_deg_local.mean():.1f}) ===", flush=True)
    tc_no = evaluate_link_ranking(*score_text_cosine(text_emb, test_no, no_negs, 1, 0))
    tc_nn = evaluate_link_ranking(*score_text_cosine(text_emb, test_nn, nn_negs, 0, 1))
    print(f"  {'Text-Cosine':<38} | NO MRR={tc_no['mrr']:.3f} H@10={tc_no['hits10']:.3f} | NN MRR={tc_nn['mrr']:.3f}", flush=True)

    # 1. Spectral-PPR Oracle
    s_ppr, _ = compute_spectral_struct_jepa(num_nodes, split.obs_edges, split.obs_nodes, dim=dim, mode="ppr")
    al_ppr = PlatonicAligner.fit(
        s_ppr[split.obs_nodes], text_emb[split.obs_nodes], non_iso_local,
        mode="stiefel", text_whiten=False, struct_whiten=False, l2_norm=True,
    )
    r_ppr = evaluate_link_ranking(*al_ppr.score_new_old(s_ppr, text_emb, test_no, no_negs))
    r_ppr_nn = evaluate_link_ranking(*al_ppr.score_new_new(text_emb, test_nn, nn_negs))
    r_ppr_deg = evaluate_link_ranking(*al_ppr.score_new_old_fused(s_ppr, text_emb, split.obs_deg, test_no, no_negs, tau0=3.0))
    er_ppr = effective_rank(s_ppr[split.obs_nodes[non_iso_local]])
    print(f"  {'Spectral-PPR Pure (Q)':<38} | NO MRR={r_ppr['mrr']:.3f} H@10={r_ppr['hits10']:.3f} | NN MRR={r_ppr_nn['mrr']:.3f} | eRank={er_ppr:.1f}", flush=True)
    print(f"  {'Spectral-PPR DegFusion (tau0=3.0)':<38} | NO MRR={r_ppr_deg['mrr']:.3f} H@10={r_ppr_deg['hits10']:.3f} | AUC={r_ppr_deg['auc']:.3f}", flush=True)

    # 2. Stochastic Neural SIGReg Structural JEPA (zero negatives!)
    for sw in [0.05, 0.2]:
        s_sig = train_sigreg_struct_jepa(
            num_nodes, split.obs_edges, split.obs_nodes, dim=dim,
            ppr_alpha=0.85, max_steps=8, epochs=120, sigreg_weight=sw, lr=3e-2, seed=seed,
        )
        al_sig = PlatonicAligner.fit(
            s_sig[split.obs_nodes], text_emb[split.obs_nodes], non_iso_local,
            mode="stiefel", text_whiten=False, struct_whiten=False, l2_norm=True,
        )
        r_sig = evaluate_link_ranking(*al_sig.score_new_old(s_sig, text_emb, test_no, no_negs))
        r_sig_nn = evaluate_link_ranking(*al_sig.score_new_new(text_emb, test_nn, nn_negs))
        r_sig_deg = evaluate_link_ranking(*al_sig.score_new_old_fused(s_sig, text_emb, split.obs_deg, test_no, no_negs, tau0=3.0))
        er_sig = effective_rank(s_sig[split.obs_nodes[non_iso_local]])
        sub = rng.choice(non_iso_local, size=min(500, len(non_iso_local)), replace=False)
        sub_ids = split.obs_nodes[sub]
        cka_vs_oracle = linear_cka(s_sig[sub_ids], s_ppr[sub_ids])
        mknn_st = mutual_knn_alignment(al_sig.transform_struct(s_sig[sub_ids]), al_sig.project_text(text_emb[sub_ids]), k=10)
        print(
            f"  {f'SIGReg-JEPA Pure (w={sw})':<38} | NO MRR={r_sig['mrr']:.3f} H@10={r_sig['hits10']:.3f} | NN MRR={r_sig_nn['mrr']:.3f} "
            f"| eRank={er_sig:.1f} CKA_oracle={cka_vs_oracle:.3f} mKNN={mknn_st:.3f}",
            flush=True,
        )
        print(f"  {f'SIGReg-JEPA DegFusion (w={sw})':<38} | NO MRR={r_sig_deg['mrr']:.3f} H@10={r_sig_deg['hits10']:.3f} | AUC={r_sig_deg['auc']:.3f}", flush=True)

    # 3. Low-Anchor Subspace Stiefel Procrustes (m = 32, 64, 128, 256)
    rng_a = np.random.default_rng(seed + 555)
    for m in [32, 64, 128, 256]:
        anc = rng_a.choice(non_iso_local, size=m, replace=False)
        al_sub = fit_subspace_stiefel_aligner(s_ppr[split.obs_nodes], text_emb[split.obs_nodes], anc)
        r_sub_p = evaluate_link_ranking(*al_sub.score_new_old(s_ppr, text_emb, test_no, no_negs))
        r_sub_f = evaluate_link_ranking(*al_sub.score_new_old_fused(s_ppr, text_emb, split.obs_deg, test_no, no_negs, tau0=3.0))
        print(
            f"  {f'Subspace-Stiefel (m={m}, r={al_sub.Q.shape[0]})':<38} | Pure NO MRR={r_sub_p['mrr']:.3f} | DegFused NO MRR={r_sub_f['mrr']:.3f} H@10={r_sub_f['hits10']:.3f}",
            flush=True,
        )


if __name__ == "__main__":
    for ds in ["cora", "citeseer", "wikics"]:
        run_check(ds, dim=128, seed=0)
