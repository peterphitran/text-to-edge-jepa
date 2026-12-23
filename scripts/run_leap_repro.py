"""Does our LEAP port reproduce LEAP on one of its own settings?

LEAP's inductive PubMed setting (Samy et al., Table 2): Planetoid PubMed with its 500 TF-IDF features,
80 / 10 / 10 % of nodes for training / validation / test, new nodes without edges, AUC and AP with one
negative per positive, model chosen on validation AP. The paper reports 94.9 +- 0.6 AUC and
92.8 +- 0.3 AP (5 runs). Released settings: 500 anchors, dropout 0.99, learning rate 0.01, up to 10,000 epochs.

Here: our port (leap_baseline.py) with those settings, 3 seeds; positives are every edge between a test
node and a training node. Two kinds of negatives, one per positive, with the model chosen on validation AP
under the same kind:
  ours      the test node paired with a uniform observed non-neighbor (the protocol of our tables)
  released  a uniform random pair of any two nodes of the graph, as the released code's RandomLinkSplit
            draws them (most such pairs touch no new node)

    modal run scripts/modal_leap_repro.py   # writes outputs/leap_repro.json
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pgj.data import make_cold_start_split, sample_eval_negatives  # noqa: E402
from scripts.leap_baseline import train_leap  # noqa: E402

RELEASED = {"num_anchors": 500, "dropout": 0.99, "lr": 0.01}
REPORTED = {"auc": [94.9, 0.6], "ap": [92.8, 0.3]}


def load_pubmed_tfidf() -> tuple[int, np.ndarray, np.ndarray]:
    import torch

    d = torch.load(ROOT / "data/pyg_planetoid/PubMed/processed/data.pt", weights_only=False)[0]
    x = d["x"].numpy().astype(np.float32)
    ei = d["edge_index"].numpy()
    u, v = np.minimum(ei[0], ei[1]), np.maximum(ei[0], ei[1])
    m = u != v
    return len(x), np.unique(np.stack([u[m], v[m]], 1), axis=0), x


def auc_ap(z: np.ndarray, pos: np.ndarray, neg: np.ndarray) -> tuple[float, float]:
    """neg: [E] existing nodes paired with each positive's new node, or [E, 2] arbitrary node pairs."""
    sp = np.sum(z[pos[:, 0]] * z[pos[:, 1]], 1)
    sn = np.sum(z[neg] * z[pos[:, 1]], 1) if neg.ndim == 1 else np.sum(z[neg[:, 0]] * z[neg[:, 1]], 1)
    y = np.r_[np.ones(len(sp)), np.zeros(len(sn))]
    s = np.r_[sp, sn]
    return float(roc_auc_score(y, s)), float(average_precision_score(y, s))


def random_pairs(n: int, size: int, all_adj, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    out = []
    while len(out) < size:
        u, v = rng.integers(0, n, 2)
        if u != v and int(v) not in all_adj[int(u)]:
            out.append((u, v))
    return np.array(out)


def run_seed(seed: int, negatives: str = "ours", max_epochs: int = 10000) -> dict:
    n, edges, x = load_pubmed_tfidf()
    sp = make_cold_start_split(n, edges, obs_frac=0.80, val_frac=0.10, seed=seed)
    if negatives == "ours":
        val_neg = sample_eval_negatives(sp.val_new_old, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=1, seed=seed + 500)[:, 0]
        test_neg = sample_eval_negatives(sp.test_new_old, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=1, seed=seed + 1000)[:, 0]
    else:
        val_neg = random_pairs(n, len(sp.val_new_old), sp.all_adj, seed + 500)
        test_neg = random_pairs(n, len(sp.test_new_old), sp.all_adj, seed + 1000)
    val_new, test_new = np.unique(sp.val_new_old[:, 1]), np.unique(sp.test_new_old[:, 1])
    r = train_leap(x, sp.obs_nodes, sp.obs_edges, lambda embed: auc_ap(embed(val_new), sp.val_new_old, val_neg)[1],
                   seed=seed, max_epochs=max_epochs, patience=40, **RELEASED)
    auc, ap = auc_ap(r["embed"](test_new), sp.test_new_old, test_neg)
    out = {"seed": seed, "negatives": negatives, "auc": auc, "ap": ap, "val_ap": r["val"], "epoch": r["epoch"], "full_graph": r["full_graph"],
           "n_test_edges": len(sp.test_new_old), "n_obs_edges": len(sp.obs_edges)}
    print(out, flush=True)
    return out
