"""The rotation that lines the text JEPA up with the edge JEPA."""

from __future__ import annotations

from typing import NamedTuple

import numpy as np

from pgj.common import DIM, unit
from pgj.data import Split

AGREEMENT_NODES = 1000


class Aligned(NamedTuple):
    edge: np.ndarray  # [n, DIM] centered edge embeddings; zero for new nodes and nodes without edges
    text: np.ndarray  # [n, DIM] centered and rotated text embeddings
    edge_mean: np.ndarray  # [DIM] what was subtracted from the edge embeddings


def fit_rotation(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """The rotation Q that brings a @ Q closest to b (orthogonal Procrustes)."""
    u, _, vt = np.linalg.svd(a.T @ b)
    return u @ vt


def line_up(text: np.ndarray, edge: np.ndarray, split: Split) -> Aligned:
    """Center both sides and rotate the text side onto the edge side, fitted on existing nodes that have edges.

    `text` has a row for every node, `edge` for every existing node.
    """
    nodes = split.obs[split.connected]
    text_mean, edge_mean = text[nodes].mean(0), edge[split.connected].mean(0)
    centered = edge[split.connected] - edge_mean
    edge_all = np.zeros((split.n, DIM))
    edge_all[nodes] = centered
    return Aligned(edge_all, (text - text_mean) @ fit_rotation(text[nodes] - text_mean, centered), edge_mean)


def agreement(text: np.ndarray, edge: np.ndarray, seed: int) -> float:
    """How often a node's rotated text embedding is closest to its own edge embedding. Both have one row per node.

    The rotation is fitted on half of the nodes and tested on up to AGREEMENT_NODES of the others, so chance is about 0.1%.
    """
    order = np.random.default_rng(seed).permutation(len(text))
    fitted, held_out = order[: len(order) // 2], order[len(order) // 2 :][:AGREEMENT_NODES]
    text, edge = text - text[fitted].mean(0), edge - edge[fitted].mean(0)
    rotated = text[held_out] @ fit_rotation(text[fitted], edge[fitted])
    closest = (unit(rotated) @ unit(edge[held_out]).T).argmax(1)
    return float(np.mean(closest == np.arange(len(held_out))))
