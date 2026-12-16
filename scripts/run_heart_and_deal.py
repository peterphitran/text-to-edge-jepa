"""Experiment: HeaRT-style hard semantic negatives + DEAL (IJCAI 2020) baseline comparison.

Evaluates Text-Cosine, Sup-MLP-Link, DEAL (Pure Cross & Val-Fused), Platonic Spectral-PPR,
and Platonic SIGReg-JEPA (both Pure Q and Bayesian Score-Level Fusion) under:
  1. Standard 500 random filtered negatives (matching Table 1 / ogbl-citation2)
  2. HeaRT-style 500 hard semantic negatives (top-500 highest text-cosine non-neighbors)
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

from pgj.alignment import PlatonicAligner
from pgj.baselines import (
    score_deal_new_old,
    score_text_cosine,
    train_and_score_supervised_mlp,
    train_deal_encoders,
)
from pgj.data import (
    load_tag_dataset,
    make_cold_start_split,
    sample_eval_negatives,
    sample_hard_eval_negatives,
)
from pgj.metrics import evaluate_link_ranking
from pgj.struct_jepa import compute_spectral_struct_jepa, train_sigreg_struct_jepa


CONFIGS = [
    ("cora", "sbert"),
    ("citeseer", "llmgpt_text-embedding-3-large"),
    ("pubmed", "roberta"),
    ("wikics", "llmicl_primary"),
]
SEEDS = [0, 1, 2]
DIM = 128
NUM_NEG = 500


def _best_tau0(aligner, s_all, t_emb, split, val_negs, seed):
    best_t, best_mrr = 3.0, -1.0
    for tau0 in [0.5, 1.0, 2.0, 4.0, 8.0, 16.0]:
        vp, vn = aligner.score_new_old_bayes_fused(
            s_all, t_emb, split.obs_deg, split.obs_nodes,
            split.val_new_old, val_negs, tau0=tau0, seed=seed,
        )
        mrr = evaluate_link_ranking(vp, vn)["mrr"]
        if mrr > best_mrr:
            best_mrr, best_t = mrr, tau0
    return best_t


def _best_deal_alpha(za, zs, split, val_negs):
    best_a, best_mrr = 0.5, -1.0
    for a in [0.0, 0.2, 0.4, 0.5, 0.6, 0.8, 1.0]:
        vp, vn = score_deal_new_old(za, zs, split.val_new_old, val_negs, alpha_struct=a)
        mrr = evaluate_link_ranking(vp, vn)["mrr"]
        if mrr > best_mrr:
            best_mrr, best_a = mrr, a
    return best_a


def run() -> None:
    t0 = time.time()
    out = {}

    for ds_name, enc_name in CONFIGS:
        key = f"{ds_name}/{enc_name}"
        print(f"\n=== {key} ===", flush=True)
        num_nodes, edges, text_emb, _ = load_tag_dataset(ds_name, text_encoder=enc_name)

        seed_rows = []
        for seed in SEEDS:
            split = make_cold_start_split(num_nodes, edges, seed=seed)
            obs_local_non_iso = np.where(split.obs_deg[split.obs_nodes] > 0)[0]

            # 1. Standard 500 random filtered negatives (val + test)
            val_rand = sample_eval_negatives(
                split.val_new_old, split.obs_nodes, split.all_adj,
                query_col=1, target_col=0, num_neg=NUM_NEG, seed=100 + seed,
            )
            test_rand = sample_eval_negatives(
                split.test_new_old, split.obs_nodes, split.all_adj,
                query_col=1, target_col=0, num_neg=NUM_NEG, seed=200 + seed,
            )
            # 2. HeaRT-style 500 hard semantic negatives (top-500 highest text-cosine non-neighbors)
            val_hard = sample_hard_eval_negatives(
                split.val_new_old, split.obs_nodes, split.all_adj,
                text_emb, query_col=1, num_neg=NUM_NEG,
            )
            test_hard = sample_hard_eval_negatives(
                split.test_new_old, split.obs_nodes, split.all_adj,
                text_emb, query_col=1, num_neg=NUM_NEG,
            )

            # Fit encoders once per seed
            s_spec, _ = compute_spectral_struct_jepa(num_nodes, split.obs_edges, split.obs_nodes, dim=DIM)
            al_spec = PlatonicAligner.fit(
                s_spec[split.obs_nodes], text_emb[split.obs_nodes], obs_local_non_iso,
                text_whiten=False, struct_whiten=False,
            )

            s_sig = train_sigreg_struct_jepa(
                num_nodes, split.obs_edges, split.obs_nodes, dim=DIM, epochs=120, seed=seed,
            )
            al_sig = PlatonicAligner.fit(
                s_sig[split.obs_nodes], text_emb[split.obs_nodes], obs_local_non_iso,
                text_whiten=False, struct_whiten=False,
            )

            za_deal, zs_deal = train_deal_encoders(
                text_emb, split.obs_nodes, split.obs_edges,
                hidden_dim=256, out_dim=DIM, epochs=200, seed=seed,
            )

            # Supervised MLP baseline scored on both random & hard negatives
            (mlp_rp, mlp_rn), _ = train_and_score_supervised_mlp(
                text_emb, split.obs_nodes, split.obs_edges,
                split.test_new_old, test_rand, np.zeros((0, 2), dtype=np.int64), np.zeros((0, 0), dtype=np.int64),
                hidden_dim=256, out_dim=DIM, epochs=150, seed=seed,
            )
            (mlp_hp, mlp_hn), _ = train_and_score_supervised_mlp(
                text_emb, split.obs_nodes, split.obs_edges,
                split.test_new_old, test_hard, np.zeros((0, 2), dtype=np.int64), np.zeros((0, 0), dtype=np.int64),
                hidden_dim=256, out_dim=DIM, epochs=150, seed=seed,
            )

            # Evaluate under BOTH protocols (random filtered vs HeaRT hard semantic)
            res = {}
            for proto, v_neg, t_neg, mlp_pair in [
                ("random", val_rand, test_rand, (mlp_rp, mlp_rn)),
                ("hard", val_hard, test_hard, (mlp_hp, mlp_hn)),
            ]:
                tc_p, tc_n = score_text_cosine(text_emb, split.test_new_old, t_neg, query_col=1, target_col=0)
                dc_p, dc_n = score_deal_new_old(za_deal, zs_deal, split.test_new_old, t_neg, alpha_struct=1.0)
                best_a = _best_deal_alpha(za_deal, zs_deal, split, v_neg)
                df_p, df_n = score_deal_new_old(za_deal, zs_deal, split.test_new_old, t_neg, alpha_struct=best_a)

                sp_p, sp_n = al_spec.score_new_old(s_spec, text_emb, split.test_new_old, t_neg)
                tau_sp = _best_tau0(al_spec, s_spec, text_emb, split, v_neg, seed)
                sb_p, sb_n = al_spec.score_new_old_bayes_fused(
                    s_spec, text_emb, split.obs_deg, split.obs_nodes,
                    split.test_new_old, t_neg, tau0=tau_sp, seed=seed,
                )

                sg_p, sg_n = al_sig.score_new_old(s_sig, text_emb, split.test_new_old, t_neg)
                tau_sg = _best_tau0(al_sig, s_sig, text_emb, split, v_neg, seed)
                gb_p, gb_n = al_sig.score_new_old_bayes_fused(
                    s_sig, text_emb, split.obs_deg, split.obs_nodes,
                    split.test_new_old, t_neg, tau0=tau_sg, seed=seed,
                )

                res[proto] = {
                    "Text-Cosine": evaluate_link_ranking(tc_p, tc_n),
                    "Sup-MLP": evaluate_link_ranking(mlp_pair[0], mlp_pair[1]),
                    "DEAL-Cross": evaluate_link_ranking(dc_p, dc_n),
                    "DEAL-Fused": evaluate_link_ranking(df_p, df_n),
                    "Spectral-Pure": evaluate_link_ranking(sp_p, sp_n),
                    "Spectral-Bayes": evaluate_link_ranking(sb_p, sb_n),
                    "SIGReg-Pure": evaluate_link_ranking(sg_p, sg_n),
                    "SIGReg-Bayes": evaluate_link_ranking(gb_p, gb_n),
                    "deal_alpha": best_a,
                    "tau_spec": tau_sp,
                    "tau_sig": tau_sg,
                }

            seed_rows.append(res)
            print(
                f"  seed {seed} | RAND MRR: TC={res['random']['Text-Cosine']['mrr']:.3f} "
                f"MLP={res['random']['Sup-MLP']['mrr']:.3f} DEAL={res['random']['DEAL-Fused']['mrr']:.3f} "
                f"SpecB={res['random']['Spectral-Bayes']['mrr']:.3f} SigB={res['random']['SIGReg-Bayes']['mrr']:.3f} "
                f"| HARD MRR: TC={res['hard']['Text-Cosine']['mrr']:.3f} "
                f"MLP={res['hard']['Sup-MLP']['mrr']:.3f} DEAL={res['hard']['DEAL-Fused']['mrr']:.3f} "
                f"SpecB={res['hard']['Spectral-Bayes']['mrr']:.3f} SigB={res['hard']['SIGReg-Bayes']['mrr']:.3f}",
                flush=True,
            )

        # Aggregate mean & std across 3 seeds
        agg = {}
        for proto in ["random", "hard"]:
            agg[proto] = {}
            for m in ["Text-Cosine", "Sup-MLP", "DEAL-Cross", "DEAL-Fused", "Spectral-Pure", "Spectral-Bayes", "SIGReg-Pure", "SIGReg-Bayes"]:
                agg[proto][m] = {
                    met: float(np.mean([r[proto][m][met] for r in seed_rows]))
                    for met in ["mrr", "hits10", "auc"]
                }
        out[key] = {"mean": agg, "seeds": seed_rows}

    Path("outputs").mkdir(exist_ok=True)
    out_path = Path("outputs/heart_and_deal.json")
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nDone in {time.time() - t0:.1f}s -> {out_path}", flush=True)


if __name__ == "__main__":
    run()
