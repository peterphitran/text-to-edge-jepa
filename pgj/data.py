"""Datasets, the split into existing and new nodes, and negatives for validation."""

from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from itertools import islice
from pathlib import Path

import numpy as np
import scipy.sparse as sps
import torch
from huggingface_hub import hf_hub_download

REPO = "Graph-COM/Text-Attributed-Graphs"
REVISION = "c9fc08d286d11f164ea8cb61ded3179d23037f05"
DATA = Path(__file__).resolve().parent.parent / "data"

EXISTING_SHARE, VAL_SHARE = 0.70, 0.15  # the rest are test nodes
EXISTING, VAL, TEST = range(3)
DROP_EDGES_SEED = 7000  # added to the split's seed


@dataclass
class Split:
    """Existing nodes keep the edges among themselves. Validation and test nodes are new: the model never sees their edges."""

    n: int
    obs: np.ndarray  # existing nodes, sorted
    edges: np.ndarray  # [E, 2] edges between existing nodes
    deg: np.ndarray  # [n] number of those edges per node
    val: np.ndarray  # [*, 2] held-out edges (existing u, new v) for choosing settings
    test: np.ndarray  # [*, 2] held-out edges (existing u, new v) for the final score
    neighbors: list[set[int]]  # all true neighbors, only for filtering the rankings

    @cached_property
    def position(self) -> np.ndarray:
        """[n] where each node sits in `obs`; -1 for new nodes."""
        position = np.full(self.n, -1, dtype=np.int64)
        position[self.obs] = np.arange(len(self.obs))
        return position

    @cached_property
    def connected(self) -> np.ndarray:
        """Positions in `obs` of the existing nodes that have at least one edge."""
        return np.where(self.deg[self.obs] > 0)[0]

    @cached_property
    def adjacency(self) -> sps.csr_matrix:
        """Edges between existing nodes, both directions, indexed by position in `obs`."""
        a, b = self.position[self.edges].T
        ones = np.ones(2 * len(a), dtype=np.float32)
        return sps.csr_matrix((ones, (np.r_[a, b], np.r_[b, a])), shape=(len(self.obs), len(self.obs)))


def _load(graph: str, name: str):
    path = hf_hub_download(REPO, f"{graph}/{name}.pt", repo_type="dataset", revision=REVISION, local_dir=str(DATA))
    return torch.load(path, weights_only=False)


def load_graph(graph: str) -> tuple[np.ndarray, np.ndarray]:
    """Undirected edges [E, 2] without self-loops or duplicates, and the frozen SBERT embedding of every node's text."""
    ends = _load(graph, "processed_data").edge_index.cpu().numpy()
    edges = np.stack([ends.min(0), ends.max(0)], 1)
    text = torch.as_tensor(_load(graph, "sbert_x")).cpu().float().numpy()
    return np.unique(edges[edges[:, 0] != edges[:, 1]], axis=0), text


def _neighbor_sets(n: int, edges: np.ndarray) -> list[set[int]]:
    neighbors: list[set[int]] = [set() for _ in range(n)]
    for u, v in edges.tolist():
        neighbors[u].add(v)
        neighbors[v].add(u)
    return neighbors


def _drop_edges(edges: np.ndarray, keep: float, seed: int) -> np.ndarray:
    kept = np.random.default_rng(seed).permutation(len(edges))[: round(keep * len(edges))]
    return edges[np.sort(kept)]


def make_split(n: int, edges: np.ndarray, seed: int, keep_edges: float = 1.0) -> Split:
    """Assign every node a role at random. `keep_edges` < 1 drops edges between existing nodes at random."""
    if not 0 < keep_edges <= 1:
        raise ValueError(f"keep_edges must be above 0 and at most 1, not {keep_edges}")
    order = np.random.default_rng(seed).permutation(n)
    n_existing, n_val = round(n * EXISTING_SHARE), round(n * VAL_SHARE)
    role = np.full(n, TEST)
    role[order[:n_existing]] = EXISTING
    role[order[n_existing : n_existing + n_val]] = VAL
    role_u, role_v = role[edges].T

    def edges_to(new: int) -> np.ndarray:
        """Edges between an existing and a new node, with the existing node first."""
        forward = edges[(role_u == EXISTING) & (role_v == new)]
        backward = edges[(role_u == new) & (role_v == EXISTING)]
        return np.concatenate([forward, backward[:, ::-1]])

    visible = edges[(role_u == EXISTING) & (role_v == EXISTING)]
    if keep_edges < 1:
        visible = _drop_edges(visible, keep_edges, seed + DROP_EDGES_SEED)
    return Split(
        n=n,
        obs=np.where(role == EXISTING)[0],
        edges=visible,
        deg=np.bincount(visible.ravel(), minlength=n),
        val=edges_to(VAL),
        test=edges_to(TEST),
        neighbors=_neighbor_sets(n, edges),
    )


def sample_negatives(pairs: np.ndarray, split: Split, k: int, seed: int) -> np.ndarray:
    """For each (existing u, new v): k different existing nodes that aren't neighbors of v."""
    rng, out = np.random.default_rng(seed), np.empty((len(pairs), k), dtype=np.int64)
    for i, v in enumerate(pairs[:, 1]):
        chosen: set[int] = set()
        while len(chosen) < k:
            missing = k - len(chosen)
            drawn = split.obs[rng.integers(0, len(split.obs), size=missing * 2 + 16)]  # extra, since some won't qualify
            fresh = dict.fromkeys(u for u in drawn.tolist() if u not in chosen and u not in split.neighbors[v])
            chosen.update(islice(fresh, missing))
        out[i] = list(chosen)
    return out
