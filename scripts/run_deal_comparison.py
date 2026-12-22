"""PGJ versus DEAL (Hao et al., IJCAI 2020) on identical strict splits and candidate sets.

Same protocol as run_gate_ablation.py (SBERT, 3 seeds, all edges incident to validation and test
nodes removed before any training, 3,000 test edges, 500 random or 100 degree-matched negatives).
DEAL is tuned on validation: learning rate and epochs from an 8-setting grid, and its own mixing
weight alpha between the structure and attribute embeddings of the existing node.

  DEAL                       DEAL's own score, settings and alpha chosen on validation
  DEAL cross + fixed w       DEAL's cross score <a_v, s_u>, calibrated like PGJ's structure score and
                             mixed with text cosine at one weight chosen on validation
  DEAL cross + degree gate   the same cross score
                             and fused with text cosine by PGJ's gate (tau0 chosen on validation)
  PGJ (SIGReg-JEPA / Spectral-PPR)  degree-gated fusion, as in Table 1

    uv run python scripts/run_deal_comparison.py --from-raw   # summarize outputs/deal_comparison_raw.json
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
from scripts.deal_baseline import score_deal_new_old, train_deal_encoders  # noqa: E402
from scripts.run_calibrated_fusion import PairScorer  # noqa: E402
from scripts.run_degree_breakdown import reciprocal_ranks  # noqa: E402
from scripts.run_degree_matched_negatives import degree_matched_negatives  # noqa: E402
from scripts.run_gate_ablation import TAU_GRID, W_GRID, paired_ci  # noqa: E402
from scripts.sigreg_settings import sigreg_args  # noqa: E402

DATASETS = ["cora", "citeseer", "pubmed", "wikics", "bookhis"]
SEEDS = [0, 1, 2]
DEAL_GRID = [{"lr": lr, "epochs": ep} for lr in (1e-3, 3e-3) for ep in (100, 200, 400, 800)]
ALPHA_GRID = [0.0, 0.25, 0.5, 0.75, 1.0]
VARIANTS = ["Text", "DEAL", "DEAL cross + fixed w", "DEAL cross + degree gate", "PGJ (SIGReg-JEPA)", "PGJ (Spectral-PPR)"]
COMPARISONS = [("PGJ (Spectral-PPR)", "DEAL"), ("PGJ (SIGReg-JEPA)", "DEAL"),
               ("PGJ (Spectral-PPR)", "DEAL cross + degree gate"), ("PGJ (SIGReg-JEPA)", "DEAL cross + degree gate"),
               ("DEAL cross + degree gate", "DEAL"), ("DEAL cross + degree gate", "DEAL cross + fixed w"), ("DEAL cross + fixed w", "DEAL")]


def gate(zs_p, zt_p, zs_n, zt_n, dp, dn, tau0):
    wp, wn = dp / (dp + tau0), dn / (dn + tau0)
    return wp * zs_p + (1 - wp) * zt_p, wn * zs_n + (1 - wn) * zt_n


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

    # PGJ scorers (also supply the calibrated text z-scores shared by every fused variant)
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

    # DEAL: choose training settings and alpha on validation
    best = (-1.0, None, None, None)
    for cfg in DEAL_GRID:
        za, zs = train_deal_encoders(t_emb, sp.obs_nodes, sp.obs_edges, hidden_dim=256, out_dim=128, seed=seed, **cfg)
        for a in ALPHA_GRID:
            m = reciprocal_ranks(*score_deal_new_old(za, zs, val_no, val_negs, alpha_struct=a)).mean()
            if m > best[0]:
                best = (float(m), cfg, a, (za, zs))
    val_mrr, cfg, alpha, (za, zs) = best

    # DEAL cross score, calibrated on random observed pairs exactly as PGJ's structure score
    crng = np.random.default_rng(seed)
    ru = crng.choice(sc_text.non_iso, size=5000, replace=True)
    rv = crng.choice(sc_text.non_iso, size=5000, replace=True)
    cal = np.sum(za[rv] * zs[ru], axis=1)
    mu, sd = float(cal.mean()), float(cal.std()) + 1e-8

    def deal_cross_z(pos, negs):
        p, n = score_deal_new_old(za, zs, pos, negs, alpha_struct=1.0)
        return (p - mu) / sd, (n - mu) / sd

    zv_t = sc_text.ranked(val_no, val_negs)
    xp, xn = deal_cross_z(val_no, val_negs)
    tau_deal = max(TAU_GRID, key=lambda t: reciprocal_ranks(*gate(xp, zv_t["zt_p"], xn, zv_t["zt_n"], dv_p, dv_n, t)).mean())
    w_deal = max(W_GRID, key=lambda w: reciprocal_ranks(w * xp + (1 - w) * zv_t["zt_p"], w * xn + (1 - w) * zv_t["zt_n"]).mean())

    rr: dict = {}
    for neg, negs in test_sets.items():
        dp, dn = deg[test_no[:, 0]], deg[negs]
        zt = sc_text.ranked(test_no, negs)
        xp, xn = deal_cross_z(test_no, negs)
        scores = {
            "Text": (zt["zt_p"], zt["zt_n"]),
            "DEAL": score_deal_new_old(za, zs, test_no, negs, alpha_struct=alpha),
            "DEAL cross + fixed w": (w_deal * xp + (1 - w_deal) * zt["zt_p"], w_deal * xn + (1 - w_deal) * zt["zt_n"]),
            "DEAL cross + degree gate": gate(xp, zt["zt_p"], xn, zt["zt_n"], dp, dn, tau_deal),
        }
        for name, (sc, tau0) in scorers.items():
            z = sc.ranked(test_no, negs)
            scores[name] = gate(z["zs_p"], z["zt_p"], z["zs_n"], z["zt_n"], dp, dn, tau0)
        rr[neg] = {k: reciprocal_ranks(p, n).astype(np.float32).tolist() for k, (p, n) in scores.items()}
    chosen = {"deal_cfg": cfg, "deal_alpha": alpha, "deal_val_mrr": val_mrr, "deal_gate_tau0": tau_deal, "deal_fixed_w": w_deal,
              **{f"{k} tau0": v[1] for k, v in scorers.items()}}
    print(f"{ds} seed {seed}: {chosen}", flush=True)
    return {"chosen": chosen, "rr": rr}


def summarize(per_seed: dict[str, list[dict]]) -> dict:
    out: dict = {}
    for ds, runs in per_seed.items():
        out[ds] = {"chosen": [r["chosen"] for r in runs]}
        for neg in ["random", "matched"]:
            per = {v: [float(np.mean(r["rr"][neg][v])) for r in runs] for v in VARIANTS}
            pooled = {v: np.concatenate([np.array(r["rr"][neg][v]) for r in runs]) for v in VARIANTS}
            out[ds][neg] = {"mrr": {v: {"mean": float(np.mean(x)), "std": float(np.std(x)), "seeds": x} for v, x in per.items()}, "paired": {}}
            for a, b in COMPARISONS:
                d = [x - y for x, y in zip(per[a], per[b])]
                lo, hi = paired_ci(pooled[a] - pooled[b])
                out[ds][neg]["paired"][f"{a} - {b}"] = {"seed_diffs": d, "mean": float(np.mean(d)), "ci95_edges": [lo, hi]}
    return out


def print_summary(s: dict) -> None:
    for ds, v in s.items():
        print(f"\n{ds.upper()}  DEAL settings {[c['deal_cfg'] for c in v['chosen']]} alpha {[c['deal_alpha'] for c in v['chosen']]}")
        for neg in ["random", "matched"]:
            m = v[neg]["mrr"]
            print(f"  {neg:<8}" + "  ".join(f"{x}={m[x]['mean']:.3f}±{m[x]['std']:.3f}" for x in VARIANTS))
            for name, p in v[neg]["paired"].items():
                print(f"      {name:<52} {p['mean']:+.4f}  edge CI [{p['ci95_edges'][0]:+.4f}, {p['ci95_edges'][1]:+.4f}]")


def main() -> None:
    raw = ROOT / "outputs/deal_comparison_raw.json"
    if "--from-raw" in sys.argv:
        per_seed = json.loads(raw.read_text())
    else:
        per_seed = {ds: [run_seed(ds, s) for s in SEEDS] for ds in DATASETS}
        raw.write_text(json.dumps(per_seed))
    s = summarize(per_seed)
    (ROOT / "outputs/deal_comparison.json").write_text(json.dumps(s, indent=2))
    print_summary(s)


if __name__ == "__main__":
    main()
