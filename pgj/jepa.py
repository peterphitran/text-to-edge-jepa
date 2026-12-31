"""The two JEPAs, one that reads text and one that reads edges.

Each JEPA is trained on its own. Its loss pulls the embeddings of two connected (or nearby) nodes together, SIGReg keeps all
embeddings spread out, and, optionally, negative edges ask it to score a real pair above random unconnected nodes.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator

import numpy as np
import scipy.sparse as sps
import torch
import torch.nn as nn
import torch.nn.functional as F

from pgj.common import DEVICE, DIM, on_device, to_numpy, unit
from pgj.training import BATCH, DROPOUT, Fit, embed_in_batches, fit, mlp

HIDDEN = 512
PLAIN_PREDICTOR_HIDDEN = 256
NEIGHBOR_DROPOUT = 0.5  # share of a node's neighbor list that is dropped in training
MAX_EPOCHS = 800
MIN_STEPS, MAX_STEPS = 8, 60  # batches per epoch; in between, one pass over the edges

SIGREG_DIRECTIONS = 128
SIGREG_RANGE, SIGREG_POINTS = 5.0, 17  # where the Epps-Pulley test is evaluated, as LeJEPA recommends

NEGATIVES = 256  # shared by all pairs of a batch
TEMPERATURE = 0.1

PAIR_SOURCES = ("edges", "walks")  # what counts as two nodes that belong together
WALK_CONTINUE = 0.85  # chance that a random walk takes another step
WALK_MAX_STEPS = 8


class TextEncoder(nn.Module):
    """Reads a node's text: a small network on top of its frozen SBERT embedding."""

    def __init__(self, text: torch.Tensor, obs: np.ndarray) -> None:
        super().__init__()
        self.text, self.text_obs = text, text[on_device(obs)]
        self.body = mlp(text.shape[1], HIDDEN, DIM)

    def forward(self, positions: torch.Tensor) -> torch.Tensor:
        return self.body(self.text_obs[positions])

    def embed_all(self) -> torch.Tensor:
        """Every node of the graph, new ones included."""
        return embed_in_batches(self.body, self.text)


class EdgeEncoder(nn.Module):
    """Reads a node's list of neighbors: every existing node has a learned vector, and a node combines its neighbors' vectors.

    A node never sees its own vector or any text.
    """

    def __init__(self, adj: sps.csr_matrix) -> None:
        super().__init__()
        coo, deg = adj.tocoo(), np.maximum(np.asarray(adj.sum(1)).ravel(), 1)
        self.n = adj.shape[0]
        self.index = torch.as_tensor(np.stack([coo.row, coo.col]), dtype=torch.long, device=DEVICE)
        self.weight = torch.as_tensor(1 / np.sqrt(deg[coo.row] * deg[coo.col]), dtype=torch.float32, device=DEVICE)
        self.vectors = nn.Parameter(torch.randn(self.n, HIDDEN, device=DEVICE) / HIDDEN**0.5)
        self.out = nn.Sequential(nn.LayerNorm(HIDDEN), nn.GELU(), nn.Dropout(DROPOUT), nn.Linear(HIDDEN, DIM)).to(
            DEVICE
        )

    def forward(self, positions: torch.Tensor, keep: torch.Tensor | None = None) -> torch.Tensor:
        """`keep` marks the edges that may be read (all by default)."""
        weight = self.weight if keep is None else self.weight * keep
        weight = F.dropout(weight, NEIGHBOR_DROPOUT, self.training)
        neighbors = torch.sparse_coo_tensor(self.index, weight, (self.n, self.n), check_invariants=False)
        return self.out(torch.sparse.mm(neighbors, self.vectors)[positions])

    def embed_all(self, keep: torch.Tensor | None = None) -> torch.Tensor:
        """Every existing node."""
        return self(torch.arange(self.n, device=DEVICE), keep)


def sigreg(z: torch.Tensor) -> torch.Tensor:
    """SIGReg (LeJEPA): seen from many random directions, the embeddings should follow a standard bell curve.

    Epps-Pulley test: compares the characteristic function of each projection with that of N(0, 1).
    """
    projected = z @ F.normalize(torch.randn(z.shape[1], SIGREG_DIRECTIONS, device=z.device), dim=0)
    grid = torch.linspace(-SIGREG_RANGE, SIGREG_RANGE, SIGREG_POINTS, device=z.device)
    step, t = (
        float(grid[1] - grid[0]),
        grid[grid > 0],
    )  # the two halves are equal and t = 0 adds nothing, so use one half twice
    target = torch.exp(-0.5 * t * t)
    angles = projected[..., None] * t
    gap = (torch.cos(angles).mean(0) - target) ** 2 + torch.sin(angles).mean(0) ** 2
    return len(z) * (gap * 2 * target * step).sum(-1).mean()


def negative_loss(
    anchor: torch.Tensor, positive: torch.Tensor, negatives: torch.Tensor, excluded: torch.Tensor
) -> torch.Tensor:
    """Cross-entropy of each real pair among random nodes. excluded[i, j]: negative j doesn't count for pair i."""
    anchor, positive, negatives = (F.normalize(z, dim=1) for z in (anchor, positive, negatives))
    real = (anchor * positive).sum(1, keepdim=True) / TEMPERATURE
    fake = (anchor @ negatives.T / TEMPERATURE).masked_fill(excluded, -torch.inf)
    real_column = torch.zeros(len(real), dtype=torch.long, device=real.device)
    return F.cross_entropy(torch.cat([real, fake], 1), real_column)


class EdgeLookup:
    """Tells which of many (node, node) pairs are connected, with a binary search over all edges."""

    def __init__(self, adj: sps.csr_matrix) -> None:
        coo = adj.tocoo()
        self.n = adj.shape[0]
        self.keys = on_device(np.sort(coo.row.astype(np.int64) * self.n + coo.col))

    def connected(self, u: torch.Tensor, others: torch.Tensor) -> torch.Tensor:
        """[len(u), len(others)] whether each u has an edge to each of the others."""
        key = u[:, None] * self.n + others[None]
        return self.keys[torch.searchsorted(self.keys, key).clamp(max=len(self.keys) - 1)] == key


def random_walk_pairs(adj: sps.csr_matrix, count: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Start and end of random walks of 1 to WALK_MAX_STEPS steps."""
    deg = np.diff(adj.indptr)
    start = np.where(deg > 0)[0]
    u = rng.choice(start, size=count, p=deg[start] / deg[start].sum())
    v, length = u.copy(), np.minimum(rng.geometric(p=1.0 - WALK_CONTINUE, size=count), WALK_MAX_STEPS)
    for step in range(1, length.max() + 1):
        walking = length >= step
        choice = (rng.random(walking.sum()) * deg[v[walking]]).astype(np.int64)
        v[walking] = adj.indices[adj.indptr[v[walking]] + choice]
    return u, v


class BatchSampler:
    """Draws an epoch of batches: pairs (u, v) that belong together, and random existing nodes r. All are positions in `obs`."""

    def __init__(self, adj: sps.csr_matrix, source: str, seed: int) -> None:
        coo = adj.tocoo()
        self.adj, self.source, self.rng = adj, source, np.random.default_rng(seed)
        self.edges = np.stack([coo.row, coo.col], 1)
        self.connected = on_device(np.where(np.diff(adj.indptr) > 0)[0])
        self.steps = int(np.clip(len(self.edges) // BATCH, MIN_STEPS, MAX_STEPS))

    def _pairs(self, count: int) -> tuple[np.ndarray, np.ndarray]:
        if self.source == "walks":
            return random_walk_pairs(self.adj, count, self.rng)
        return self.edges[self.rng.integers(0, len(self.edges), size=count)].T

    def epoch(self) -> Iterator[tuple[torch.Tensor, torch.Tensor, torch.Tensor]]:
        us, vs = (torch.as_tensor(p.copy(), dtype=torch.long, device=DEVICE) for p in self._pairs(self.steps * BATCH))
        for u, v in zip(us.split(BATCH), vs.split(BATCH), strict=True):
            yield u, v, self.connected[torch.randint(0, len(self.connected), (BATCH,), device=DEVICE)]


def train_jepa(
    make_net: Callable[[], TextEncoder | EdgeEncoder],
    adj: sps.csr_matrix,
    source: str,
    sigreg_weight: float,
    lr: float,
    score: Callable[[np.ndarray], float],
    seed: int,
    negatives: bool,
) -> Fit:
    """Train one JEPA. `source` is one of PAIR_SOURCES, and `score` rates the embeddings on validation edges."""
    torch.manual_seed(seed)  # before the network is made, so its weights are reproducible
    net, sampler, lookup = make_net(), BatchSampler(adj, source, seed), EdgeLookup(adj)

    def epoch_losses() -> Iterator[torch.Tensor]:
        for u, v, r in sampler.epoch():
            zu, zv, zr = net(torch.cat([u, v, r])).split(BATCH)
            pull = F.mse_loss(zu, zv)
            if negatives:  # the first random nodes double as the negatives
                neg = r[:NEGATIVES]
                excluded = lookup.connected(u, neg) | (neg == u[:, None]) | (neg == v[:, None])
                pull = pull + negative_loss(zu, zv, zr[:NEGATIVES], excluded)
            yield (1 - sigreg_weight) * pull + sigreg_weight * sigreg(zr)

    return fit(net, lr, epoch_losses, lambda: to_numpy(net.embed_all()), score, MAX_EPOCHS)


def train_plain_jepa(
    text: torch.Tensor,
    obs: np.ndarray,
    adj: sps.csr_matrix,
    source: str,
    sigreg_weight: float,
    lr: float,
    score: Callable[[np.ndarray], float],
    seed: int,
) -> Fit:
    """The earlier version, closer to a standard JEPA: text only, with a predictor that guesses a connected node's embedding.

    Its embeddings are [2, n, DIM]: every node as an existing node, and as a new node (after the predictor).
    """
    torch.manual_seed(seed)
    encoder, predictor = TextEncoder(text, obs), mlp(DIM, PLAIN_PREDICTOR_HIDDEN, DIM)
    sampler = BatchSampler(adj, source, seed)

    def epoch_losses() -> Iterator[torch.Tensor]:
        for u, v, r in sampler.epoch():
            guess = predictor(encoder(u))
            yield (1 - sigreg_weight) * F.mse_loss(guess, encoder(v)) + sigreg_weight * sigreg(encoder(r))

    def embed() -> np.ndarray:
        z = encoder.embed_all()
        return np.stack([unit(to_numpy(z)), unit(to_numpy(predictor(z)))])

    return fit(nn.ModuleList([encoder, predictor]), lr, epoch_losses, embed, score, MAX_EPOCHS)
