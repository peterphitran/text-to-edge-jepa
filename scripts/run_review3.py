"""Third review: one pipeline for every structural scorer, fusion rule and candidate set.

Every scorer gives an existing-node vector L[u] and a new-node vector R[v]; a pair is scored by
<L[u], R[v]>, z-scored on random pairs that use no link labels, and fused with SBERT text cosine by
the same family of rules, all chosen on the same validation edges:

  scorers   PGJ (SIGReg-JEPA), PGJ (Spectral-PPR), two-tower, DEAL (cross score <a_v, s_u>),
            DEAL (own score, its alpha), LEAP
  rules     Text, Text + prior, Structure, Fixed w (+ prior), Degree gate on the wide tau0 grid (+ prior),
            Degree gate on the narrow grid, and the decomposition below
  decomposition  shared logistic fusion fit on validation pairs, on [zs, zt] plus
            offset   log(1 + d)                     (degree-dependent intercept only)
            slopes   zs log(1 + d), zt log(1 + d)   (degree-dependent coefficients only)
            both
            and the same three with one-hot degree buckets instead of log(1 + d); and the gate with
            structure and text re-centered within each degree bucket on random validation pairs
            (the gate's change of weights without the shift in score location it also causes)
  candidates  500 random, 100 nearest-degree, 100 exact-degree (edges with enough), full ranking
            (filtered); in full ranking also query-level Recall@{10, 100} with every true neighbor
            relevant, and per degree bucket the share of top-100 slots and Recall@100
  sixth review  full ranking also saves NDCG@{10, 100}; with PGJ_BUDGET=1 a few rules are refit on 10-400
            random validation query nodes and scored on the full test ranking (budget_sweep)
  seventh review  fitted fusions also get a validation MRR; validation can choose among SELECT_WIDE (also on
            full ranking of 1,000 validation queries with PGJ_WIDE_SELECT=1); fit and scoring times are saved;
            PGJ_DEGREE=in makes arXiv's gate and prior use observed in-degree (needs arxiv_directed.npz)
  selection  rules are chosen on validation MRR against 200 random negatives; with --full-val also on
            validation full ranking (variants suffixed " [full-val]")
  convergence  DEAL's grid runs to 6,400 epochs (validation MRR of every setting is saved); LEAP runs to 30,000 epochs (early stopping as before)

Datasets: the five random-split graphs, and chronological ogbn-arxiv with cutoffs 2015, 2016, 2017
(papers up to the cutoff observed, the next year validation, later years test).

    modal run scripts/modal_review3.py --datasets cora,citeseer,...   # writes outputs/review3_raw/
    uv run python scripts/run_review3.py                              # summarize to outputs/review3.json
"""

from __future__ import annotations

import itertools
import json
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pgj.alignment import fit_gcv_ridge_aligner  # noqa: E402
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives, split_from_roles  # noqa: E402
from pgj.struct_jepa import compute_spectral_struct_jepa, train_sigreg_struct_jepa  # noqa: E402
from scripts.deal_baseline import train_deal_encoders  # noqa: E402
from scripts.leap_baseline import train_leap  # noqa: E402
from scripts.run_calibrated_fusion import PairScorer  # noqa: E402
from scripts.run_degree_breakdown import BUCKETS  # noqa: E402
from scripts.run_degree_matched_negatives import degree_matched_negatives  # noqa: E402
from scripts.run_gate_ablation import BETA_GRID, TAU_GRID, W_GRID  # noqa: E402
from scripts.run_gate_ablation_v2 import clustered_ci, exact_degree_negatives  # noqa: E402
from scripts.run_two_tower_baseline import GRID as TOWER_GRID  # noqa: E402
from scripts.run_two_tower_baseline import train_tower  # noqa: E402
from scripts.sparc_baseline import distance_vectors, fit_mlp_map, train_sparc  # noqa: E402
from scripts.sigreg_settings import sigreg_args  # noqa: E402

RANDOM_SPLIT = ["cora", "citeseer", "pubmed", "wikics", "bookhis"]
ARXIV = ["arxiv-2015", "arxiv-2016", "arxiv-2017", "arxiv-random"]
SEEDS = [0, 1, 2]
TAU_WIDE = [*TAU_GRID, 50.0, 100.0, 200.0, 500.0]
DEAL_GRID = [{"lr": lr, "epochs": ep} for lr in (1e-3, 3e-3) for ep in (100, 200, 400, 800, 1600, 3200, 6400)]
ALPHA_GRID = [0.0, 0.25, 0.5, 0.75, 1.0]
LEAP_ARXIV_GRID = [{"num_anchors": 500, "dropout": 0.5, "lr": lr} for lr in (1e-3, 3e-4)]
LEAP_MAX_EPOCHS = 30000
EDGES_B = np.array([lo for lo, _ in BUCKETS[1:]])
NB = len(BUCKETS)
KS = (10, 100)
TIE = 1e-9
DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu")
SCORERS = ["PGJ (SIGReg-JEPA)", "PGJ (Spectral-PPR)", "Two-tower", "DEAL (cross)", "DEAL (own)", "LEAP"]
# fifth review: SPARC (text at both ends, Rayleigh-quotient spectral map) and Spectral-PPR with an MLP map instead of ridge-polar
NEW_SCORERS = ["SPARC", "SPARC (regularized)", "Spectral-PPR + MLP map"]
RAW_DIR = Path(os.environ.get("PGJ_RAW_DIR", ROOT / "outputs/review3_raw"))
LR_FEATS = {"LR": [], "LR + log-degree offset": ["l"], "LR + log-degree slopes": ["sl"], "LR + log-degree offset + slopes": ["l", "sl"],
            "LR + bucket offsets": ["b"], "LR + bucket slopes": ["sb"], "LR + bucket offsets + slopes": ["b", "sb"]}
GRID_RULES = ["Text", "Text + prior", "Structure", "Fixed w", "Fixed w + prior", "Isolate fallback", "Isolate fallback + prior",
              "Gate (tau0 <= 20)", "Gate", "Gate + prior", "Gate, bucket-centered", "Gate, bucket-standardized"]
# degree fusion a1*l + exp(c0 + c1*l) * (m zs + (1 - m) zt), m = sigmoid(e0 + e1*l), l = log(1 + d), fit by log loss;
# each name frees one or more of the degree terms: intercept a1, scale c1, mixture e1
DF_RULES = {"DF: constant": "", "DF: intercept": "a", "DF: scale": "s", "DF: mixture": "w", "DF: intercept + scale": "as",
            "DF: intercept + mixture": "aw", "DF: scale + mixture": "sw", "DF: intercept + scale + mixture": "asw"}
SELECT_FROM = ["Gate", "Fixed w", "Fixed w + prior"]  # validation picks one of these per split ("Selected", built in summarize)
# seventh review: a wider menu, with the isolate fallback plus prior and the fitted degree fusions ("Selected (wide)")
SELECT_WIDE = [*SELECT_FROM, "Gate + prior", "Isolate fallback + prior", "DF: mixture", "DF: intercept + scale + mixture"]
RULES = GRID_RULES + list(LR_FEATS) + list(DF_RULES)
# sixth review: refit a few rules on random subsets of validation query nodes (new nodes), score each on the full test ranking
BUDGET_RULES = ["Gate", "Gate + prior", "Fixed w", "Fixed w + prior", "Isolate fallback + prior", "DF: mixture", "DF: intercept + scale + mixture"]
BUDGET_QUERIES = [10, 25, 50, 100, 200, 400]
BUDGET_DRAWS = 3


def bucket_of(d):
    if isinstance(d, torch.Tensor):
        return torch.bucketize(d, torch.as_tensor(EDGES_B, dtype=d.dtype, device=d.device), right=True)
    return np.searchsorted(EDGES_B, d, side="right")


# ----------------------------------------------------------------------------- data


def load(ds: str, seed: int = 0):
    if ds.startswith("arxiv-"):
        z = np.load(os.environ.get("ARXIV_NPZ", ROOT / "data/raw/arxiv/arxiv_chrono.npz"))
        year = z["year"]
        cut = 2017 if ds == "arxiv-random" else int(ds.split("-")[1])
        role = np.where(year <= cut, 0, np.where(year == cut + 1, 1, 2)).astype(np.int8)
        if ds == "arxiv-random":  # same graph and role sizes as the 2017 cutoff, roles assigned at random
            role = np.random.default_rng(seed + 4242).permutation(role)
        return int(z["num_nodes"]), z["emb"], split_from_roles(z["edges"], role), "arxiv"
    n, edges, t_emb, _ = load_tag_dataset(ds, text_encoder="sbert")
    return n, t_emb, None, ds


# ----------------------------------------------------------------------------- scorers


@dataclass
class Scorer:
    """Pair score <L[u], R[v]> for existing u and new v, z-scored with (mu, sd); LEAP's vectors differ by phase."""

    L: dict  # phase -> [n_all, k]
    R: dict
    mu: float
    sd: float


def cal_moments(L: np.ndarray, R: np.ndarray, u: np.ndarray, v: np.ndarray) -> tuple[float, float]:
    c = np.sum(L[u] * R[v], axis=1)
    return float(c.mean()), float(c.std()) + 1e-8


def static(L: np.ndarray, R: np.ndarray, u: np.ndarray, v: np.ndarray) -> Scorer:
    mu, sd = cal_moments(L, R, u, v)
    return Scorer({"val": L, "test": L}, {"val": R, "test": R}, mu, sd)


def pair_z(sc: Scorer, phase: str, pos: np.ndarray, negs: np.ndarray | None = None):
    L, R = sc.L[phase], sc.R[phase]
    q = R[pos[:, 1]]
    p = (np.sum(L[pos[:, 0]] * q, axis=1) - sc.mu) / sc.sd
    if negs is None:
        return p
    n = np.empty(negs.shape, dtype=np.float64)
    for s in range(0, len(pos), 512):
        n[s : s + 512] = np.einsum("ek,ejk->ej", q[s : s + 512], L[negs[s : s + 512]])
    return p, (n - sc.mu) / sc.sd


# ----------------------------------------------------------------------------- fusion


def rr_neg(fp: torch.Tensor, fn: torch.Tensor) -> torch.Tensor:
    diff = fn - fp[:, None]
    return 1.0 / (1.0 + (diff > TIE).sum(1) + 0.5 * (diff.abs() <= TIE).sum(1)).to(torch.float64)


class Fusion:
    """Every rule, its parameters chosen on validation (random negatives, or full ranking via full_val)."""

    def __init__(self, zv: dict, dv_p: np.ndarray, dv_n: np.ndarray, full_val=None, seed: int = 0, rules: set | None = None):
        self.rules = rules  # None fits every rule; the validation-budget sweep fits only a few
        t = lambda a: torch.as_tensor(a, dtype=torch.float64, device=DEV)  # noqa: E731
        self.zv = {k: t(v) for k, v in zv.items()}
        self.dp, self.dn = t(dv_p), t(dv_n)
        # bucket centering moments from random validation pairs (negatives: no link labels)
        bn = bucket_of(dv_n.ravel())
        self.center, self.scale = np.zeros((2, NB)), np.ones((2, NB))
        for i, key in enumerate(("zs_n", "zt_n")):
            x = zv[key].ravel()
            for b in range(NB):
                if (bn == b).sum() >= 20:
                    self.center[i, b] = x[bn == b].mean()
                    self.scale[i, b] = x[bn == b].std() + 1e-6
        self.lr = self._fit_lr(zv, dv_p, dv_n, seed)
        self.df = self._fit_df(zv, dv_p, dv_n, seed)
        self.params: dict = {}
        val = full_val or self._val_random
        grids = {
            "Text": [()], "Structure": [()],
            "Text + prior": [(b,) for b in BETA_GRID],
            "Fixed w": [(w, 0.0) for w in W_GRID],
            "Fixed w + prior": list(itertools.product(W_GRID, BETA_GRID)),
            "Isolate fallback": [(w, 0.0) for w in W_GRID],
            "Isolate fallback + prior": list(itertools.product(W_GRID, BETA_GRID)),
            "Gate (tau0 <= 20)": [(x, 0.0) for x in TAU_GRID],
            "Gate": [(x, 0.0) for x in TAU_WIDE],
            "Gate + prior": list(itertools.product(TAU_WIDE, BETA_GRID)),
            "Gate, bucket-centered": [(x,) for x in TAU_WIDE],
            "Gate, bucket-standardized": [(x,) for x in TAU_WIDE],
        }
        for rule, grid in grids.items():
            if rules is not None and rule not in rules:
                continue
            best = None
            for p in grid:
                v = val(lambda zs, zt, d, rule=rule, p=p: self._apply(rule, p, zs, zt, d))
                if best is None or v > best[0]:
                    best = (v, p)
            self.params[rule] = best[1]
            self.params[rule + " val"] = float(best[0])
        # fitted fusions get a validation MRR on the same pairs, so a wider menu can be chosen from on validation
        for rule in [*self.df, *self.lr]:
            self.params[rule + " val"] = float(val(lambda zs, zt, d, rule=rule: self.score(rule, zs, zt, d)))

    def _val_random(self, f) -> float:
        z = self.zv
        return float(rr_neg(f(z["zs_p"], z["zt_p"], self.dp), f(z["zs_n"], z["zt_n"], self.dn)).mean())

    @staticmethod
    def _feats(names, zs, zt, d):
        lib = torch if isinstance(zs, torch.Tensor) else np
        cols = [zs, zt]
        l = lib.log1p(d)  # noqa: E741
        b = bucket_of(d)
        for n in names:
            if n == "l":
                cols.append(l)
            elif n == "sl":
                cols += [zs * l, zt * l]
            elif n == "b":
                cols += [(b == k) * 1.0 for k in range(1, NB)]
            elif n == "sb":
                cols += [zs * (b == k) for k in range(1, NB)] + [zt * (b == k) for k in range(1, NB)]
        return cols

    def _fit_lr(self, zv, dv_p, dv_n, seed) -> dict:
        rng = np.random.default_rng(seed + 7)
        cols = rng.choice(dv_n.shape[1], size=min(20, dv_n.shape[1]), replace=False)
        zs_n, zt_n, d_n = zv["zs_n"][:, cols].ravel(), zv["zt_n"][:, cols].ravel(), dv_n[:, cols].ravel()
        out = {}
        for rule, names in LR_FEATS.items():
            if self.rules is not None and rule not in self.rules:
                continue
            xp = np.stack(self._feats(names, zv["zs_p"], zv["zt_p"], dv_p), 1)
            xn = np.stack(self._feats(names, zs_n, zt_n, d_n), 1)
            x = np.concatenate([xp, xn])
            mu, sd = x.mean(0), x.std(0) + 1e-12
            m = LogisticRegression(C=1.0, max_iter=5000).fit((x - mu) / sd, np.r_[np.ones(len(xp)), np.zeros(len(xn))])
            out[rule] = (m.coef_[0] / sd).tolist()  # intercept does not change a ranking
        return out

    @staticmethod
    def _df(p: dict, zs, zt, d):
        lib = torch if isinstance(zs, torch.Tensor) else np
        l = lib.log1p(d)  # noqa: E741
        m = 1.0 / (1.0 + lib.exp(-(p["e0"] + p["e1"] * l)))
        return p["a1"] * l + lib.exp(p["c0"] + p["c1"] * l) * (m * zs + (1 - m) * zt)

    def _fit_df(self, zv, dv_p, dv_n, seed) -> dict:
        rng = np.random.default_rng(seed + 7)
        cols = rng.choice(dv_n.shape[1], size=min(20, dv_n.shape[1]), replace=False)
        cat = lambda a, b: torch.as_tensor(np.concatenate([np.ravel(a), np.ravel(b)]), dtype=torch.float64)  # noqa: E731
        zs, zt = cat(zv["zs_p"], zv["zs_n"][:, cols]), cat(zv["zt_p"], zv["zt_n"][:, cols])
        d = cat(dv_p, dv_n[:, cols])
        y = torch.cat([torch.ones(len(dv_p)), torch.zeros(len(dv_p) * len(cols))]).to(torch.float64)
        out = {}
        for rule, free in DF_RULES.items():
            if self.rules is not None and rule not in self.rules:
                continue
            names = ["b0", "c0", "e0"] + [n for n, f in (("a1", "a"), ("c1", "s"), ("e1", "w")) if f in free]
            th = {n: torch.zeros((), dtype=torch.float64, requires_grad=True) for n in names}
            opt = torch.optim.LBFGS(list(th.values()), lr=0.5, max_iter=300, line_search_fn="strong_wolfe")
            full = lambda: {n: th.get(n, torch.zeros((), dtype=torch.float64)) for n in ("a1", "c0", "c1", "e0", "e1")}  # noqa: E731

            def closure():
                opt.zero_grad()
                logit = th["b0"] + self._df(full(), zs, zt, d)
                loss = F.binary_cross_entropy_with_logits(logit, y) + 1e-4 * sum(v * v for v in th.values())
                loss.backward()
                return loss

            opt.step(closure)
            out[rule] = {n: float(v) for n, v in full().items()}
        return out

    def _apply(self, rule: str, p: tuple, zs, zt, d):
        lib = torch if isinstance(zs, torch.Tensor) else np
        if rule == "Text":
            return zt
        if rule == "Structure":
            return zs
        if rule == "Text + prior":
            return zt + p[0] * lib.log1p(d)
        if rule in ("Fixed w", "Fixed w + prior"):
            return p[0] * zs + (1 - p[0]) * zt + p[1] * lib.log1p(d)
        if rule.startswith("Isolate fallback"):  # text alone for isolated candidates, one constant weight for the rest
            w = p[0] * (d > 0)
            return w * zs + (1 - w) * zt + p[1] * lib.log1p(d)
        if rule.startswith("Gate,"):
            b = bucket_of(d)
            cs, ct = (torch.as_tensor(c, dtype=zs.dtype, device=zs.device) if lib is torch else c for c in self.center)
            w = d / (d + p[0])
            if rule == "Gate, bucket-standardized":  # also divide by each bucket's spread of non-neighbor scores
                ss, st = (torch.as_tensor(c, dtype=zs.dtype, device=zs.device) if lib is torch else c for c in self.scale)
                return w * (zs - cs[b]) / ss[b] + (1 - w) * (zt - ct[b]) / st[b]
            return w * (zs - cs[b]) + (1 - w) * (zt - ct[b])
        if rule.startswith("Gate"):
            w = d / (d + p[0])
            return w * zs + (1 - w) * zt + p[1] * lib.log1p(d)
        raise KeyError(rule)

    def score(self, rule: str, zs, zt, d):
        if rule in DF_RULES:
            return self._df(self.df[rule], zs, zt, d)
        if rule in LR_FEATS:
            return sum(c * x for c, x in zip(self.lr[rule], self._feats(LR_FEATS[rule], zs, zt, d)))
        return self._apply(rule, self.params[rule], zs, zt, d)


class FullRank:
    """Filtered full ranking of each query against every observed node, on the GPU."""

    def __init__(self, pos: np.ndarray, obs: np.ndarray, deg: np.ndarray, all_adj, max_queries: int | None = None, seed: int = 0, keep: bool = False):
        self.obs = obs
        index = -np.ones(len(deg), dtype=np.int64)
        index[obs] = np.arange(len(obs))
        queries = np.unique(pos[:, 1])
        if max_queries and len(queries) > max_queries:
            queries = np.sort(np.random.default_rng(seed).choice(queries, size=max_queries, replace=False))
            pos = pos[np.isin(pos[:, 1], queries)]
        self.pos, self.queries = pos, queries
        qi = {int(q): i for i, q in enumerate(queries)}
        self.e_q = torch.as_tensor([qi[int(v)] for v in pos[:, 1]], device=DEV)
        self.e_u = torch.as_tensor(index[pos[:, 0]], device=DEV)
        rel = [(i, int(index[n])) for i, q in enumerate(queries) for n in all_adj[int(q)] if index[n] >= 0]
        self.rel = torch.zeros((len(queries), len(obs)), dtype=torch.bool, device=DEV)
        if rel:
            r = torch.as_tensor(rel, device=DEV)
            self.rel[r[:, 0], r[:, 1]] = True
        self.d = torch.as_tensor(deg[obs], dtype=torch.float64, device=DEV)
        self.b = bucket_of(self.d)
        self.keep, self.cache, self.left = keep, {}, {}

    def z(self, sc: Scorer, phase: str, rows: slice) -> torch.Tensor:
        key = (id(sc), phase, rows.start)
        if key in self.cache:
            return self.cache[key]
        lk = (id(sc), phase)
        if lk not in self.left:
            self.left[lk] = torch.as_tensor(sc.L[phase][self.obs], dtype=torch.float64, device=DEV)
        R = torch.as_tensor(sc.R[phase][self.queries[rows]], dtype=torch.float64, device=DEV)
        z = (R @ self.left[lk].T - sc.mu) / sc.sd
        if self.keep:
            self.cache[key] = z
        return z

    def evaluate(self, fs: dict, s_sc: Scorer, t_sc: Scorer, phase: str, detail: bool, chunk: int = 256) -> dict:
        """fs: rule -> f(zs, zt, d). Per rule: per-edge filtered RR and, with detail, Recall@K and degree exposure."""
        rr = {n: torch.zeros(len(self.pos), dtype=torch.float64, device=DEV) for n in fs}
        recall = {n: {k: [] for k in KS} for n in fs}
        ndcg = {n: {k: [] for k in KS} for n in fs}
        disc = 1.0 / torch.log2(torch.arange(2, max(KS) + 2, device=DEV, dtype=torch.float64))
        top_share = {n: torch.zeros(NB, device=DEV) for n in fs}
        hits_b = {n: torch.zeros(NB, device=DEV) for n in fs}
        rel_b = torch.zeros(NB, device=DEV)
        for s in range(0, len(self.queries), chunk):
            rows = slice(s, min(s + chunk, len(self.queries)))
            zs, zt = self.z(s_sc, phase, rows), self.z(t_sc, phase, rows)
            rel = self.rel[rows]
            ei = torch.where((self.e_q >= rows.start) & (self.e_q < rows.stop))[0]
            eq = self.e_q[ei] - rows.start
            if detail:
                n_rel = rel.sum(1).clamp(min=1)
                rel_b += torch.bincount(self.b[None, :].expand_as(rel)[rel], minlength=NB)
            for n, f in fs.items():
                F_ = f(zs, zt, self.d[None, :])
                fq = F_[eq]
                fp = fq.gather(1, self.e_u[ei][:, None])
                masked = fq.masked_fill(rel[eq], -torch.inf)
                rr[n][ei] = 1.0 / (1.0 + (masked > fp + TIE).sum(1) + 0.5 * ((masked - fp).abs() <= TIE).sum(1)).to(torch.float64)
                if detail:
                    top = torch.topk(F_, max(KS), dim=1).indices
                    hit = rel.gather(1, top)
                    for k in KS:
                        recall[n][k].append((hit[:, :k].sum(1) / n_rel).cpu())
                        # binary-relevance NDCG@k: ideal list puts min(n_rel, k) true neighbors first
                        ideal = (disc[:k][None, :] * (torch.arange(k, device=DEV)[None, :] < n_rel[:, None])).sum(1)
                        ndcg[n][k].append(((hit[:, :k] * disc[:k][None, :]).sum(1) / ideal).cpu())
                    top_share[n] += torch.bincount(self.b[top].ravel(), minlength=NB)
                    hits_b[n] += torch.bincount(self.b[top][hit], minlength=NB)
        res = {n: {"rr": rr[n].cpu().numpy()} for n in fs}
        if detail:
            for n in fs:
                res[n]["recall"] = {str(k): torch.cat(v).numpy() for k, v in recall[n].items()}
                res[n]["ndcg"] = {str(k): torch.cat(v).numpy() for k, v in ndcg[n].items()}
                res[n]["top_share"] = (top_share[n] / (len(self.queries) * max(KS))).cpu().numpy()
                res[n]["recall_by_bucket"] = (hits_b[n] / rel_b.clamp(min=1)).cpu().numpy()
                res[n]["rel_by_bucket"] = rel_b.cpu().numpy()
        return res


# ----------------------------------------------------------------------------- one split


def leap_cfgs(ds: str, seed: int) -> list[dict]:
    if ds.startswith("arxiv"):
        return LEAP_ARXIV_GRID
    chosen = [c["leap_cfg"] for c in json.loads((ROOT / "outputs/leap_comparison.json").read_text())[ds]["chosen"]]
    if seed < len(chosen):
        return [chosen[seed]]
    # seeds past the original three: validation picks among the settings the full grid chose on seeds 0-2
    return [dict(c) for c in {json.dumps(c, sort_keys=True): c for c in chosen}.values()]


def budget_sweep(zv: dict, dv_p: np.ndarray, dv_n: np.ndarray, val_no: np.ndarray, full_test: "FullRank",
                 sc: Scorer, text_sc: Scorer, seed: int) -> dict:
    """Refit BUDGET_RULES on the validation edges of n random validation query nodes, for each n in BUDGET_QUERIES
    (and all of them); return per (n, draw) the validation picks and the full-ranking test MRR of every rule and of
    'Selected' (the best on validation among Gate, Fixed w, Fixed w + prior)."""
    q_all = np.unique(val_no[:, 1])
    rng = np.random.default_rng(seed + 1234)
    fs, meta = {}, {}
    for n in [*[b for b in BUDGET_QUERIES if b < len(q_all)], len(q_all)]:
        for draw in range(BUDGET_DRAWS if n < len(q_all) else 1):
            q = rng.choice(q_all, size=n, replace=False)
            keep = np.isin(val_no[:, 1], q)
            sub = {k: v[keep] for k, v in zv.items()}
            fu = Fusion(sub, dv_p[keep], dv_n[keep], seed=seed + draw, rules=set(BUDGET_RULES))
            pick = max(SELECT_FROM, key=lambda x: fu.params[x + " val"])
            pick_wide = max(SELECT_WIDE, key=lambda x: fu.params[x + " val"])
            tag = f"{n}/{draw}"
            meta[tag] = {"n_queries": int(n), "n_edges": int(keep.sum()), "pick": pick, "pick_wide": pick_wide,
                         "params": {r: list(fu.params[r]) for r in BUDGET_RULES if r in fu.params},
                         "df": {r: fu.df[r] for r in fu.df}}
            for rule in [*BUDGET_RULES, "Selected", "Selected (wide)"]:
                use = {"Selected": pick, "Selected (wide)": pick_wide}.get(rule, rule)
                fs[f"{tag}|{rule}"] = lambda zs, zt, d, fu=fu, use=use: fu.score(use, zs, zt, d)
    res = full_test.evaluate(fs, sc, text_sc, "test", detail=False)
    for tag in meta:
        meta[tag]["mrr"] = {rule: float(res[f"{tag}|{rule}"]["rr"].mean()) for rule in [*BUDGET_RULES, "Selected", "Selected (wide)"]}
    return meta


def run_seed(ds: str, seed: int, full_val: bool = False, scorers: list[str] | None = None) -> dict:
    t_start = time.time()
    num_nodes, t_emb, sp, sig_ds = load(ds, seed)
    if sp is None:
        _, edges, _, _ = load_tag_dataset(ds, text_encoder="sbert")
        sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
    scorers = scorers or (SCORERS if ds.startswith("arxiv") else SCORERS + NEW_SCORERS)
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
    if os.environ.get("PGJ_DEGREE") == "in":  # arXiv: gate and prior use citations received from observed papers
        z = np.load(os.environ.get("ARXIV_DIRECTED", ROOT / "data/raw/arxiv/arxiv_directed.npz"))
        obs = np.zeros(num_nodes, dtype=bool)
        obs[sp.obs_nodes] = True
        keep = obs[z["src"]] & obs[z["dst"]] & (z["src"] != z["dst"])
        deg = np.bincount(z["dst"][keep], minlength=num_nodes).astype(np.float64)
    dv_p, dv_n = deg[val_no[:, 0]], deg[val_negs]
    val_new, test_new = np.unique(val_no[:, 1]), np.unique(test_no[:, 1])
    timing, chosen = {}, {}

    # PGJ: also the text scorer, with the calibration of Table 1
    built: dict[str, Scorer] = {}
    text_sc = None
    for name in ("PGJ (Spectral-PPR)", "PGJ (SIGReg-JEPA)"):
        if name not in scorers and text_sc is not None:
            continue
        t0 = time.time()
        if "SIGReg" in name:
            s_emb = train_sigreg_struct_jepa(num_nodes, sp.obs_edges, sp.obs_nodes, dim=128, ppr_alpha=0.85, max_steps=8,
                                             sigreg_weight=0.05, lr=3e-2, seed=seed, uniform_reg=True, **sigreg_args(sig_ds))
        else:
            s_emb = compute_spectral_struct_jepa(num_nodes, sp.obs_edges, sp.obs_nodes, dim=128, mode="ppr")[0]
        al, _ = fit_gcv_ridge_aligner(s_emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso, polar=True)
        ps = PairScorer(al, s_emb, t_emb, sp.obs_deg, sp.obs_nodes, seed)
        timing[name] = time.time() - t0
        if "Spectral" in name:
            ps_spec = ps
        if name in scorers:
            built[name] = Scorer({"val": ps.s_op, "test": ps.s_op}, {"val": ps.q_all, "test": ps.q_all}, ps.mu_s, ps.sd_s)
        if text_sc is None:
            text_sc = Scorer({"val": ps.t_unit, "test": ps.t_unit}, {"val": ps.t_unit, "test": ps.t_unit}, ps.mu_t, ps.sd_t)
    crng = np.random.default_rng(seed)
    cu = crng.choice(sp.obs_nodes[non_iso], size=5000, replace=True)
    cv = crng.choice(sp.obs_nodes[non_iso], size=5000, replace=True)

    def val_mrr(L: np.ndarray, R: np.ndarray) -> float:
        q = R[val_no[:, 1]]
        p = np.sum(q * L[val_no[:, 0]], 1)
        n = np.einsum("ek,ejk->ej", q, L[val_negs])
        return float(rr_neg(torch.as_tensor(p), torch.as_tensor(n)).mean())

    for name in ("SPARC", "SPARC (regularized)"):
        if name not in scorers:
            continue
        t0 = time.time()
        r = train_sparc(t_emb, sp.obs_nodes, sp.obs_deg, sp.obs_edges, lambda z: val_mrr(*distance_vectors(z)), seed=seed,
                        regularized="regularized" in name)
        Ls, Rs = distance_vectors(r["z"])
        built[name] = static(Ls, Rs, cu, cv)
        chosen[name] = {"epoch": r["epoch"], "val_mrr": r["val"], "max_epochs": r["max_epochs"], "curve": r["curve"]}
        timing[name] = time.time() - t0

    if "Spectral-PPR + MLP map" in scorers:
        t0 = time.time()
        r = fit_mlp_map(ps_spec.s_op, t_emb, sp.obs_nodes[non_iso], lambda q: val_mrr(ps_spec.s_op, q), seed=seed)
        built["Spectral-PPR + MLP map"] = static(ps_spec.s_op, r["q"], cu, cv)
        chosen["Spectral-PPR + MLP map"] = {"epoch": r["epoch"], "val_mrr": r["val"]}
        timing["Spectral-PPR + MLP map"] = time.time() - t0

    if "Two-tower" in scorers:
        t0 = time.time()
        x64 = t_emb.astype(np.float64)
        mu, sd = x64[sp.obs_nodes].mean(0), x64[sp.obs_nodes].std(0) + 1e-6
        x = torch.tensor((x64 - mu) / sd, dtype=torch.float32, device=DEV)
        best = None
        for loss_kind, hid, lr in TOWER_GRID:
            v, z = train_tower(x, sp.obs_nodes, sp.obs_edges, loss_kind, hid, lr, val_no, val_negs, seed)
            if best is None or v > best[0]:
                best = (v, z.astype(np.float64), [loss_kind, hid, lr])
        built["Two-tower"] = static(best[1], best[1], cu, cv)
        chosen["Two-tower"] = {"cfg": best[2], "val_mrr": float(best[0])}
        timing["Two-tower grid"] = time.time() - t0

    if "DEAL (cross)" in scorers or "DEAL (own)" in scorers:
        t0 = time.time()
        best, per_cfg = None, []
        for cfg in DEAL_GRID:
            za, zs = train_deal_encoders(t_emb, sp.obs_nodes, sp.obs_edges, hidden_dim=256, out_dim=128, seed=seed, **cfg)
            for a in ALPHA_GRID:
                own = static(a * zs + (1 - a) * za, za, cu, cv)
                pz, nz = pair_z(own, "val", val_no, val_negs)
                m = float(rr_neg(torch.as_tensor(pz), torch.as_tensor(nz)).mean())
                if best is None or m > best[0]:
                    best = (m, cfg, a, za, zs)
                per_cfg.append({**cfg, "alpha": a, "val_mrr": m})
        m, cfg, a, za, zs = best
        built["DEAL (cross)"] = static(zs, za, cu, cv)
        built["DEAL (own)"] = static(a * zs + (1 - a) * za, za, cu, cv)
        chosen["DEAL"] = {"cfg": cfg, "alpha": a, "val_mrr": m, "at_grid_top": cfg["epochs"] == max(g["epochs"] for g in DEAL_GRID), "grid": per_cfg}
        timing["DEAL grid"] = time.time() - t0

    if "LEAP" in scorers:
        t0 = time.time()

        def val_score(embed) -> float:
            z = embed(val_new)
            q = z[val_no[:, 1]]
            p = np.sum(q * z[val_no[:, 0]], 1)
            n = np.einsum("ek,ejk->ej", q, z[val_negs])
            return float(rr_neg(torch.as_tensor(p), torch.as_tensor(n)).mean())

        best = None
        for cfg in leap_cfgs(ds, seed):
            r = train_leap(t_emb.astype(np.float32), sp.obs_nodes, sp.obs_edges, val_score, seed=seed,
                           max_epochs=LEAP_MAX_EPOCHS, patience=40, **cfg)
            print(f"  {ds} seed {seed} LEAP {cfg}: val {r['val']:.4f} epoch {r['epoch']}", flush=True)
            if best is None or r["val"] > best[0]["val"]:
                best = (r, cfg)
        leap, cfg = best
        z_val, z_test = leap["embed"](val_new), leap["embed"](test_new)
        lu = crng.choice(val_new, size=5000, replace=True)
        lv = sp.obs_nodes[crng.choice(non_iso, size=5000, replace=True)]
        mu, sd = cal_moments(z_val, z_val, lv, lu)
        built["LEAP"] = Scorer({"val": z_val, "test": z_test}, {"val": z_val, "test": z_test}, mu, sd)
        chosen["LEAP"] = {"cfg": cfg, "val_mrr": leap["val"], "epoch": leap["epoch"], "full_graph": leap["full_graph"],
                          "max_epochs": LEAP_MAX_EPOCHS}
        timing["LEAP"] = time.time() - t0

    full_test = FullRank(test_no, sp.obs_nodes, deg, sp.all_adj)
    wide_v = FullRank(val_no, sp.obs_nodes, deg, sp.all_adj, max_queries=1000, seed=seed) if os.environ.get("PGJ_WIDE_SELECT") else None
    full_v = FullRank(val_no, sp.obs_nodes, deg, sp.all_adj, max_queries=1000, seed=seed, keep=True) if full_val else None
    zt_val = pair_z(text_sc, "val", val_no, val_negs)
    zt_test = {k: pair_z(text_sc, "test", test_no, n) for k, n in test_sets.items()}

    result = {"ds": ds, "seed": seed, "query": test_no[:, 1].tolist(), "deg_pos": deg[test_no[:, 0]].tolist(),
              "exact_ok": exact_ok.tolist(), "true_bucket_share": (np.bincount(bucket_of(deg[test_no[:, 0]]), minlength=NB) / len(test_no)).tolist(),
              "obs_bucket_share": (np.bincount(bucket_of(deg[sp.obs_nodes]), minlength=NB) / len(sp.obs_nodes)).tolist(),
              "n_queries": len(test_new), "chosen": chosen, "timing": timing, "scorers": {}}
    for name in scorers:
        sc = built[name]
        zs_p, zs_n = pair_z(sc, "val", val_no, val_negs)
        zv = {"zs_p": zs_p, "zs_n": zs_n, "zt_p": zt_val[0], "zt_n": zt_val[1]}
        bp, bn = bucket_of(dv_p), bucket_of(dv_n.ravel())
        norms = np.linalg.norm(sc.L["val"][sp.obs_nodes], axis=1)
        bo = bucket_of(deg[sp.obs_nodes])
        stat = lambda x, b, k, f: float(f(x[b == k])) if (b == k).sum() >= 5 else None  # noqa: E731
        diag = {"zs_pos_mean": [stat(zs_p, bp, k, np.mean) for k in range(NB)], "zs_neg_mean": [stat(zs_n.ravel(), bn, k, np.mean) for k in range(NB)],
                "zs_neg_std": [stat(zs_n.ravel(), bn, k, np.std) for k in range(NB)], "zt_neg_mean": [stat(zt_val[1].ravel(), bn, k, np.mean) for k in range(NB)],
                "zt_neg_std": [stat(zt_val[1].ravel(), bn, k, np.std) for k in range(NB)], "norm_mean": [stat(norms, bo, k, np.mean) for k in range(NB)]}
        t_fit = time.time()
        fusers = {"": Fusion(zv, dv_p, dv_n, seed=seed)}
        t_fit = time.time() - t_fit
        if full_v is not None:
            fusers[" [full-val]"] = Fusion(zv, dv_p, dv_n, seed=seed,
                                           full_val=lambda f: float(full_v.evaluate({"f": f}, sc, text_sc, "val", detail=False)["f"]["rr"].mean()))
        out = {"params": {}, "rr": {k: {} for k in [*test_sets, "full"]}, "recall": {}, "top_share": {}, "recall_by_bucket": {}, "diag": diag}
        for suffix, fu in fusers.items():
            out["params"][suffix or "random-val"] = {"grid": {k: list(v) if isinstance(v, tuple) else v for k, v in fu.params.items()},
                                                    "lr": fu.lr, "df": fu.df}
            for neg, negs in test_sets.items():
                sp_, sn_ = pair_z(sc, "test", test_no, negs)
                tp_, tn_ = zt_test[neg]
                t = lambda a: torch.as_tensor(a, dtype=torch.float64, device=DEV)  # noqa: E731
                dp, dn = t(deg[test_no[:, 0]]), t(deg[negs])
                for rule in RULES:
                    rr = rr_neg(fu.score(rule, t(sp_), t(tp_), dp), fu.score(rule, t(sn_), t(tn_), dn))
                    out["rr"][neg][rule + suffix] = np.round(rr.cpu().numpy(), 6).tolist()
            fs = {rule: (lambda zs, zt, d, rule=rule: fu.score(rule, zs, zt, d)) for rule in RULES}
            t_eval = time.time()
            full_res = full_test.evaluate(fs, sc, text_sc, "test", detail=True)
            if not suffix:
                out["seconds"] = {"fusion_fit_all_rules": t_fit, "full_ranking_test_all_rules": time.time() - t_eval, "n_rules": len(RULES)}
            for rule, res in full_res.items():
                key = rule + suffix
                out["rr"]["full"][key] = np.round(res["rr"], 6).tolist()
                out["recall"][key] = {k: np.round(v, 5).tolist() for k, v in res["recall"].items()}
                out.setdefault("ndcg", {})[key] = {k: np.round(v, 5).tolist() for k, v in res["ndcg"].items()}
                out["top_share"][key] = res["top_share"].tolist()
                out["recall_by_bucket"][key] = res["recall_by_bucket"].tolist()
        out["rel_by_bucket"] = res["rel_by_bucket"].tolist()
        if wide_v is not None:  # choose among SELECT_WIDE on full ranking of up to 1,000 validation queries
            fu = fusers[""]
            t0 = time.time()
            vres = wide_v.evaluate({r: (lambda zs, zt, d, r=r: fu.score(r, zs, zt, d)) for r in SELECT_WIDE}, sc, text_sc, "val", detail=False)
            out["select_fullval"] = {r: float(vres[r]["rr"].mean()) for r in SELECT_WIDE}
            out["select_fullval_seconds"] = time.time() - t0
        if os.environ.get("PGJ_BUDGET"):
            out["budget"] = budget_sweep(zv, dv_p, dv_n, val_no, full_test, sc, text_sc, seed)
        full_test.left.clear()
        result["scorers"][name] = out
        g = out["rr"]["full"]
        print(f"{ds} seed {seed} {name}: tau0 {fusers[''].params['Gate']}, full MRR gate {np.mean(g['Gate']):.4f} "
              f"fixed {np.mean(g['Fixed w']):.4f} LR+slopes {np.mean(g['LR + log-degree slopes']):.4f}", flush=True)
    result["recall_queries"] = full_test.queries.tolist()
    result["seconds"] = time.time() - t_start
    return result


# ----------------------------------------------------------------------------- summary

COMPARISONS = [("Gate", "Fixed w"), ("Gate", "Fixed w + prior"), ("Gate + prior", "Fixed w + prior"), ("Gate", "Text + prior"),
               ("Gate + prior", "Text + prior"), ("Gate", "Gate, bucket-centered"), ("Gate", "LR"), ("Gate", "LR + log-degree offset"),
               ("Gate", "LR + log-degree slopes"), ("Gate", "LR + log-degree offset + slopes"), ("LR + log-degree offset", "LR"),
               ("LR + log-degree slopes", "LR"), ("LR + log-degree offset + slopes", "LR + log-degree offset"),
               ("LR + bucket offsets", "LR"), ("LR + bucket slopes", "LR"), ("LR + bucket offsets + slopes", "LR + bucket offsets"),
               ("Gate", "Structure"), ("Fixed w", "Text"), ("Fixed w", "LR"), ("Gate", "LR + bucket offsets + slopes"),
               ("LR + log-degree offset + slopes", "LR"), ("LR + bucket offsets + slopes", "LR"), ("Gate, bucket-centered", "LR"),
               ("Gate", "LR + bucket slopes"), ("Gate", "LR + bucket offsets"),
               ("Gate", "Isolate fallback"), ("Gate + prior", "Isolate fallback + prior"), ("Isolate fallback", "Fixed w"),
               ("Isolate fallback + prior", "Fixed w + prior"), ("Gate", "Isolate fallback + prior"),
               ("DF: intercept", "DF: constant"), ("DF: scale", "DF: constant"), ("DF: mixture", "DF: constant"),
               ("DF: intercept + scale", "DF: constant"), ("DF: intercept + scale + mixture", "DF: constant"),
               ("DF: intercept + mixture", "DF: intercept"), ("DF: scale + mixture", "DF: scale"),
               ("DF: intercept + scale + mixture", "DF: intercept + scale"), ("Gate", "DF: intercept + scale + mixture"),
               ("Gate", "DF: constant"), ("Gate, bucket-standardized", "Gate"), ("Gate, bucket-standardized", "Fixed w"),
               ("Selected", "Gate"), ("Selected", "Fixed w"), ("Selected", "Fixed w + prior")]


def add_selected(r: dict) -> None:
    """Per split, the rule among SELECT_FROM with the best validation MRR, as rule 'Selected' (and ' [full-val]')."""
    for sc in r["scorers"].values():
        picks = {}
        for suffix, key in (("", "random-val"), (" [full-val]", " [full-val]")):
            if key not in sc["params"]:
                continue
            g = sc["params"][key]["grid"]
            pick = max(SELECT_FROM, key=lambda x: g[x + " val"])
            picks[key] = pick
            for block in (sc["rr"], sc["recall"], sc["top_share"], sc["recall_by_bucket"]):
                for d in (block.values() if block is sc["rr"] else [block]):
                    if pick + suffix in d:
                        d["Selected" + suffix] = d[pick + suffix]
        g = sc["params"].get("random-val", {}).get("grid", {})
        wide = {"Selected (wide)": max(SELECT_WIDE, key=lambda x: g[x + " val"]) if all(x + " val" in g for x in SELECT_WIDE) else None,
                "Selected (wide, full-val)": max(SELECT_WIDE, key=sc["select_fullval"].get) if "select_fullval" in sc else None}
        for name, pick in wide.items():
            if pick is None:
                continue
            picks[name] = pick
            for block in (sc["rr"], sc["recall"], sc["top_share"], sc["recall_by_bucket"], sc.get("ndcg", {})):
                for d in (block.values() if block is sc["rr"] else [block]):
                    if pick in d:
                        d[name] = d[pick]
        sc["selected"] = picks


def summarize(runs: list[dict]) -> dict:
    """Per-seed means, std over seeds, query-averaged MRR, and paired differences with whole-query bootstrap intervals."""
    out: dict = {"exact_coverage": float(np.mean(np.concatenate([r["exact_ok"] for r in runs]))),
                 "true_bucket_share": np.mean([r["true_bucket_share"] for r in runs], 0).tolist(),
                 "obs_bucket_share": np.mean([r["obs_bucket_share"] for r in runs], 0).tolist(),
                 "exact_subset_bucket_share": np.bincount(bucket_of(np.concatenate([np.array(r["deg_pos"])[np.array(r["exact_ok"])] for r in runs])),
                                                          minlength=NB).tolist(),
                 "chosen": [r["chosen"] for r in runs], "timing": [r["timing"] for r in runs], "scorers": {}}
    for name in [n for n in runs[0]["scorers"] if all(n in r["scorers"] for r in runs)]:
        e = out["scorers"][name] = {"params": [r["scorers"][name]["params"] for r in runs],
                                    "selected": [r["scorers"][name].get("selected") for r in runs]}
        keys = list(runs[0]["scorers"][name]["rr"]["random"])
        sets = [("random", None), ("matched", None), ("exact", "exact"), ("full", None),
                ("random", "exact"), ("matched", "exact"), ("full", "exact")]
        for neg, sub in sets:
            masks = [np.array(r["exact_ok"]) if sub else np.ones(len(r["query"]), bool) for r in runs]
            per = {v: [float(np.array(r["scorers"][name]["rr"][neg][v])[m].mean()) for r, m in zip(runs, masks)] for v in keys}
            pooled = {v: np.concatenate([np.array(r["scorers"][name]["rr"][neg][v])[m] for r, m in zip(runs, masks)]) for v in keys}
            groups = np.concatenate([np.array(r["query"])[m] + 10**7 * i for i, (r, m) in enumerate(zip(runs, masks))])
            uniq, inv = np.unique(groups, return_inverse=True)
            block = {"mrr": {v: {"mean": float(np.mean(x)), "std": float(np.std(x)), "seeds": x} for v, x in per.items()},
                     "query_mrr": {v: float((np.bincount(inv, weights=pooled[v]) / np.bincount(inv)).mean()) for v in keys}, "paired": {}}
            for suffix in ("", " [full-val]"):
                for a, b in COMPARISONS:
                    a_, b_ = a + suffix, b + suffix
                    if a_ not in pooled or b_ not in pooled:
                        continue
                    sd = [x - y for x, y in zip(per[a_], per[b_])]
                    lo, hi = clustered_ci(pooled[a_] - pooled[b_], groups)
                    dq = np.bincount(inv, weights=pooled[a_] - pooled[b_]) / np.bincount(inv)  # each query weighted once
                    block["paired"][f"{a_} - {b_}"] = {"seed_diffs": sd, "mean": float(np.mean(sd)), "ci95_query": [lo, hi],
                                                       "query_mean": float(dq.mean()), "query_share_better": float((dq > 0).mean()),
                                                       "query_share_worse": float((dq < 0).mean()),
                                                       "verdict": "win" if lo > 0 else "loss" if hi < 0 else "inconclusive"}
            e[neg + (" (exact subset)" if sub and neg != "exact" else "")] = block
        e["recall"] = {v: {k: {"mean": float(np.mean([np.mean(r["scorers"][name]["recall"][v][k]) for r in runs])),
                               "seeds": [float(np.mean(r["scorers"][name]["recall"][v][k])) for r in runs]} for k in map(str, KS)} for v in keys}
        e["top_share"] = {v: np.mean([r["scorers"][name]["top_share"][v] for r in runs], 0).tolist() for v in keys}
        e["recall_by_bucket"] = {v: np.mean([r["scorers"][name]["recall_by_bucket"][v] for r in runs], 0).tolist() for v in keys}
        e["rel_by_bucket"] = np.sum([r["scorers"][name]["rel_by_bucket"] for r in runs], 0).tolist()
        if all("diag" in r["scorers"][name] for r in runs):
            e["diag"] = {k: [float(np.mean(xs)) if (xs := [r["scorers"][name]["diag"][k][i] for r in runs if r["scorers"][name]["diag"][k][i] is not None]) else None
                             for i in range(NB)] for k in runs[0]["scorers"][name]["diag"]}
    return out


def main() -> None:
    # fifth-review runs (outputs/review5_raw) replace the earlier runs of the same dataset
    by_ds: dict[str, list[dict]] = {}
    for raw_dir in (ROOT / "outputs/review3_raw", ROOT / "outputs/review5_raw"):
        found: dict[str, list[dict]] = {}
        for f in sorted(raw_dir.glob("*.json")):
            r = json.loads(f.read_text())
            add_selected(r)
            found.setdefault(r["ds"], []).append(r)
        by_ds.update(found)
    summary = {}
    for ds, runs in by_ds.items():
        runs.sort(key=lambda r: r["seed"])
        summary[ds] = summarize(runs)
        summary[ds]["seeds"] = [r["seed"] for r in runs]
        print(f"\n== {ds} ({len(runs)} seeds)  exact coverage {summary[ds]['exact_coverage']:.0%}")
        for name, e in summary[ds]["scorers"].items():
            m = e["full"]["mrr"]
            print(f"  {name:<20} full: " + " ".join(f"{k}={m[k]['mean']:.3f}" for k in ("Text + prior", "Structure", "Fixed w", "Gate", "Gate + prior",
                                                                                         "LR", "LR + log-degree offset", "LR + log-degree slopes")))
    (ROOT / "outputs/review3.json").write_text(json.dumps(summary, indent=1))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--run":  # local smoke run: --run cora 0 [scorer,...]
        res = run_seed(sys.argv[2], int(sys.argv[3]), full_val="--full-val" in sys.argv,
                       scorers=sys.argv[4].split(",") if len(sys.argv) > 4 and not sys.argv[4].startswith("--") else None)
        d = RAW_DIR
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{res['ds']}_seed{res['seed']}.json").write_text(json.dumps(res))
    else:
        main()
