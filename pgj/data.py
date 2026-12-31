"""Datasets, the split into existing and new nodes, and negatives for validation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import scipy.sparse as sps
import torch
from huggingface_hub import hf_hub_download

GRAPHS = ["cora", "citeseer", "pubmed", "wikics", "bookhis"]
REPO, REVISION = "Graph-COM/Text-Attributed-Graphs", "c9fc08d286d11f164ea8cb61ded3179d23037f05"
DATA = Path(__file__).resolve().parent.parent / "data"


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

    @property
    def connected(self) -> np.ndarray:
        """Positions in `obs` of the existing nodes that have at least one edge."""
        return np.where(self.deg[self.obs] > 0)[0]

    def adjacency(self) -> sps.csr_matrix:
        """Edges between existing nodes, both directions, indexed by position in `obs`."""
        loc = np.full(self.n, -1, dtype=np.int64)
        loc[self.obs] = np.arange(len(self.obs))
        a, b = loc[self.edges[:, 0]], loc[self.edges[:, 1]]
        return sps.csr_matrix((np.ones(2 * len(a), dtype=np.float32), (np.r_[a, b], np.r_[b, a])), shape=(len(self.obs),) * 2)


def download(graph: str) -> tuple[str, str]:
    get = lambda name: hf_hub_download(REPO, f"{graph}/{name}.pt", repo_type="dataset", revision=REVISION, local_dir=str(DATA))  # noqa: E731
    return get("processed_data"), get("sbert_x")


def load_graph(graph: str) -> tuple[np.ndarray, np.ndarray]:
    """Undirected edges [E, 2] without self-loops or duplicates, and the frozen SBERT embedding of every node's text."""
    data, text = (torch.load(p, weights_only=False) for p in download(graph))
    e = data.edge_index.cpu().numpy()
    e = np.stack([e.min(0), e.max(0)], 1)
    return np.unique(e[e[:, 0] != e[:, 1]], axis=0), torch.as_tensor(text).cpu().float().numpy()


def make_split(n: int, edges: np.ndarray, seed: int, keep_edges: float = 1.0) -> Split:
    """70% existing, 15% validation, 15% test nodes. `keep_edges` < 1 drops edges between existing nodes at random."""
    perm, a, b = np.random.default_rng(seed).permutation(n), round(n * 0.70), round(n * 0.15)
    role = np.full(n, 2)
    role[perm[:a]], role[perm[a:a + b]] = 0, 1
    ru, rv = role[edges[:, 0]], role[edges[:, 1]]

    def to_new(r):
        return np.concatenate([edges[(ru == 0) & (rv == r)], edges[(ru == r) & (rv == 0)][:, ::-1]])

    neighbors: list[set[int]] = [set() for _ in range(n)]
    for u, v in edges.tolist():
        neighbors[u].add(v)
        neighbors[v].add(u)
    kept = edges[(ru == 0) & (rv == 0)]
    if keep_edges < 1:
        kept = kept[np.sort(np.random.default_rng(seed + 7000).permutation(len(kept))[: round(keep_edges * len(kept))])]
    return Split(n, np.where(role == 0)[0], kept, np.bincount(kept.ravel(), minlength=n), to_new(1), to_new(2), neighbors)


def sample_negatives(pairs: np.ndarray, split: Split, k: int, seed: int) -> np.ndarray:
    """For each (existing u, new v): k different existing nodes that aren't neighbors of v."""
    rng, out = np.random.default_rng(seed), np.empty((len(pairs), k), dtype=np.int64)
    for i, v in enumerate(pairs[:, 1]):
        chosen: set[int] = set()
        while len(chosen) < k:
            for u in split.obs[rng.integers(0, len(split.obs), size=(k - len(chosen)) * 2 + 16)].tolist():
                if u not in split.neighbors[v] and u not in chosen:
                    chosen.add(u)
                    if len(chosen) == k:
                        break
        out[i] = np.fromiter(chosen, dtype=np.int64, count=k)
    return out
