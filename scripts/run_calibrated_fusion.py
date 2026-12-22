"""Make fused scores comparable across candidates of different degree.

Global degree-adaptive fusion gives each candidate u the weight w = d_u / (d_u + tau0), so one
ranking compares candidates whose scores mix structure and text in different proportions. This
script compares that rule with two per-degree fixes, on Table 1's splits (SBERT, SIGReg-JEPA v2):

  Fused (global tau0)       the current rule, tau0 chosen on validation
  Fused (per-degree z)      the current fused score standardized within the candidate's degree
                            bucket, using random observed pairs (label-free)
  Fused (per-degree LR)     a logistic regression on (structure z, text z) per degree bucket, fit on
                            validation edges and their random negatives; its log-odds are the score
  Fused (per-degree LR, no bias)  the same without an intercept, so it cannot learn a degree prior

Each is scored against 500 random negatives (Table 1 protocol) and 100 degree-matched negatives.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pgj.alignment import _chunked_neg_score, fit_gcv_ridge_aligner  # noqa: E402
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives  # noqa: E402
from pgj.struct_jepa import train_sigreg_struct_jepa  # noqa: E402
from scripts.run_degree_breakdown import BUCKETS, bucket_label, reciprocal_ranks  # noqa: E402
from scripts.run_degree_matched_negatives import degree_matched_negatives  # noqa: E402

DATASETS = ["cora", "citeseer", "pubmed", "wikics"]
SEEDS = [0, 1, 2]
TAU_GRID = [0.1, 0.5, 1.5, 3.0, 8.0, 20.0]
EDGES = np.array([lo for lo, _ in BUCKETS[1:]])  # bucket boundaries: 1, 2, 4, 8, 16
VARIANTS = ["Text", "Structure", "Fused (global tau0)", "Fused (per-degree z)", "Fused (per-degree LR)", "Fused (per-degree LR, no bias)"]


def bucket_of(d: np.ndarray) -> np.ndarray:
    return np.searchsorted(EDGES, d, side="right")


class PairScorer:
    """Calibrated structure and text z-scores for (candidate u, query v) pairs, as in PlatonicAligner."""

    def __init__(self, al, s_all: np.ndarray, t_all: np.ndarray, obs_deg: np.ndarray, obs_nodes: np.ndarray, seed: int):
        rng = np.random.default_rng(seed)
        self.s_op = al.transform_struct(s_all) @ al.link_op.T
        self.q_all = al.project_text(t_all)
        t = np.asarray(t_all, dtype=np.float32)
        self.t_unit = t / (np.linalg.norm(t, axis=1, keepdims=True) + 1e-12)
        self.non_iso = obs_nodes[obs_deg[obs_nodes] > 0]
        n_cal = min(5000, max(500, len(self.non_iso) * 2))
        ru = rng.choice(self.non_iso, size=n_cal, replace=True)
        rv = rng.choice(self.non_iso, size=n_cal, replace=True)
        cal_s = np.sum(self.s_op[ru] * self.q_all[rv], axis=1)
        cal_t = np.sum(self.t_unit[ru] * self.t_unit[rv], axis=1)
        self.mu_s, self.sd_s = float(cal_s.mean()), float(cal_s.std()) + 1e-8
        self.mu_t, self.sd_t = float(cal_t.mean()), float(cal_t.std()) + 1e-8

    def pairs(self, u: np.ndarray, v: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        zs = (np.sum(self.s_op[u] * self.q_all[v], axis=1) - self.mu_s) / self.sd_s
        zt = (np.sum(self.t_unit[u] * self.t_unit[v], axis=1) - self.mu_t) / self.sd_t
        return zs, zt

    def ranked(self, pos: np.ndarray, negs: np.ndarray) -> dict[str, np.ndarray]:
        """z-scores for each positive pair and each of its negatives (candidate replaces pos[:, 0])."""
        zs_p, zt_p = self.pairs(pos[:, 0], pos[:, 1])
        q_v = self.q_all[pos[:, 1]]
        zs_n = (_chunked_neg_score(q_v, self.s_op, negs) - self.mu_s) / self.sd_s
        zt_n = (_chunked_neg_score(self.t_unit[pos[:, 1]], self.t_unit, negs) - self.mu_t) / self.sd_t
        return {"zs_p": zs_p, "zt_p": zt_p, "zs_n": zs_n, "zt_n": zt_n}


def mix(z: dict, d_p: np.ndarray, d_n: np.ndarray, tau0: float) -> tuple[np.ndarray, np.ndarray]:
    wp, wn = d_p / (d_p + tau0), d_n / (d_n + tau0)
    return wp * z["zs_p"] + (1 - wp) * z["zt_p"], wn * z["zs_n"] + (1 - wn) * z["zt_n"]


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
    s_sig = train_sigreg_struct_jepa(
        num_nodes, sp.obs_edges, sp.obs_nodes, dim=128, ppr_alpha=0.85, max_steps=8, epochs=120,
        sigreg_weight=0.05, lr=3e-2, seed=seed, uniform_reg=True, num_slices=128, max_steps_per_epoch=16,
    )
    al, _ = fit_gcv_ridge_aligner(s_sig[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso, polar=True)
    sc = PairScorer(al, s_sig, t_emb, sp.obs_deg, sp.obs_nodes, seed)
    deg = sp.obs_deg.astype(np.float64)

    # Validation: choose tau0, then fit the per-degree models
    zv = sc.ranked(val_no, val_negs)
    dv_p, dv_n = deg[val_no[:, 0]], deg[val_negs]
    tau0 = max(TAU_GRID, key=lambda t: reciprocal_ranks(*mix(zv, dv_p, dv_n, t)).mean())

    # Per-degree z: standardize the global fused score within each candidate bucket on random pairs
    crng = np.random.default_rng(seed + 7)
    obs_b = bucket_of(sp.obs_deg[sp.obs_nodes])
    zstats = []
    for b in range(len(BUCKETS)):
        members = sp.obs_nodes[obs_b == b]
        if len(members) == 0:
            zstats.append((0.0, 1.0))
            continue
        cu = crng.choice(members, size=5000, replace=True)
        cv = crng.choice(sc.non_iso, size=5000, replace=True)
        zs, zt = sc.pairs(cu, cv)
        w = deg[cu] / (deg[cu] + tau0)
        f = w * zs + (1 - w) * zt
        zstats.append((float(f.mean()), float(f.std()) + 1e-8))
    zmu = np.array([m for m, _ in zstats])
    zsd = np.array([s for _, s in zstats])

    # Per-degree logistic regression on validation pairs
    x_pos = np.stack([zv["zs_p"], zv["zt_p"]], 1)
    x_neg = np.stack([zv["zs_n"].ravel(), zv["zt_n"].ravel()], 1)
    b_pos, b_neg = bucket_of(dv_p), bucket_of(dv_n.ravel())
    lr_models: dict[bool, list] = {}
    lr_info: dict[str, list] = {}
    for bias in [True, False]:
        global_m = LogisticRegression(C=1.0, max_iter=2000, fit_intercept=bias).fit(
            np.concatenate([x_pos, x_neg]), np.r_[np.ones(len(x_pos)), np.zeros(len(x_neg))]
        )
        models = []
        for b in range(len(BUCKETS)):
            xp, xn = x_pos[b_pos == b], x_neg[b_neg == b]
            if len(xp) < 10 or len(xn) < 10:
                models.append(global_m)
                continue
            models.append(
                LogisticRegression(C=1.0, max_iter=2000, fit_intercept=bias).fit(np.concatenate([xp, xn]), np.r_[np.ones(len(xp)), np.zeros(len(xn))])
            )
        lr_models[bias] = models
        lr_info["bias" if bias else "no_bias"] = [
            {"coef": [float(c) for c in m.coef_[0]], "intercept": float(m.intercept_[0]) if bias else 0.0} for m in models
        ]

    def lr_score(zs: np.ndarray, zt: np.ndarray, d: np.ndarray, bias: bool) -> np.ndarray:
        out = np.empty(zs.shape, dtype=np.float64)
        bk = bucket_of(d)
        for b, m in enumerate(lr_models[bias]):
            sel = bk == b
            if sel.any():
                out[sel] = zs[sel] * m.coef_[0, 0] + zt[sel] * m.coef_[0, 1] + (m.intercept_[0] if bias else 0.0)
        return out

    result: dict = {"tau0": tau0, "lr": lr_info, "deg": sp.obs_deg[test_no[:, 0]].tolist(), "rr": {}}
    for name, negs in test_sets.items():
        z = sc.ranked(test_no, negs)
        d_p, d_n = deg[test_no[:, 0]], deg[negs]
        f_p, f_n = mix(z, d_p, d_n, tau0)
        bp, bn = bucket_of(d_p), bucket_of(d_n)
        scores = {
            "Text": (z["zt_p"], z["zt_n"]),
            "Structure": (z["zs_p"], z["zs_n"]),
            "Fused (global tau0)": (f_p, f_n),
            "Fused (per-degree z)": ((f_p - zmu[bp]) / zsd[bp], (f_n - zmu[bn]) / zsd[bn]),
            "Fused (per-degree LR)": (lr_score(z["zs_p"], z["zt_p"], d_p, True), lr_score(z["zs_n"], z["zt_n"], d_n, True)),
            "Fused (per-degree LR, no bias)": (lr_score(z["zs_p"], z["zt_p"], d_p, False), lr_score(z["zs_n"], z["zt_n"], d_n, False)),
        }
        result["rr"][name] = {k: reciprocal_ranks(p, n).tolist() for k, (p, n) in scores.items()}
    print(f"{ds} seed {seed}: tau0 {tau0}", flush=True)
    return result


def summarize(per_seed: dict[str, list[dict]]) -> dict:
    """Pool test edges over seeds; MRR overall and by the existing endpoint's observed degree."""
    out: dict = {}
    for ds, runs in per_seed.items():
        deg = np.concatenate([np.array(r["deg"]) for r in runs])
        bk = bucket_of(deg)
        out[ds] = {"tau0": [r["tau0"] for r in runs], "lr_seed0": runs[0]["lr"]}
        for neg in ["random", "matched"]:
            rr = {v: np.concatenate([np.array(r["rr"][neg][v]) for r in runs]) for v in VARIANTS}
            out[ds][neg] = {"overall": {v: float(rr[v].mean()) for v in VARIANTS} | {"n_edges": len(deg)}}
            for b, (lo, hi) in enumerate(BUCKETS):
                sel = bk == b
                out[ds][neg][bucket_label(lo, hi)] = {v: float(rr[v][sel].mean()) if sel.any() else None for v in VARIANTS} | {"n_edges": int(sel.sum())}
    return out


def print_summary(s: dict) -> None:
    short = {"Text": "Text", "Structure": "Struct", "Fused (global tau0)": "Global", "Fused (per-degree z)": "PD-z",
             "Fused (per-degree LR)": "PD-LR", "Fused (per-degree LR, no bias)": "PD-LR0"}
    for ds, v in s.items():
        for neg in ["random", "matched"]:
            print(f"\n{ds.upper()} / {neg} negatives (tau0 {v['tau0']})")
            print(f"  {'bucket':<8}{'n':>6}  " + "".join(f"{short[x]:>8}" for x in VARIANTS))
            for b, row in v[neg].items():
                print(f"  {b:<8}{row['n_edges']:>6}  " + "".join(f"{row[x]:>8.3f}" if row[x] is not None else f"{'-':>8}" for x in VARIANTS))


def main() -> None:
    raw = ROOT / "outputs/calibrated_fusion_raw.json"
    if "--from-raw" in sys.argv:
        per_seed = json.loads(raw.read_text())
    else:
        per_seed = {ds: [run_seed(ds, s) for s in SEEDS] for ds in DATASETS}
    s = summarize(per_seed)
    Path(ROOT / "outputs/calibrated_fusion.json").write_text(json.dumps(s, indent=2))
    print_summary(s)


if __name__ == "__main__":
    main()
