"""PGJ versus LEAP (Samy et al., arXiv 2503.03331) on identical strict splits and candidate sets.

Same protocol as run_deal_comparison.py (SBERT features for every method, 3 seeds, all edges incident to
validation and test nodes removed before any training, at most 3,000 test edges, 500 random or 100
degree-matched negatives). LEAP is tuned on validation MRR: anchors {100, 500} x dropout {0.5, 0.99} x learning rate
{1e-2, 1e-3, 3e-4}, up to 10,000 epochs (the released default), checkpoint every 25 epochs with early stopping after 40 checks without gain, and the evaluation message graph (see leap_baseline.py).

  LEAP                     LEAP's own score <z_u, z_v>
  LEAP + fixed w           LEAP's score, z-scored on random (validation node, observed node) pairs, mixed
                           with text cosine at one weight chosen on validation
  LEAP + degree gate       the same score fused with text cosine by PGJ's gate (tau0 chosen on validation)
  PGJ (SIGReg-JEPA / Spectral-PPR)  degree-gated fusion, as in Table 1

    uv run python scripts/run_leap_comparison.py --from-raw   # summarize outputs/leap_comparison_raw.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pgj.alignment import fit_gcv_ridge_aligner  # noqa: E402
from pgj.baselines import _chunked_neg_dot  # noqa: E402
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives  # noqa: E402
from pgj.struct_jepa import compute_spectral_struct_jepa, train_sigreg_struct_jepa  # noqa: E402
from scripts.leap_baseline import train_leap  # noqa: E402
from scripts.run_calibrated_fusion import PairScorer  # noqa: E402
from scripts.run_deal_comparison import gate  # noqa: E402
from scripts.run_degree_breakdown import reciprocal_ranks  # noqa: E402
from scripts.run_degree_matched_negatives import degree_matched_negatives  # noqa: E402
from scripts.run_gate_ablation import TAU_GRID, W_GRID  # noqa: E402
from scripts.run_gate_ablation_v2 import clustered_ci  # noqa: E402
from scripts.sigreg_settings import sigreg_args  # noqa: E402

DATASETS = ["cora", "citeseer", "pubmed", "wikics", "bookhis"]
SEEDS = [0, 1, 2]
LEAP_GRID = [{"num_anchors": k, "dropout": p, "lr": lr} for k in (100, 500) for p in (0.5, 0.99) for lr in (1e-2, 1e-3, 3e-4)]
TAU_WIDE = [*TAU_GRID, 50.0, 100.0, 200.0, 500.0]  # LEAP chose the top of TAU_GRID on every seed
VARIANTS = ["Text", "LEAP", "LEAP + fixed w", "LEAP + degree gate", "LEAP + degree gate (wide tau0)", "PGJ (SIGReg-JEPA)", "PGJ (Spectral-PPR)"]
COMPARISONS = [("PGJ (Spectral-PPR)", "LEAP"), ("PGJ (SIGReg-JEPA)", "LEAP"),
               ("PGJ (Spectral-PPR)", "LEAP + degree gate"), ("PGJ (SIGReg-JEPA)", "LEAP + degree gate"),
               ("LEAP + degree gate", "LEAP + fixed w"), ("LEAP + degree gate (wide tau0)", "LEAP + fixed w"), ("LEAP + fixed w", "LEAP"), ("LEAP", "Text")]


def leap_scores(z: np.ndarray, pos: np.ndarray, negs: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Column 0 is the existing node, column 1 the new one."""
    q = z[pos[:, 1]]
    return np.sum(q * z[pos[:, 0]], axis=1), _chunked_neg_dot(q, z, negs)


def run_seed(ds: str, seed: int, grid: list[dict] | None = None, max_epochs: int = 10000) -> dict:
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

    scorers = {}
    s_sig = train_sigreg_struct_jepa(
        num_nodes, sp.obs_edges, sp.obs_nodes, dim=128, ppr_alpha=0.85, max_steps=8,
        sigreg_weight=0.05, lr=3e-2, seed=seed, uniform_reg=True, **sigreg_args(ds),
    )
    s_spec = compute_spectral_struct_jepa(num_nodes, sp.obs_edges, sp.obs_nodes, dim=128, mode="ppr")[0]
    for name, s_emb in [("PGJ (SIGReg-JEPA)", s_sig), ("PGJ (Spectral-PPR)", s_spec)]:
        al, _ = fit_gcv_ridge_aligner(s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso, polar=True)
        sc = PairScorer(al, s_emb, t_emb, sp.obs_deg, sp.obs_nodes, seed)
        zv = sc.ranked(val_no, val_negs)
        tau0 = max(TAU_GRID, key=lambda t: reciprocal_ranks(*gate(zv["zs_p"], zv["zt_p"], zv["zs_n"], zv["zt_n"], dv_p, dv_n, t)).mean())
        scorers[name] = (sc, tau0)
    sc_text = scorers["PGJ (Spectral-PPR)"][0]

    val_new = np.unique(val_no[:, 1])
    test_new = np.unique(test_no[:, 1])

    def val_score(embed) -> float:
        return float(reciprocal_ranks(*leap_scores(embed(val_new), val_no, val_negs)).mean())

    best = None
    for cfg in grid or LEAP_GRID:
        r = train_leap(t_emb.astype(np.float32), sp.obs_nodes, sp.obs_edges, val_score, seed=seed, max_epochs=max_epochs, patience=40, **cfg)
        print(f"  {ds} seed {seed} {cfg}: val {r['val']:.4f} epoch {r['epoch']} full_graph {r['full_graph']}", flush=True)
        if best is None or r["val"] > best[0]["val"]:
            best = (r, cfg)
    leap, cfg = best
    z_val, z_test = leap["embed"](val_new), leap["embed"](test_new)

    # z-score LEAP's score on random (validation node, observed node) pairs: no link labels
    crng = np.random.default_rng(seed)
    ru = crng.choice(val_new, size=5000, replace=True)
    rv = sp.obs_nodes[crng.choice(non_iso, size=5000, replace=True)]
    cal = np.sum(z_val[ru] * z_val[rv], axis=1)
    mu, sd = float(cal.mean()), float(cal.std()) + 1e-8

    def leap_z(z, pos, negs):
        p, n = leap_scores(z, pos, negs)
        return (p - mu) / sd, (n - mu) / sd

    zv_t = sc_text.ranked(val_no, val_negs)
    xp, xn = leap_z(z_val, val_no, val_negs)
    tau_leap = max(TAU_GRID, key=lambda t: reciprocal_ranks(*gate(xp, zv_t["zt_p"], xn, zv_t["zt_n"], dv_p, dv_n, t)).mean())
    tau_wide = max(TAU_WIDE, key=lambda t: reciprocal_ranks(*gate(xp, zv_t["zt_p"], xn, zv_t["zt_n"], dv_p, dv_n, t)).mean())
    w_leap = max(W_GRID, key=lambda w: reciprocal_ranks(w * xp + (1 - w) * zv_t["zt_p"], w * xn + (1 - w) * zv_t["zt_n"]).mean())

    rr: dict = {}
    for neg, negs in test_sets.items():
        dp, dn = deg[test_no[:, 0]], deg[negs]
        zt = sc_text.ranked(test_no, negs)
        xp, xn = leap_z(z_test, test_no, negs)
        scores = {
            "Text": (zt["zt_p"], zt["zt_n"]),
            "LEAP": leap_scores(z_test, test_no, negs),
            "LEAP + fixed w": (w_leap * xp + (1 - w_leap) * zt["zt_p"], w_leap * xn + (1 - w_leap) * zt["zt_n"]),
            "LEAP + degree gate": gate(xp, zt["zt_p"], xn, zt["zt_n"], dp, dn, tau_leap),
            "LEAP + degree gate (wide tau0)": gate(xp, zt["zt_p"], xn, zt["zt_n"], dp, dn, tau_wide),
        }
        for name, (sc, tau0) in scorers.items():
            z = sc.ranked(test_no, negs)
            scores[name] = gate(z["zs_p"], z["zt_p"], z["zs_n"], z["zt_n"], dp, dn, tau0)
        rr[neg] = {k: reciprocal_ranks(p, n).astype(np.float32).tolist() for k, (p, n) in scores.items()}
    chosen = {"leap_cfg": cfg, "leap_val_mrr": leap["val"], "leap_epoch": leap["epoch"], "leap_full_graph": leap["full_graph"],
              "leap_anchors": leap["anchors"], "leap_gate_tau0": tau_leap, "leap_gate_tau0_wide": tau_wide, "leap_fixed_w": w_leap,
              **{f"{k} tau0": v[1] for k, v in scorers.items()}}
    print(f"{ds} seed {seed}: {chosen}", flush=True)
    return {"chosen": chosen, "rr": rr, "query": test_no[:, 1].tolist()}


def summarize(per_seed: dict[str, list[dict]]) -> dict:
    out: dict = {}
    for ds, runs in per_seed.items():
        out[ds] = {"chosen": [r["chosen"] for r in runs]}
        groups = np.concatenate([np.array(r["query"]) + 10_000_000 * i for i, r in enumerate(runs)])
        for neg in ["random", "matched"]:
            per = {v: [float(np.mean(r["rr"][neg][v])) for r in runs] for v in VARIANTS}
            pooled = {v: np.concatenate([np.array(r["rr"][neg][v]) for r in runs]) for v in VARIANTS}
            out[ds][neg] = {"mrr": {v: {"mean": float(np.mean(x)), "std": float(np.std(x)), "seeds": x} for v, x in per.items()}, "paired": {}}
            for a, b in COMPARISONS:
                d = [x - y for x, y in zip(per[a], per[b])]
                lo, hi = clustered_ci(pooled[a] - pooled[b], groups)
                out[ds][neg]["paired"][f"{a} - {b}"] = {"seed_diffs": d, "mean": float(np.mean(d)), "ci95_queries": [lo, hi]}
    return out


def print_summary(s: dict) -> None:
    for ds, v in s.items():
        print(f"\n{ds.upper()}  LEAP settings {[c['leap_cfg'] for c in v['chosen']]} full graph {[c['leap_full_graph'] for c in v['chosen']]}")
        for neg in ["random", "matched"]:
            m = v[neg]["mrr"]
            print(f"  {neg:<8}" + "  ".join(f"{x}={m[x]['mean']:.3f}±{m[x]['std']:.3f}" for x in VARIANTS))
            for name, p in v[neg]["paired"].items():
                print(f"      {name:<48} {p['mean']:+.4f}  query CI [{p['ci95_queries'][0]:+.4f}, {p['ci95_queries'][1]:+.4f}]")


def main() -> None:
    raw = ROOT / "outputs/leap_comparison_raw.json"
    if "--from-raw" in sys.argv:
        per_seed = json.loads(raw.read_text())
    else:
        per_seed = {ds: [run_seed(ds, s) for s in SEEDS] for ds in DATASETS}
        raw.write_text(json.dumps(per_seed))
    s = summarize(per_seed)
    (ROOT / "outputs/leap_comparison.json").write_text(json.dumps(s, indent=2))
    print_summary(s)


if __name__ == "__main__":
    main()
