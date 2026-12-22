"""Does the degree gate matter, or does any mix of structure and text do as well?

Holds the component scores, calibration, validation edges and candidate sets fixed, and changes
only how the calibrated structure z-score zs and text z-score zt are combined (SBERT, Table 1 splits):

  Degree only                 log(1 + d_u): a pure popularity score
  Fixed w                     w * zs + (1 - w) * zt, w chosen on validation
  Fixed w + degree prior      the same plus beta * log(1 + d_u), (w, beta) chosen on validation
  Degree gate                 w(d_u) = d_u / (d_u + tau0), tau0 chosen on validation (PGJ)
  Degree gate + degree prior  the gate plus beta * log(1 + d_u), (tau0, beta) chosen on validation

for both structural encoders (SIGReg-JEPA and Spectral-PPR), scored against 500 random negatives
and 100 degree-matched negatives. Every variant is selected on random validation negatives, as the
deployed method would be. Per-edge reciprocal ranks are saved so differences can be paired.

    uv run python scripts/run_gate_ablation.py --from-raw   # summarize outputs/gate_ablation_raw.json
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pgj.alignment import fit_gcv_ridge_aligner  # noqa: E402
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives  # noqa: E402
from pgj.struct_jepa import compute_spectral_struct_jepa, train_sigreg_struct_jepa  # noqa: E402
from scripts.run_calibrated_fusion import PairScorer  # noqa: E402
from scripts.run_degree_breakdown import reciprocal_ranks  # noqa: E402
from scripts.run_degree_matched_negatives import degree_matched_negatives  # noqa: E402
from scripts.sigreg_settings import sigreg_args  # noqa: E402

DATASETS = ["cora", "citeseer", "pubmed", "wikics", "bookhis"]
ENCODERS = ["SIGReg-JEPA", "Spectral-PPR"]
SEEDS = [0, 1, 2]
TAU_GRID = [0.1, 0.5, 1.5, 3.0, 8.0, 20.0]
W_GRID = [round(i * 0.05, 2) for i in range(21)]
BETA_GRID = [0.0, 0.05, 0.1, 0.2, 0.4, 0.8, 1.6]
VARIANTS = ["Text", "Structure", "Degree only", "Fixed w", "Fixed w + degree prior", "Degree gate", "Degree gate + degree prior"]
COMPARISONS = [
    ("Degree gate", "Fixed w"),
    ("Degree gate", "Fixed w + degree prior"),
    ("Degree gate + degree prior", "Fixed w + degree prior"),
    ("Fixed w", "Text"),
]


def combine(z: dict, lp: np.ndarray, ln: np.ndarray, gate: str, param: float, beta: float, dp: np.ndarray, dn: np.ndarray):
    """Mix calibrated z-scores; gate is 'fixed' (param = w) or 'degree' (param = tau0)."""
    if gate == "fixed":
        wp = wn = param
    else:
        wp, wn = dp / (dp + param), dn / (dn + param)
    return (wp * z["zs_p"] + (1 - wp) * z["zt_p"] + beta * lp, wn * z["zs_n"] + (1 - wn) * z["zt_n"] + beta * ln)


def select(zv: dict, dv_p: np.ndarray, dv_n: np.ndarray, gate: str, grid: list[float], betas: list[float]) -> tuple[float, float]:
    lp, ln = np.log1p(dv_p), np.log1p(dv_n)
    return max(
        itertools.product(grid, betas),
        key=lambda pb: reciprocal_ranks(*combine(zv, lp, ln, gate, pb[0], pb[1], dv_p, dv_n)).mean(),
    )


def run_seed(ds: str, seed: int) -> dict:
    num_nodes, edges, t_emb, _ = load_tag_dataset(ds, text_encoder="sbert")
    sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
    rng = np.random.default_rng(seed + 99)
    cap = 3000
    val_no = sp.val_new_old[rng.choice(len(sp.val_new_old), size=cap, replace=False)] if len(sp.val_new_old) > cap else sp.val_new_old
    test_no = sp.test_new_old[rng.choice(len(sp.test_new_old), size=cap, replace=False)] if len(sp.test_new_old) > cap else sp.test_new_old
    val_negs = sample_eval_negatives(val_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=200, seed=seed + 500)
    test_sets = {
        "random": sample_eval_negatives(test_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=500, seed=seed + 1000),
        "matched": degree_matched_negatives(test_no, sp.obs_nodes, sp.obs_deg, sp.all_adj, seed + 2000),
    }
    non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]
    deg = sp.obs_deg.astype(np.float64)
    dv_p, dv_n = deg[val_no[:, 0]], deg[val_negs]

    embeddings = {
        "SIGReg-JEPA": train_sigreg_struct_jepa(
            num_nodes, sp.obs_edges, sp.obs_nodes, dim=128, ppr_alpha=0.85, max_steps=8,
            sigreg_weight=0.05, lr=3e-2, seed=seed, uniform_reg=True, **sigreg_args(ds),
        ),
        "Spectral-PPR": compute_spectral_struct_jepa(num_nodes, sp.obs_edges, sp.obs_nodes, dim=128, mode="ppr")[0],
    }
    result: dict = {"deg_pos": deg[test_no[:, 0]].tolist(), "matched_neg_deg_mean": float(deg[test_sets["matched"]].mean()),
                    "random_neg_deg_mean": float(deg[test_sets["random"]].mean()), "encoders": {}}
    for enc, s_emb in embeddings.items():
        al, _ = fit_gcv_ridge_aligner(s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso, polar=True)
        sc = PairScorer(al, s_emb, t_emb, sp.obs_deg, sp.obs_nodes, seed)
        zv = sc.ranked(val_no, val_negs)
        chosen = {
            "Fixed w": select(zv, dv_p, dv_n, "fixed", W_GRID, [0.0]),
            "Fixed w + degree prior": select(zv, dv_p, dv_n, "fixed", W_GRID, BETA_GRID),
            "Degree gate": select(zv, dv_p, dv_n, "degree", TAU_GRID, [0.0]),
            "Degree gate + degree prior": select(zv, dv_p, dv_n, "degree", TAU_GRID, BETA_GRID),
        }
        gate_of = {"Fixed w": "fixed", "Fixed w + degree prior": "fixed", "Degree gate": "degree", "Degree gate + degree prior": "degree"}
        rr: dict = {}
        for neg, negs in test_sets.items():
            z = sc.ranked(test_no, negs)
            dp, dn = deg[test_no[:, 0]], deg[negs]
            lp, ln = np.log1p(dp), np.log1p(dn)
            scores = {"Text": (z["zt_p"], z["zt_n"]), "Structure": (z["zs_p"], z["zs_n"]), "Degree only": (lp, ln)}
            for name, (param, beta) in chosen.items():
                scores[name] = combine(z, lp, ln, gate_of[name], param, beta, dp, dn)
            rr[neg] = {k: reciprocal_ranks(p, n).astype(np.float32).tolist() for k, (p, n) in scores.items()}
        result["encoders"][enc] = {"chosen": {k: list(v) for k, v in chosen.items()}, "rr": rr}
        print(f"{ds} seed {seed} {enc}: " + ", ".join(f"{k}={v}" for k, v in chosen.items()), flush=True)
    return result


def paired_ci(diff: np.ndarray, seed: int = 0, n_boot: int = 2000) -> tuple[float, float]:
    """95% bootstrap interval of the mean per-edge difference."""
    rng = np.random.default_rng(seed)
    means = np.array([diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(n_boot)])
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def summarize(per_seed: dict[str, list[dict]]) -> dict:
    out: dict = {}
    for ds, runs in per_seed.items():
        out[ds] = {"degree": {
            "pos_mean": float(np.mean(np.concatenate([r["deg_pos"] for r in runs]))),
            "random_neg_mean": float(np.mean([r["random_neg_deg_mean"] for r in runs])),
            "matched_neg_mean": float(np.mean([r["matched_neg_deg_mean"] for r in runs])),
        }}
        for enc in ENCODERS:
            e = out[ds][enc] = {"chosen": [r["encoders"][enc]["chosen"] for r in runs]}
            for neg in ["random", "matched"]:
                per = {v: [float(np.mean(r["encoders"][enc]["rr"][neg][v])) for r in runs] for v in VARIANTS}
                pooled = {v: np.concatenate([np.array(r["encoders"][enc]["rr"][neg][v]) for r in runs]) for v in VARIANTS}
                e[neg] = {
                    "mrr": {v: {"mean": float(np.mean(x)), "std": float(np.std(x)), "seeds": x} for v, x in per.items()},
                    "paired": {},
                }
                for a, b in COMPARISONS:
                    seed_diffs = [x - y for x, y in zip(per[a], per[b])]
                    lo, hi = paired_ci(pooled[a] - pooled[b])
                    e[neg]["paired"][f"{a} - {b}"] = {"seed_diffs": seed_diffs, "mean": float(np.mean(seed_diffs)), "ci95_edges": [lo, hi]}
    return out


def print_summary(s: dict) -> None:
    short = {"Text": "Text", "Structure": "Struct", "Degree only": "Deg", "Fixed w": "Fix", "Fixed w + degree prior": "Fix+P",
             "Degree gate": "Gate", "Degree gate + degree prior": "Gate+P"}
    for ds, v in s.items():
        dg = v["degree"]
        print(f"\n{ds.upper()}  mean degree: positives {dg['pos_mean']:.1f}, random negs {dg['random_neg_mean']:.1f}, matched negs {dg['matched_neg_mean']:.1f}")
        for enc in ENCODERS:
            for neg in ["random", "matched"]:
                m = v[enc][neg]["mrr"]
                print(f"  {enc:<13}{neg:<8}" + "".join(f"{short[x]}={m[x]['mean']:.3f} " for x in VARIANTS))
                for name, p in v[enc][neg]["paired"].items():
                    print(f"      {name:<50} {p['mean']:+.4f}  seeds {[round(d, 4) for d in p['seed_diffs']]}  edge CI [{p['ci95_edges'][0]:+.4f}, {p['ci95_edges'][1]:+.4f}]")


def main() -> None:
    raw = ROOT / "outputs/gate_ablation_raw.json"
    if "--from-raw" in sys.argv:
        per_seed = json.loads(raw.read_text())
    else:
        per_seed = {ds: [run_seed(ds, s) for s in SEEDS] for ds in DATASETS}
        raw.write_text(json.dumps(per_seed))
    s = summarize(per_seed)
    (ROOT / "outputs/gate_ablation.json").write_text(json.dumps(s, indent=2))
    print_summary(s)


if __name__ == "__main__":
    main()
