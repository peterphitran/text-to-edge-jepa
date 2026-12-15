"""Multi-seed 2x2 Good/Bad View Study (Structure x Text) with validation-tuned fusion."""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import torch
from huggingface_hub import hf_hub_download
from transformers import AutoModel, AutoTokenizer

from pgj.alignment import PlatonicAligner
from pgj.baselines import (
    score_text_cosine,
    train_and_score_graphsage,
    train_and_score_supervised_mlp,
)
from pgj.data import (
    HF_REPO,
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


def encode_platonic_wiki_bert(dataset: str, data_dir: Path = Path("data/raw")) -> np.ndarray:
    """Encode raw node texts with Balestriero & LeCun's galilai-group/platonic-jepa-wiki-bert-l."""
    cache_path = data_dir / dataset / "platonic_wiki_bert_l_x.pt"
    if cache_path.exists():
        return torch.load(cache_path, weights_only=False).numpy().astype(np.float32)

    raw_path = hf_hub_download(
        HF_REPO, filename=f"{dataset}/raw_texts.pt", repo_type="dataset", local_dir=str(data_dir)
    )
    texts = torch.load(raw_path, weights_only=False)
    texts = [str(t) if t is not None else "" for t in texts]

    model_id = "galilai-group/platonic-jepa-wiki-bert-l"
    dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    print(f"Encoding {dataset} ({len(texts)} nodes) with {model_id} on {dev}...", flush=True)
    tok = AutoTokenizer.from_pretrained(model_id)
    model = AutoModel.from_pretrained(model_id, add_pooling_layer=False).to(dev).eval()

    chunks = []
    bs = 128
    with torch.no_grad():
        for i in range(0, len(texts), bs):
            batch = tok(
                texts[i : i + bs],
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=64,
            ).to(dev)
            z = model(**batch).last_hidden_state[:, 0].cpu()
            chunks.append(z)
    out = torch.cat(chunks, dim=0)
    torch.save(out, cache_path)
    return out.numpy().astype(np.float32)


def load_text_embeddings(dataset: str, encoder: str, data_dir: Path = Path("data/raw")) -> np.ndarray:
    if encoder == "platonic_wiki_bert_l":
        return encode_platonic_wiki_bert(dataset, data_dir=data_dir)
    _, _, emb, _ = load_tag_dataset(dataset, text_encoder=encoder, data_dir=data_dir)
    return emb


def select_tau0_on_val(
    aligner: PlatonicAligner,
    struct_emb: np.ndarray,
    text_emb: np.ndarray,
    obs_deg: np.ndarray,
    val_no: np.ndarray,
    val_no_negs: np.ndarray,
) -> float:
    """Select single fusion scalar tau0 strictly on validation New-to-Existing MRR."""
    best_tau = 3.0
    best_mrr = -1.0
    for tau0 in [0.05, 0.5, 1.5, 3.0, 8.0, 25.0]:
        sc = aligner.score_new_old_fused(struct_emb, text_emb, obs_deg, val_no, val_no_negs, tau0=tau0)
        mrr = evaluate_link_ranking(*sc)["mrr"]
        if mrr > best_mrr:
            best_mrr = mrr
            best_tau = tau0
    return best_tau


def run_dataset_study(
    dataset: str,
    text_encoders: list[str],
    dim: int = 128,
    seeds: list[int] = [0, 1, 2],
    max_eval: int = 3000,
) -> dict:
    num_nodes, edges, _, _ = load_tag_dataset(dataset, text_encoder="sbert")
    # Preload all text embeddings once per dataset
    text_embs = {enc: load_text_embeddings(dataset, enc) for enc in text_encoders}

    all_seed_res = []
    for seed in seeds:
        t0 = time.time()
        split = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
        rng = np.random.default_rng(seed + 99)

        def _cap(arr: np.ndarray) -> np.ndarray:
            if len(arr) > max_eval:
                return arr[rng.choice(len(arr), size=max_eval, replace=False)]
            return arr

        val_no = _cap(split.val_new_old)
        test_no = _cap(split.test_new_old)
        test_nn = _cap(split.test_new_new)

        val_no_negs = sample_eval_negatives(val_no, split.obs_nodes, split.all_adj, 1, 0, num_neg=200, seed=seed + 500)
        test_no_negs = sample_eval_negatives(test_no, split.obs_nodes, split.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
        test_nn_negs = sample_eval_negatives(test_nn, split.test_nodes, split.all_adj, 0, 1, num_neg=500, seed=seed + 2000)

        obs_deg_local = split.obs_deg[split.obs_nodes]
        non_iso_local = np.where(obs_deg_local > 0)[0]
        sub_loc = rng.choice(non_iso_local, size=min(500, len(non_iso_local)), replace=False)
        sub_ids = split.obs_nodes[sub_loc]

        # Build the 3 structural encoders ONCE per seed (strictly topology-only!)
        s_ppr, _ = compute_spectral_struct_jepa(num_nodes, split.obs_edges, split.obs_nodes, dim=dim, mode="ppr")
        sig_epochs = 200 if len(split.obs_edges) > 20000 else 140
        s_sig = train_sigreg_struct_jepa(
            num_nodes, split.obs_edges, split.obs_nodes, dim=dim,
            ppr_alpha=0.85, max_steps=8, epochs=sig_epochs, sigreg_weight=0.05, lr=3e-2, seed=seed,
        )
        s_bad = train_badview_struct_ssl(
            num_nodes, split.obs_edges, split.obs_nodes, dim=dim, epochs=120, seed=seed,
        )
        struct_encoders = {
            "Spectral-PPR": s_ppr,
            "SIGReg-JEPA": s_sig,
            "BadView-SSL": s_bad,
        }

        seed_out: dict = {}
        for enc_name, t_emb in text_embs.items():
            enc_res: dict = {}
            enc_res["Text-Cosine"] = {
                "new_old": evaluate_link_ranking(*score_text_cosine(t_emb, test_no, test_no_negs, 1, 0)),
                "new_new": evaluate_link_ranking(*score_text_cosine(t_emb, test_nn, test_nn_negs, 0, 1)),
            }

            # Supervised MLP baseline per text encoder
            mlp_no, mlp_nn = train_and_score_supervised_mlp(
                t_emb, split.obs_nodes, split.obs_edges,
                test_no, test_no_negs, test_nn, test_nn_negs,
                out_dim=dim, epochs=120, seed=seed,
            )
            enc_res["Sup-MLP-Link"] = {
                "new_old": evaluate_link_ranking(*mlp_no),
                "new_new": evaluate_link_ranking(*mlp_nn),
            }

            # Evaluate GraphSAGE on sbert (representative GNN baseline)
            if enc_name == "sbert" and num_nodes <= 15000:
                sage_no, sage_nn = train_and_score_graphsage(
                    t_emb, split.obs_nodes, split.obs_edges,
                    test_no, test_no_negs, test_nn, test_nn_negs,
                    out_dim=dim, epochs=120, seed=seed,
                )
                enc_res["GraphSAGE-ColdStart"] = {
                    "new_old": evaluate_link_ranking(*sage_no),
                    "new_new": evaluate_link_ranking(*sage_nn),
                }

            for s_name, s_emb in struct_encoders.items():
                al = PlatonicAligner.fit(
                    s_emb[split.obs_nodes], t_emb[split.obs_nodes], non_iso_local,
                    mode="stiefel", text_whiten=False, struct_whiten=False, l2_norm=True,
                )
                tau0 = select_tau0_on_val(al, s_emb, t_emb, split.obs_deg, val_no, val_no_negs)
                no_pure = evaluate_link_ranking(*al.score_new_old(s_emb, t_emb, test_no, test_no_negs))
                no_fused = evaluate_link_ranking(*al.score_new_old_fused(s_emb, t_emb, split.obs_deg, test_no, test_no_negs, tau0=tau0))
                nn_pure = evaluate_link_ranking(*al.score_new_new(t_emb, test_nn, test_nn_negs))

                mknn = mutual_knn_alignment(al.transform_struct(s_emb[sub_ids]), al.project_text(t_emb[sub_ids]), k=10)
                cka = linear_cka(al.transform_struct(s_emb[sub_ids]), al.project_text(t_emb[sub_ids]))
                enc_res[s_name] = {
                    "pure_no": no_pure,
                    "fused_no": no_fused,
                    "pure_nn": nn_pure,
                    "tau0": tau0,
                    "mknn10": mknn,
                    "cka": cka,
                }
            seed_out[enc_name] = enc_res

        print(f"Finished {dataset} seed={seed} in {time.time() - t0:.1f}s", flush=True)
        all_seed_res.append(seed_out)

    # Aggregate mean/std across seeds
    agg: dict = {}
    for enc_name in text_encoders:
        agg[enc_name] = {}
        for k in all_seed_res[0][enc_name]:
            if k in ("Text-Cosine", "Sup-MLP-Link", "GraphSAGE-ColdStart"):
                agg[enc_name][k] = {
                    reg: {
                        met: {
                            "mean": float(np.nanmean([sr[enc_name][k][reg][met] for sr in all_seed_res])),
                            "std": float(np.nanstd([sr[enc_name][k][reg][met] for sr in all_seed_res])),
                        }
                        for met in ["mrr", "hits10", "auc"]
                    }
                    for reg in ["new_old", "new_new"]
                }
            else:
                agg[enc_name][k] = {
                    reg: {
                        met: {
                            "mean": float(np.nanmean([sr[enc_name][k][reg][met] for sr in all_seed_res])),
                            "std": float(np.nanstd([sr[enc_name][k][reg][met] for sr in all_seed_res])),
                        }
                        for met in ["mrr", "hits10", "auc"]
                    }
                    for reg in ["pure_no", "fused_no", "pure_nn"]
                }
                for ex in ["mknn10", "cka", "tau0"]:
                    vals = [sr[enc_name][k][ex] for sr in all_seed_res]
                    agg[enc_name][k][ex] = {"mean": float(np.nanmean(vals)), "std": float(np.nanstd(vals))}

    return agg


def main() -> None:
    out_path = Path("outputs/study_2x2_v1.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    full = {}

    plan = [
        ("cora", ["roberta", "sbert", "llmicl_primary", "llmgpt_text-embedding-3-large", "platonic_wiki_bert_l"], 128),
        ("citeseer", ["roberta", "sbert", "llmicl_primary", "llmgpt_text-embedding-3-large", "platonic_wiki_bert_l"], 128),
        ("wikics", ["roberta", "sbert", "llmicl_primary", "llmgpt_text-embedding-3-large", "platonic_wiki_bert_l"], 128),
        ("pubmed", ["roberta", "sbert", "llmicl_primary"], 128),
        ("bookhis", ["roberta", "sbert"], 128),
    ]

    for ds, encs, dim in plan:
        print(f"\n========== DATASET: {ds.upper()} ==========", flush=True)
        full[ds] = run_dataset_study(ds, encs, dim=dim, seeds=[0, 1, 2])
        out_path.write_text(json.dumps(full, indent=2))
        # Print concise summary for this dataset
        for enc in encs:
            r = full[ds][enc]
            tc = r["Text-Cosine"]["new_old"]["mrr"]["mean"]
            mlp = r["Sup-MLP-Link"]["new_old"]["mrr"]["mean"]
            ppr_p = r["Spectral-PPR"]["pure_no"]["mrr"]["mean"]
            ppr_f = r["Spectral-PPR"]["fused_no"]["mrr"]["mean"]
            sig_p = r["SIGReg-JEPA"]["pure_no"]["mrr"]["mean"]
            sig_f = r["SIGReg-JEPA"]["fused_no"]["mrr"]["mean"]
            bad_p = r["BadView-SSL"]["pure_no"]["mrr"]["mean"]
            mknn_ppr = r["Spectral-PPR"]["mknn10"]["mean"]
            mknn_sig = r["SIGReg-JEPA"]["mknn10"]["mean"]
            mknn_bad = r["BadView-SSL"]["mknn10"]["mean"]
            print(
                f"  {enc:<30} | TC={tc:.3f} MLP={mlp:.3f} | "
                f"PPR(p={ppr_p:.3f},f={ppr_f:.3f},mKNN={mknn_ppr:.3f}) | "
                f"SIGReg(p={sig_p:.3f},f={sig_f:.3f},mKNN={mknn_sig:.3f}) | "
                f"BadView(p={bad_p:.3f},mKNN={mknn_bad:.3f})",
                flush=True,
            )

    print(f"\nAll done! Saved to {out_path}", flush=True)


if __name__ == "__main__":
    main()
