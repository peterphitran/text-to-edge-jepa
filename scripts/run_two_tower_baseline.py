"""Tuned two-tower text baseline trained directly on observed links, on Table 1's exact splits.

A shared text tower maps each node's frozen text embedding to a unit vector, and a link is
scored by the dot product. Settings (loss, width, learning rate, stopping epoch) are chosen per
seed on validation cold-start MRR. A fused variant mixes the tower score with full text cosine
using a fixed weight chosen on validation, and a degree-adaptive variant reuses PGJ's rule
w = d / (d + tau0) on the existing node's observed degree, with tau0 chosen on validation. Text-Cosine, the existing Sup-MLP-Link baseline, and
SIGReg-JEPA v2 (pure and Bayes) are rerun on the same splits and negatives for comparison.
"""

from __future__ import annotations

import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from pgj.alignment import _chunked_neg_score, fit_gcv_ridge_aligner
from pgj.baselines import score_text_cosine, train_and_score_supervised_mlp
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import evaluate_link_ranking
from pgj.struct_jepa import train_sigreg_struct_jepa

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sigreg_settings import sigreg_args  # noqa: E402

PLAN = [
    ("cora", "sbert"),
    ("citeseer", "sbert"),
    ("citeseer", "llmgpt_text-embedding-3-large"),
    ("wikics", "sbert"),
    ("wikics", "llmicl_primary"),
    ("pubmed", "sbert"),
    ("bookhis", "sbert"),
]
GRID = list(itertools.product(["infonce", "bce"], [256, 1024], [1e-3, 3e-3]))
MAX_EPOCHS = 200
EVAL_EVERY = 10
PATIENCE = 3
SEEDS = [0, 1, 2]
DEV = torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
TAU_GRID = [0.1, 0.5, 1.5, 3.0, 8.0, 20.0]
METRICS = ["mrr", "hits10", "auc"]


class Tower(nn.Module):
    def __init__(self, in_d: int, hid_d: int, out_d: int = 128):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(in_d, hid_d), nn.GELU(), nn.Dropout(0.1), nn.Linear(hid_d, out_d))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return F.normalize(self.net(x), dim=-1)


def _embed(model: Tower, x: torch.Tensor) -> np.ndarray:
    model.eval()
    with torch.no_grad():
        z = torch.cat([model(x[i : i + 8192]) for i in range(0, len(x), 8192)]).cpu().numpy()
    model.train()
    return z.astype(np.float64)


def _rank_scores(z: np.ndarray, pos: np.ndarray, negs: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    q = z[pos[:, 1]]
    return np.sum(q * z[pos[:, 0]], axis=1), _chunked_neg_score(q, z, negs)


def train_tower(
    x: torch.Tensor, obs_nodes: np.ndarray, obs_edges: np.ndarray, loss_kind: str, hid: int, lr: float,
    val_pos: np.ndarray, val_negs: np.ndarray, seed: int,
) -> tuple[float, np.ndarray]:
    """Train one configuration with early stopping on validation MRR; return (best val MRR, embeddings)."""
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = Tower(x.shape[1], hid).to(DEV)
    log_temp = nn.Parameter(torch.tensor(np.log(10.0), dtype=torch.float32, device=DEV))
    opt = torch.optim.AdamW(list(model.parameters()) + [log_temp], lr=lr, weight_decay=1e-4)
    edges = np.concatenate([obs_edges, obs_edges[:, ::-1]])
    batch = 2048
    best_mrr, best_z, bad_evals = -1.0, None, 0
    for epoch in range(1, MAX_EPOCHS + 1):
        perm = rng.permutation(len(edges))
        for s in range(0, len(edges), batch):
            b = edges[perm[s : s + batch]]
            zu = model(x[torch.as_tensor(b[:, 0], device=DEV)])
            zv = model(x[torch.as_tensor(b[:, 1], device=DEV)])
            t = log_temp.exp()
            if loss_kind == "infonce":
                logits = zu @ zv.T * t
                tgt = torch.arange(len(b), device=DEV)
                loss = 0.5 * (F.cross_entropy(logits, tgt) + F.cross_entropy(logits.T, tgt))
            else:
                nu = torch.as_tensor(rng.choice(obs_nodes, size=3 * len(b)), device=DEV)
                nv = torch.as_tensor(rng.choice(obs_nodes, size=3 * len(b)), device=DEV)
                pos_l = (zu * zv).sum(-1) * t
                neg_l = (model(x[nu]) * model(x[nv])).sum(-1) * t
                loss = F.binary_cross_entropy_with_logits(pos_l, torch.ones_like(pos_l)) + F.binary_cross_entropy_with_logits(
                    neg_l, torch.zeros_like(neg_l)
                )
            opt.zero_grad()
            loss.backward()
            opt.step()
        if epoch % EVAL_EVERY == 0:
            z = _embed(model, x)
            mrr = evaluate_link_ranking(*_rank_scores(z, val_pos, val_negs))["mrr"]
            if mrr > best_mrr:
                best_mrr, best_z, bad_evals = mrr, z, 0
            else:
                bad_evals += 1
                if bad_evals >= PATIENCE:
                    break
    return best_mrr, best_z


def calibrated(pos: np.ndarray, neg: np.ndarray, cal: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    mu, sd = float(cal.mean()), float(cal.std()) + 1e-8
    return (pos - mu) / sd, (neg - mu) / sd


def run_seed(ds: str, enc: str, seed: int) -> tuple[dict, np.ndarray]:
    """Run every method on one cold-start split; return per-method metrics and the tower's node vectors."""
    t0 = time.time()
    num_nodes, edges, t_emb, _ = load_tag_dataset(ds, text_encoder=enc)
    sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
    rng = np.random.default_rng(seed + 99)
    cap = 3000
    val_no = sp.val_new_old[rng.choice(len(sp.val_new_old), size=cap, replace=False)] if len(sp.val_new_old) > cap else sp.val_new_old
    test_no = sp.test_new_old[rng.choice(len(sp.test_new_old), size=cap, replace=False)] if len(sp.test_new_old) > cap else sp.test_new_old
    val_negs = sample_eval_negatives(val_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=200, seed=seed + 500)
    test_negs = sample_eval_negatives(test_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
    non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]
    r: dict = {}

    r["Text-Cosine"] = evaluate_link_ranking(*score_text_cosine(t_emb, test_no, test_negs, 1, 0))
    (mlp_no, _) = train_and_score_supervised_mlp(
        t_emb, sp.obs_nodes, sp.obs_edges, test_no, test_negs, np.zeros((0, 2), dtype=np.int64), np.zeros((0, 0), dtype=np.int64), seed=seed
    )
    r["Sup-MLP-Link (existing)"] = evaluate_link_ranking(*mlp_no)

    # SIGReg-JEPA v2, exactly as in the Table 1 runner
    s_sig = train_sigreg_struct_jepa(
        num_nodes, sp.obs_edges, sp.obs_nodes, dim=128, ppr_alpha=0.85, max_steps=8,
        sigreg_weight=0.05, lr=3e-2, seed=seed, uniform_reg=True, **sigreg_args(ds),
    )
    al, _ = fit_gcv_ridge_aligner(s_sig[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso, polar=True)
    best_tau, best_v = 3.0, -1.0
    for tau0 in TAU_GRID:
        v = evaluate_link_ranking(*al.score_new_old_bayes_fused(s_sig, t_emb, sp.obs_deg, sp.obs_nodes, val_no, val_negs, tau0=tau0, seed=seed))["mrr"]
        if v > best_v:
            best_tau, best_v = tau0, v
    r["SIGReg-JEPA v2 [Pure]"] = evaluate_link_ranking(*al.score_new_old(s_sig, t_emb, test_no, test_negs))
    r["SIGReg-JEPA v2 [Bayes]"] = evaluate_link_ranking(
        *al.score_new_old_bayes_fused(s_sig, t_emb, sp.obs_deg, sp.obs_nodes, test_no, test_negs, tau0=best_tau, seed=seed)
    )

    # Tuned two-tower: pick configuration on validation
    x64 = t_emb.astype(np.float64)
    mu, sd = x64[sp.obs_nodes].mean(0), x64[sp.obs_nodes].std(0) + 1e-6
    x = torch.tensor((x64 - mu) / sd, dtype=torch.float32, device=DEV)
    best = (-1.0, None, None)
    for loss_kind, hid, lr in GRID:
        v, z = train_tower(x, sp.obs_nodes, sp.obs_edges, loss_kind, hid, lr, val_no, val_negs, seed)
        if v > best[0]:
            best = (v, z, (loss_kind, hid, lr))
    z_tt = best[1]
    r["Two-Tower (tuned) [Pure]"] = evaluate_link_ranking(*_rank_scores(z_tt, test_no, test_negs))
    r["Two-Tower (tuned) [Pure]"]["config"] = list(best[2])

    # Both fusions mix the calibrated tower score with full text cosine; their weights are chosen on validation
    t_unit = t_emb / (np.linalg.norm(t_emb, axis=1, keepdims=True) + 1e-12)
    ru = rng.choice(sp.obs_nodes[non_iso], size=5000)
    rv = rng.choice(sp.obs_nodes[non_iso], size=5000)
    cal_tt = np.sum(z_tt[ru] * z_tt[rv], axis=1)
    cal_tc = np.sum(t_unit[ru] * t_unit[rv], axis=1)

    def fused(pos: np.ndarray, negs: np.ndarray, a: float | None = None, tau0: float | None = None) -> tuple[np.ndarray, np.ndarray]:
        tp, tn = calibrated(*_rank_scores(z_tt, pos, negs), cal_tt)
        cp, cn = calibrated(*_rank_scores(t_unit, pos, negs), cal_tc)
        if tau0 is None:
            wp, wn = a, a
        else:
            dp = sp.obs_deg[pos[:, 0]].astype(np.float64)
            dn = sp.obs_deg[negs].astype(np.float64)
            wp, wn = dp / (dp + tau0), dn / (dn + tau0)
        return wp * tp + (1 - wp) * cp, wn * tn + (1 - wn) * cn

    alphas = np.round(np.linspace(0, 1, 11), 2)
    a_best = max(alphas, key=lambda a: evaluate_link_ranking(*fused(val_no, val_negs, a=a))["mrr"])
    r["Two-Tower (tuned) + Text [Fused]"] = evaluate_link_ranking(*fused(test_no, test_negs, a=a_best))
    r["Two-Tower (tuned) + Text [Fused]"]["alpha"] = float(a_best)
    t_best = max(TAU_GRID, key=lambda t: evaluate_link_ranking(*fused(val_no, val_negs, tau0=t))["mrr"])
    r["Two-Tower (tuned) + Text [Degree-adaptive]"] = evaluate_link_ranking(*fused(test_no, test_negs, tau0=t_best))
    r["Two-Tower (tuned) + Text [Degree-adaptive]"]["tau0"] = float(t_best)
    print(f"{ds}/{enc} seed {seed}: tower config {best[2]}, alpha {a_best}, tau0 {t_best} ({time.time() - t0:.0f}s)", flush=True)
    return r, z_tt.astype(np.float32)


def aggregate(runs: list[dict]) -> dict:
    agg = {m: {k: {"mean": float(np.mean([x_[m][k] for x_ in runs])), "std": float(np.std([x_[m][k] for x_ in runs]))} for k in METRICS}
           for m in runs[0]}
    agg["_configs"] = [x_["Two-Tower (tuned) [Pure]"]["config"] for x_ in runs]
    agg["_alphas"] = [x_["Two-Tower (tuned) + Text [Fused]"]["alpha"] for x_ in runs]
    agg["_tau0s"] = [x_["Two-Tower (tuned) + Text [Degree-adaptive]"]["tau0"] for x_ in runs]
    return agg


def write_results(per_seed: dict[tuple[str, str], list[dict]], out_path: Path) -> None:
    results = {}
    for (ds, enc), runs in per_seed.items():
        agg = aggregate(runs)
        results[f"{ds}/{enc}"] = agg
        print(f"\n{ds.upper()} / {enc} ({len(runs)} seeds, 500 negatives)")
        for m, a in agg.items():
            if not m.startswith("_"):
                print(f"  {m:<44} MRR={a['mrr']['mean']:.3f}±{a['mrr']['std']:.3f}  Hits@10={a['hits10']['mean']:.3f}  AUC={a['auc']['mean']:.3f}")
    out_path.write_text(json.dumps(results, indent=2))


def main() -> None:
    z_dir = Path("outputs/two_tower_z")
    z_dir.mkdir(parents=True, exist_ok=True)
    per_seed: dict[tuple[str, str], list[dict]] = {}
    for ds, enc in PLAN:
        for seed in SEEDS:
            r, z = run_seed(ds, enc, seed)
            np.save(z_dir / f"{ds}_{enc}_seed{seed}.npy", z)
            per_seed.setdefault((ds, enc), []).append(r)
    write_results(per_seed, Path("outputs/two_tower_baseline.json"))


if __name__ == "__main__":
    main()
