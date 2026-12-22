"""Second review's gate controls, on the gate ablation's splits, scores and calibration (SBERT, 3 seeds).

Adds to run_gate_ablation.py:
  variants      Text + degree prior (no structure); per-degree logistic fusion (a regularized
                degree-dependent model: one logistic regression on (zs, zt) per degree bucket, fit on
                validation pairs, with intercept)
  candidates    full ranking against every observed node (filtered: the new node's other true
                neighbors are removed), and exact-degree negatives (100 observed nodes with exactly
                d_u, only for edges where at least 100 exist)
  uncertainty   per-edge reciprocal ranks with the new node's id, for query-clustered bootstrap and
                query-averaged MRR
  visibility    in full ranking, the share of top-100 slots given to candidates in each degree bucket
  reliability   per degree bucket, mean and std of the calibrated structure and text z-scores on true
                validation links and on random validation negatives; the linear-discriminant weight
                each score would get (delta mean / variance) gives the structure share an
                inverse-variance rule would use at that degree, to compare with d / (d + tau0)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pgj.alignment import fit_gcv_ridge_aligner  # noqa: E402
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives  # noqa: E402
from pgj.struct_jepa import compute_spectral_struct_jepa, train_sigreg_struct_jepa  # noqa: E402
from scripts.run_calibrated_fusion import PairScorer  # noqa: E402
from scripts.run_degree_breakdown import BUCKETS, reciprocal_ranks  # noqa: E402
from scripts.run_degree_matched_negatives import degree_matched_negatives  # noqa: E402
from scripts.run_gate_ablation import BETA_GRID, TAU_GRID, W_GRID, combine, select  # noqa: E402
from scripts.sigreg_settings import sigreg_args  # noqa: E402

DATASETS = ["cora", "citeseer", "pubmed", "wikics", "bookhis"]
ENCODERS = ["SIGReg-JEPA", "Spectral-PPR"]
SEEDS = [0, 1, 2]
K_EXACT = 100
TOP_K = 100
EDGES = np.array([lo for lo, _ in BUCKETS[1:]])
VARIANTS = ["Text", "Text + degree prior", "Fixed w", "Fixed w + degree prior", "Per-degree logistic", "Degree gate", "Degree gate + degree prior"]


def bucket_of(d: np.ndarray) -> np.ndarray:
    return np.searchsorted(EDGES, d, side="right")


def exact_degree_negatives(pos: np.ndarray, obs_nodes: np.ndarray, obs_deg: np.ndarray, all_adj: list[set[int]], seed: int):
    """100 negatives with exactly the positive's observed degree; returns (negatives, mask of edges where that was possible)."""
    rng = np.random.default_rng(seed)
    by_deg: dict[int, np.ndarray] = {}
    for d in np.unique(obs_deg[obs_nodes]):
        by_deg[int(d)] = obs_nodes[obs_deg[obs_nodes] == d]
    out = np.zeros((len(pos), K_EXACT), dtype=np.int64)
    ok = np.zeros(len(pos), dtype=bool)
    for i, (u, v) in enumerate(pos):
        pool = by_deg.get(int(obs_deg[u]), np.empty(0, dtype=np.int64))
        forbidden = all_adj[int(v)]
        pool = pool[[(int(n) != int(u)) and (int(n) not in forbidden) for n in pool]] if len(pool) else pool
        if len(pool) >= K_EXACT:
            out[i] = rng.choice(pool, size=K_EXACT, replace=False)
            ok[i] = True
    return out, ok


class Fuser:
    """Every fusion variant, with parameters chosen on validation pairs."""

    def __init__(self, zv: dict, dv_p: np.ndarray, dv_n: np.ndarray):
        lp, ln = np.log1p(dv_p), np.log1p(dv_n)
        self.beta_text = max(BETA_GRID, key=lambda b: reciprocal_ranks(zv["zt_p"] + b * lp, zv["zt_n"] + b * ln).mean())
        self.chosen = {
            "Fixed w": select(zv, dv_p, dv_n, "fixed", W_GRID, [0.0]),
            "Fixed w + degree prior": select(zv, dv_p, dv_n, "fixed", W_GRID, BETA_GRID),
            "Degree gate": select(zv, dv_p, dv_n, "degree", TAU_GRID, [0.0]),
            "Degree gate + degree prior": select(zv, dv_p, dv_n, "degree", TAU_GRID, BETA_GRID),
        }
        x_pos = np.stack([zv["zs_p"], zv["zt_p"]], 1)
        x_neg = np.stack([zv["zs_n"].ravel(), zv["zt_n"].ravel()], 1)
        b_pos, b_neg = bucket_of(dv_p), bucket_of(dv_n.ravel())
        glob = LogisticRegression(C=1.0, max_iter=2000).fit(np.concatenate([x_pos, x_neg]), np.r_[np.ones(len(x_pos)), np.zeros(len(x_neg))])
        self.lr = []
        for b in range(len(BUCKETS)):
            xp, xn = x_pos[b_pos == b], x_neg[b_neg == b]
            if len(xp) < 10 or len(xn) < 10:
                self.lr.append(glob)
                continue
            self.lr.append(LogisticRegression(C=1.0, max_iter=2000).fit(np.concatenate([xp, xn]), np.r_[np.ones(len(xp)), np.zeros(len(xn))]))

    def score(self, name: str, zs: np.ndarray, zt: np.ndarray, d: np.ndarray) -> np.ndarray:
        """Score candidates with structure z zs, text z zt and observed degree d (any matching shapes)."""
        lp = np.log1p(d)
        if name == "Text":
            return zt
        if name == "Text + degree prior":
            return zt + self.beta_text * lp
        if name == "Per-degree logistic":
            out = np.empty(zs.shape, dtype=np.float64)
            bk = bucket_of(d)
            for b, m in enumerate(self.lr):
                sel = bk == b
                if sel.any():
                    out[sel] = zs[sel] * m.coef_[0, 0] + zt[sel] * m.coef_[0, 1] + m.intercept_[0]
            return out
        param, beta = self.chosen[name]
        w = param if name.startswith("Fixed") else d / (d + param)
        return w * zs + (1 - w) * zt + beta * lp


def reliability(zv: dict, dv_p: np.ndarray, dv_n: np.ndarray, tau0: float) -> list[dict]:
    """Per degree bucket: score moments on true links and random negatives, and the inverse-variance structure share."""
    rows = []
    bp, bn = bucket_of(dv_p), bucket_of(dv_n.ravel())
    for b, (lo, hi) in enumerate(BUCKETS):
        sp, sn = bp == b, bn == b
        if sp.sum() < 10 or sn.sum() < 10:
            rows.append({"bucket": [lo, hi], "n_pos": int(sp.sum())})
            continue
        r = {"bucket": [lo, hi], "n_pos": int(sp.sum()), "n_neg": int(sn.sum())}
        lda = {}
        for key, name in [("zs", "structure"), ("zt", "text")]:
            p, n = zv[f"{key}_p"][sp], zv[f"{key}_n"].ravel()[sn]
            var = 0.5 * (p.var() + n.var())
            r[name] = {"pos_mean": float(p.mean()), "pos_std": float(p.std()), "neg_mean": float(n.mean()), "neg_std": float(n.std())}
            lda[name] = max(float((p.mean() - n.mean()) / (var + 1e-12)), 0.0)
        r["lda_structure_share"] = lda["structure"] / (lda["structure"] + lda["text"] + 1e-12)
        mid = float(np.median(dv_p[sp]))
        r["median_degree"] = mid
        r["gate_structure_share"] = mid / (mid + tau0)
        rows.append(r)
    return rows


def full_ranking(fuser: Fuser, sc: PairScorer, test_no: np.ndarray, obs_nodes: np.ndarray, deg: np.ndarray, all_adj: list[set[int]]):
    """Rank each positive against every observed node (filtered); return reciprocal ranks and top-100 degree-bucket shares."""
    obs = obs_nodes
    d_obs = deg[obs]
    b_obs = bucket_of(d_obs)
    pos_index = {int(n): i for i, n in enumerate(obs)}
    s_obs, t_obs = sc.s_op[obs], sc.t_unit[obs]
    rr = {v: np.zeros(len(test_no)) for v in VARIANTS}
    top_share = {v: np.zeros(len(BUCKETS)) for v in VARIANTS}
    queries = np.unique(test_no[:, 1])
    for q in queries:
        rows = np.where(test_no[:, 1] == q)[0]
        zs = (s_obs @ sc.q_all[q] - sc.mu_s) / sc.sd_s
        zt = (t_obs @ sc.t_unit[q] - sc.mu_t) / sc.sd_t
        true_idx = [pos_index[n] for n in all_adj[int(q)] if n in pos_index]
        for v in VARIANTS:
            f = fuser.score(v, zs, zt, d_obs)
            top = np.argpartition(-f, TOP_K)[:TOP_K] if len(f) > TOP_K else np.arange(len(f))
            top_share[v] += np.bincount(b_obs[top], minlength=len(BUCKETS))
            masked = f.copy()
            masked[true_idx] = -np.inf
            for r in rows:
                i = pos_index[int(test_no[r, 0])]
                above = (masked > f[i] + 1e-9).sum()
                ties = (np.abs(masked - f[i]) <= 1e-9).sum()
                rr[v][r] = 1.0 / (1.0 + above + 0.5 * ties)
    total = len(queries) * min(TOP_K, len(obs))
    return rr, {v: (top_share[v] / total).tolist() for v in VARIANTS}


def run_seed(ds: str, seed: int) -> dict:
    num_nodes, edges, t_emb, _ = load_tag_dataset(ds, text_encoder="sbert")
    sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
    rng = np.random.default_rng(seed + 99)
    cap = 3000
    val_no = sp.val_new_old[rng.choice(len(sp.val_new_old), size=cap, replace=False)] if len(sp.val_new_old) > cap else sp.val_new_old
    test_no = sp.test_new_old[rng.choice(len(sp.test_new_old), size=cap, replace=False)] if len(sp.test_new_old) > cap else sp.test_new_old
    val_negs = sample_eval_negatives(val_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=200, seed=seed + 500)
    exact_negs, exact_ok = exact_degree_negatives(test_no, sp.obs_nodes, sp.obs_deg, sp.all_adj, seed + 3000)
    test_sets = {
        "random": sample_eval_negatives(test_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=500, seed=seed + 1000),
        "matched": degree_matched_negatives(test_no, sp.obs_nodes, sp.obs_deg, sp.all_adj, seed + 2000),
        "exact": exact_negs,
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
    result: dict = {"query": test_no[:, 1].tolist(), "deg_pos": deg[test_no[:, 0]].tolist(), "exact_ok": exact_ok.tolist(), "encoders": {}}
    for enc, s_emb in embeddings.items():
        al, _ = fit_gcv_ridge_aligner(s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso, polar=True)
        sc = PairScorer(al, s_emb, t_emb, sp.obs_deg, sp.obs_nodes, seed)
        zv = sc.ranked(val_no, val_negs)
        fuser = Fuser(zv, dv_p, dv_n)
        rr: dict = {}
        for neg, negs in test_sets.items():
            z = sc.ranked(test_no, negs)
            dp, dn = deg[test_no[:, 0]], deg[negs]
            rr[neg] = {v: reciprocal_ranks(fuser.score(v, z["zs_p"], z["zt_p"], dp), fuser.score(v, z["zs_n"], z["zt_n"], dn)).astype(np.float32).tolist()
                       for v in VARIANTS}
        full_rr, shares = full_ranking(fuser, sc, test_no, sp.obs_nodes, deg, sp.all_adj)
        rr["full"] = {v: x.astype(np.float32).tolist() for v, x in full_rr.items()}
        tau0 = fuser.chosen["Degree gate"][0]
        result["encoders"][enc] = {
            "chosen": {k: list(v) for k, v in fuser.chosen.items()} | {"beta_text": fuser.beta_text},
            "rr": rr,
            "top100_bucket_share": shares,
            "reliability": reliability(zv, dv_p, dv_n, tau0),
        }
        print(f"{ds} seed {seed} {enc}: tau0 {tau0}, full-ranking gate MRR {full_rr['Degree gate'].mean():.4f}", flush=True)
    result["true_bucket_share"] = (np.bincount(bucket_of(deg[test_no[:, 0]]), minlength=len(BUCKETS)) / len(test_no)).tolist()
    result["obs_bucket_share"] = (np.bincount(bucket_of(deg[sp.obs_nodes]), minlength=len(BUCKETS)) / len(sp.obs_nodes)).tolist()
    return result


def clustered_ci(diff: np.ndarray, groups: np.ndarray, seed: int = 0, n_boot: int = 2000) -> tuple[float, float]:
    """95% bootstrap interval of the mean per-edge difference, resampling whole queries."""
    rng = np.random.default_rng(seed)
    uniq, inv = np.unique(groups, return_inverse=True)
    sums = np.bincount(inv, weights=diff)
    counts = np.bincount(inv)
    means = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(uniq), len(uniq))
        means.append(sums[pick].sum() / counts[pick].sum())
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


COMPARISONS = [("Degree gate", "Fixed w"), ("Degree gate", "Fixed w + degree prior"), ("Degree gate", "Per-degree logistic"),
               ("Degree gate", "Text + degree prior"), ("Degree gate + degree prior", "Fixed w + degree prior")]


def summarize(per_seed: dict[str, list[dict]]) -> dict:
    out: dict = {}
    for ds, runs in per_seed.items():
        out[ds] = {"exact_coverage": float(np.mean(np.concatenate([r["exact_ok"] for r in runs]))),
                   "true_bucket_share": np.mean([r["true_bucket_share"] for r in runs], 0).tolist(),
                   "obs_bucket_share": np.mean([r["obs_bucket_share"] for r in runs], 0).tolist()}
        for enc in ENCODERS:
            e = out[ds][enc] = {"tau0": [r["encoders"][enc]["chosen"]["Degree gate"][0] for r in runs],
                                "reliability": [r["encoders"][enc]["reliability"] for r in runs],
                                "top100_bucket_share": {v: np.mean([r["encoders"][enc]["top100_bucket_share"][v] for r in runs], 0).tolist() for v in VARIANTS}}
            for neg in ["random", "matched", "exact", "full"]:
                masks = [np.array(r["exact_ok"]) if neg == "exact" else np.ones(len(r["query"]), bool) for r in runs]
                per = {v: [float(np.array(r["encoders"][enc]["rr"][neg][v])[m].mean()) for r, m in zip(runs, masks)] for v in VARIANTS}
                pooled = {v: np.concatenate([np.array(r["encoders"][enc]["rr"][neg][v])[m] for r, m in zip(runs, masks)]) for v in VARIANTS}
                groups = np.concatenate([np.array(r["query"])[m] + 10**7 * i for i, (r, m) in enumerate(zip(runs, masks))])
                qmrr = {}
                for v in VARIANTS:
                    uniq, inv = np.unique(groups, return_inverse=True)
                    qmrr[v] = float((np.bincount(inv, weights=pooled[v]) / np.bincount(inv)).mean())
                e[neg] = {"mrr": {v: {"mean": float(np.mean(x)), "std": float(np.std(x)), "seeds": x} for v, x in per.items()},
                          "query_mrr": qmrr, "paired": {}}
                for a, b in COMPARISONS:
                    seed_diffs = [x - y for x, y in zip(per[a], per[b])]
                    lo, hi = clustered_ci(pooled[a] - pooled[b], groups)
                    e[neg]["paired"][f"{a} - {b}"] = {"seed_diffs": seed_diffs, "mean": float(np.mean(seed_diffs)), "ci95_query": [lo, hi]}
    return out


def print_summary(s: dict) -> None:
    short = {"Text": "Text", "Text + degree prior": "Text+P", "Fixed w": "Fix", "Fixed w + degree prior": "Fix+P",
             "Per-degree logistic": "PD-LR", "Degree gate": "Gate", "Degree gate + degree prior": "Gate+P"}
    for ds, v in s.items():
        print(f"\n{ds.upper()}  exact-degree coverage {v['exact_coverage']:.0%}")
        for enc in ENCODERS:
            print(f"  {enc}  tau0 per seed {v[enc]['tau0']}")
            for neg in ["random", "matched", "exact", "full"]:
                m = v[enc][neg]["mrr"]
                print(f"    {neg:<8}" + "".join(f"{short[x]}={m[x]['mean']:.3f} " for x in VARIANTS))
                for name, p in v[enc][neg]["paired"].items():
                    print(f"        {name:<48} {p['mean']:+.4f} seeds {[round(d, 4) for d in p['seed_diffs']]} query CI [{p['ci95_query'][0]:+.4f}, {p['ci95_query'][1]:+.4f}]")
            for row in v[enc]["reliability"][0]:
                if "structure" in row:
                    print(f"    d {row['bucket']}: LDA share {row['lda_structure_share']:.2f} vs gate {row['gate_structure_share']:.2f}; "
                          f"struct neg mean {row['structure']['neg_mean']:+.2f} sd {row['structure']['neg_std']:.2f}, pos mean {row['structure']['pos_mean']:+.2f} sd {row['structure']['pos_std']:.2f}")


def main() -> None:
    raw = ROOT / "outputs/gate_ablation_v2_raw.json"
    if "--from-raw" in sys.argv:
        per_seed = json.loads(raw.read_text())
    else:
        per_seed = {ds: [run_seed(ds, s) for s in SEEDS] for ds in DATASETS}
        raw.write_text(json.dumps(per_seed))
    s = summarize(per_seed)
    (ROOT / "outputs/gate_ablation_v2.json").write_text(json.dumps(s, indent=2))
    print_summary(s)


if __name__ == "__main__":
    main()
