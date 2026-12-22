"""Link prediction ranking metrics and Platonic representation alignment metrics."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import roc_auc_score


TIE_ATOL = 1e-9


def evaluate_link_ranking(
    pos_scores: np.ndarray,
    neg_scores: np.ndarray,
) -> dict[str, float]:
    """Compute MRR, Hits@10, Hits@50, and ROC-AUC from positive and negative scores.

    Args:
        pos_scores: [E] score for each positive edge
        neg_scores: [E, K] scores for K negative candidates per positive edge
    """
    if len(pos_scores) == 0:
        return {"mrr": float("nan"), "hits10": float("nan"), "hits50": float("nan"), "auc": float("nan")}

    pos = np.asarray(pos_scores, dtype=np.float64)
    neg = np.asarray(neg_scores, dtype=np.float64)

    # Scores that should tie can differ by ~1e-16 when positives and negatives are computed by
    # different summation paths; count anything within TIE_ATOL as a tie.
    diff = neg - pos[:, None]
    greater = (diff > TIE_ATOL).sum(axis=1)
    equal = (np.abs(diff) <= TIE_ATOL).sum(axis=1)
    ranks = 1.0 + greater + 0.5 * equal

    mrr = float(np.mean(1.0 / ranks))
    hits10 = float(np.mean(ranks <= 10.0))
    hits50 = float(np.mean(ranks <= 50.0))

    y_true = np.concatenate([np.ones(len(pos)), np.zeros(len(pos))])
    y_score = np.concatenate([pos, neg[:, 0]])
    auc = float(roc_auc_score(y_true, y_score))

    return {"mrr": mrr, "hits10": hits10, "hits50": hits50, "auc": auc}


def mutual_knn_alignment(
    emb_a: np.ndarray,
    emb_b: np.ndarray,
    k: int = 10,
) -> float:
    """Compute Huh et al. / Balestriero & LeCun mutual k-NN alignment score in [0, 1]."""
    a = np.asarray(emb_a, dtype=np.float64)
    b = np.asarray(emb_b, dtype=np.float64)
    n = len(a)
    k = min(k, n - 1)
    if k <= 0:
        return float("nan")

    a_norm = a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-12)
    b_norm = b / (np.linalg.norm(b, axis=1, keepdims=True) + 1e-12)

    sim_a = a_norm @ a_norm.T
    sim_b = b_norm @ b_norm.T
    np.fill_diagonal(sim_a, -np.inf)
    np.fill_diagonal(sim_b, -np.inf)

    nn_a = np.argpartition(-sim_a, kth=k - 1, axis=1)[:, :k]
    nn_b = np.argpartition(-sim_b, kth=k - 1, axis=1)[:, :k]

    overlap = 0.0
    for i in range(n):
        overlap += len(set(nn_a[i].tolist()) & set(nn_b[i].tolist())) / k
    return float(overlap / n)


def linear_cka(emb_a: np.ndarray, emb_b: np.ndarray) -> float:
    """Compute linear CKA between two aligned embedding matrices [N, d1] and [N, d2]."""
    a = emb_a - emb_a.mean(axis=0, keepdims=True)
    b = emb_b - emb_b.mean(axis=0, keepdims=True)
    cross = a.T @ b
    num = np.sum(cross * cross)
    den = np.linalg.norm(a.T @ a, "fro") * np.linalg.norm(b.T @ b, "fro")
    return float(num / (den + 1e-12))
