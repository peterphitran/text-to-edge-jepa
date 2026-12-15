"""Diagnostic pilot: dense graphs (WikiCS, PubMed), bad-view text (RoBERTa),
high-dim spectral k, and Platonic world-state fusion vs Text-Cosine and Sup-MLP."""

from __future__ import annotations

import numpy as np

from pgj.alignment import PlatonicAligner, fit_learned_link_operator
from pgj.baselines import score_text_cosine, train_and_score_supervised_mlp
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import evaluate_link_ranking
from pgj.struct_jepa import compute_spectral_struct_jepa


def diagnose(dataset: str, text_encoder: str, dims: list[int], seed: int = 0, max_eval: int = 4000) -> None:
    num_nodes, edges, text_emb, _ = load_tag_dataset(dataset, text_encoder=text_encoder)
    split = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)

    rng_ev = np.random.default_rng(seed + 99)
    test_no = split.test_new_old
    test_nn = split.test_new_new
    if len(test_no) > max_eval:
        test_no = test_no[rng_ev.choice(len(test_no), size=max_eval, replace=False)]
    if len(test_nn) > max_eval:
        test_nn = test_nn[rng_ev.choice(len(test_nn), size=max_eval, replace=False)]

    no_negs = sample_eval_negatives(
        test_no, split.obs_nodes, split.all_adj, query_col=1, target_col=0, num_neg=500, seed=seed + 1000
    )
    nn_negs = sample_eval_negatives(
        test_nn, split.test_nodes, split.all_adj, query_col=0, target_col=1, num_neg=500, seed=seed + 2000
    )

    obs_deg_local = split.obs_deg[split.obs_nodes]
    non_iso_local = np.where(obs_deg_local > 0)[0]
    avg_deg = float(obs_deg_local.mean())

    print(
        f"\n=== {dataset.upper()} | text={text_encoder} | N={num_nodes} | E_obs={len(split.obs_edges)} "
        f"| avg_deg={avg_deg:.1f} | obs_iso={np.mean(obs_deg_local==0):.1%} | eval_no={len(test_no)} | eval_nn={len(test_nn)} ===",
        flush=True,
    )

    # Raw text cosine
    tc_no = score_text_cosine(text_emb, test_no, no_negs, query_col=1, target_col=0)
    tc_nn = score_text_cosine(text_emb, test_nn, nn_negs, query_col=0, target_col=1)
    r_tc_no = evaluate_link_ranking(*tc_no)
    r_tc_nn = evaluate_link_ranking(*tc_nn)
    print(f"  {'Text-Cosine':<36} | NO MRR={r_tc_no['mrr']:.3f} H@10={r_tc_no['hits10']:.3f} AUC={r_tc_no['auc']:.3f} | NN MRR={r_tc_nn['mrr']:.3f} H@10={r_tc_nn['hits10']:.3f}", flush=True)

    # Sup-MLP
    mlp_no, mlp_nn = train_and_score_supervised_mlp(
        text_emb, split.obs_nodes, split.obs_edges,
        test_no, no_negs, test_nn, nn_negs,
        out_dim=128, epochs=120, seed=seed,
    )
    r_mlp_no = evaluate_link_ranking(*mlp_no)
    r_mlp_nn = evaluate_link_ranking(*mlp_nn)
    print(f"  {'Sup-MLP-Link (128d)':<36} | NO MRR={r_mlp_no['mrr']:.3f} H@10={r_mlp_no['hits10']:.3f} AUC={r_mlp_no['auc']:.3f} | NN MRR={r_mlp_nn['mrr']:.3f} H@10={r_mlp_nn['hits10']:.3f}", flush=True)

    # Also evaluate on non-isolated observed targets only (for diagnostic clarity)
    conn_mask = split.obs_deg[test_no[:, 0]] > 0

    for k in dims:
        s_ppr, eig_ppr = compute_spectral_struct_jepa(
            num_nodes, split.obs_edges, split.obs_nodes, dim=k, mode="ppr", ppr_alpha=0.85
        )

        # Raw Stiefel (no noisy text whitening)
        al = PlatonicAligner.fit(
            struct_all_obs=s_ppr[split.obs_nodes],
            text_all_obs=text_emb[split.obs_nodes],
            anchor_local_idx=non_iso_local,
            mode="stiefel",
            text_whiten=False,
            struct_whiten=False,
            l2_norm=True,
        )
        p_no = al.score_new_old(s_ppr, text_emb, test_no, no_negs)
        p_nn = al.score_new_new(text_emb, test_nn, nn_negs)
        r_no = evaluate_link_ranking(*p_no)
        r_nn = evaluate_link_ranking(*p_nn)
        r_no_conn = evaluate_link_ranking(p_no[0][conn_mask], p_no[1][conn_mask])
        print(
            f"  {f'Platonic-PPR Stiefel-Raw (k={k})':<36} | NO MRR={r_no['mrr']:.3f} H@10={r_no['hits10']:.3f} AUC={r_no['auc']:.3f} "
            f"(conn={r_no_conn['mrr']:.3f}) | NN MRR={r_nn['mrr']:.3f} H@10={r_nn['hits10']:.3f}",
            flush=True,
        )

        # Platonic Fusion in shared space: fuse observed node's structural state s_u with its rotated text Q t_u
        s_all = al.transform_struct(s_ppr)
        q_all = al.project_text(text_emb)
        for alpha in [0.3, 0.5, 0.7]:
            fused = alpha * s_all + (1.0 - alpha) * q_all
            fused = fused / (np.linalg.norm(fused, axis=1, keepdims=True) + 1e-12)
            u_pos = test_no[:, 0]
            v_q = test_no[:, 1]
            f_pos = np.sum(fused[u_pos] * q_all[v_q], axis=1)
            f_neg = np.einsum("ek,enk->en", q_all[v_q], fused[no_negs])
            rf = evaluate_link_ranking(f_pos, f_neg)
            print(
                f"  {f'Platonic-Fused (k={k}, a={alpha})':<36} | NO MRR={rf['mrr']:.3f} H@10={rf['hits10']:.3f} AUC={rf['auc']:.3f}",
                flush=True,
            )


if __name__ == "__main__":
    for ds, enc in [("wikics", "sbert"), ("wikics", "roberta"), ("pubmed", "sbert"), ("citeseer", "sbert"), ("citeseer", "roberta")]:
        diagnose(ds, enc, dims=[64, 128, 256], seed=0)
