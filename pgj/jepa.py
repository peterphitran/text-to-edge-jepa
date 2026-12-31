"""The two JEPAs, and the rotation that lines them up.

Each JEPA is trained on its own. Its loss pulls the embeddings of two connected (or nearby) nodes together, SIGReg keeps all
embeddings spread out, and, optionally, negative edges ask it to score a real pair above random unconnected nodes.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import scipy.sparse as sps
import torch
import torch.nn as nn
import torch.nn.functional as F

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
DIM, HIDDEN, BATCH = 128, 512, 2048
MAX_EPOCHS, CHECK_EVERY, PATIENCE = 800, 5, 8  # stop after 8 checks without a better validation score
DIRECTIONS, NEGATIVES, TEMPERATURE = 128, 256, 0.1


def mlp(inputs: int, hidden: int, outputs: int) -> nn.Module:
    return nn.Sequential(nn.Linear(inputs, hidden), nn.GELU(), nn.Dropout(0.1), nn.Linear(hidden, outputs)).to(DEVICE)


class EdgeEncoder(nn.Module):
    """Reads a node's list of neighbors: every existing node has a learned vector, and a node combines its neighbors' vectors.

    Half of the list is dropped at random in training. A node never sees its own vector or any text.
    """

    def __init__(self, adj: sps.csr_matrix) -> None:
        super().__init__()
        coo, deg = adj.tocoo(), np.maximum(np.asarray(adj.sum(1)).ravel(), 1)
        self.n = adj.shape[0]
        self.index = torch.as_tensor(np.stack([coo.row, coo.col]), dtype=torch.long, device=DEVICE)
        self.weight = torch.as_tensor(1 / np.sqrt(deg[coo.row] * deg[coo.col]), dtype=torch.float32, device=DEVICE)
        self.vectors = nn.Parameter(torch.randn(self.n, HIDDEN, device=DEVICE) / HIDDEN**0.5)
        self.out = nn.Sequential(nn.LayerNorm(HIDDEN), nn.GELU(), nn.Dropout(0.1), nn.Linear(HIDDEN, DIM)).to(DEVICE)

    def forward(self, nodes: torch.Tensor, keep: torch.Tensor | None = None) -> torch.Tensor:
        """`keep` marks the edges that may be read (all by default)."""
        w = self.weight if keep is None else self.weight * keep
        a = torch.sparse_coo_tensor(self.index, F.dropout(w, 0.5, self.training), (self.n, self.n), check_invariants=False)
        return self.out(torch.sparse.mm(a, self.vectors)[nodes])


def sigreg(z: torch.Tensor) -> torch.Tensor:
    """SIGReg (LeJEPA): seen from many random directions, the embeddings should follow a standard bell curve.

    Epps-Pulley test: compares the characteristic function of each projection with that of N(0, 1).
    """
    proj = z @ F.normalize(torch.randn(z.shape[1], DIRECTIONS, device=z.device), dim=0)
    grid = torch.linspace(-5.0, 5.0, 17, device=z.device)
    step, t = float(grid[1] - grid[0]), grid[grid > 0]  # the integrand is even and zero at t = 0
    target = torch.exp(-0.5 * t * t)
    angles = proj[..., None] * t
    gap = (torch.cos(angles).mean(0) - target) ** 2 + torch.sin(angles).mean(0) ** 2
    return len(z) * (gap * 2 * target * step).sum(-1).mean()


def negative_loss(zu, zv, zn, u, v, neg, known, n) -> torch.Tensor:
    """Cross-entropy of the real pair (u, v) among random nodes. Nodes that are u, v or linked to u don't count."""
    zu, zv, zn = (F.normalize(z, dim=1) for z in (zu, zv, zn))
    key = u[:, None] * n + neg[None]
    linked = known[torch.searchsorted(known, key).clamp(max=len(known) - 1)] == key
    s = (zu @ zn.T / TEMPERATURE).masked_fill(linked | (neg[None] == u[:, None]) | (neg[None] == v[:, None]), -torch.inf)
    return F.cross_entropy(torch.cat([(zu * zv).sum(1, keepdim=True) / TEMPERATURE, s], 1), torch.zeros(len(u), dtype=torch.long, device=u.device))


def random_walk_pairs(adj: sps.csr_matrix, count: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Start and end of random walks of 1 to 8 steps; after each step a walk goes on with probability 0.85."""
    deg = np.diff(adj.indptr)
    start = np.where(deg > 0)[0]
    u = rng.choice(start, size=count, p=deg[start] / deg[start].sum())
    v, steps = u.copy(), np.minimum(rng.geometric(p=1.0 - 0.85, size=count), 8)
    for step in range(1, 9):
        on = steps >= step
        if not on.any():
            break
        v[on] = adj.indices[adj.indptr[v[on]] + (rng.random(on.sum()) * deg[v[on]]).astype(np.int64)]
    return u, v


def train_jepa(
    make_net: Callable[[], nn.Module],
    read: Callable[[nn.Module, torch.Tensor], torch.Tensor],
    embed: Callable[[nn.Module], torch.Tensor],
    adj: sps.csr_matrix,
    connected: np.ndarray,
    pairs: str,
    sigreg_weight: float,
    lr: float,
    score: Callable[[np.ndarray], float],
    seed: int,
    negatives: bool,
) -> tuple[float, np.ndarray, int, nn.Module]:
    """Train one JEPA with early stopping. Returns its best validation score, embeddings, epoch and the network.

    read(net, nodes) embeds some existing nodes, embed(net) embeds everything `score` needs. `pairs` is "edges" or "walks".
    """
    torch.manual_seed(seed)
    net, rng = make_net(), np.random.default_rng(seed)
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=1e-4)
    coo, n = adj.tocoo(), adj.shape[0]
    edges = np.stack([coo.row, coo.col], 1)
    known = torch.as_tensor(np.sort(edges[:, 0].astype(np.int64) * n + edges[:, 1]), device=DEVICE)
    nodes = torch.as_tensor(connected, device=DEVICE)
    steps = int(np.clip(len(edges) // BATCH, 8, 60))
    best, state, bad = (-1.0, None, 0), None, 0
    for epoch in range(1, MAX_EPOCHS + 1):
        net.train()
        if pairs == "edges":
            pu, pv = edges[rng.integers(0, len(edges), size=steps * BATCH)].T
        else:
            pu, pv = random_walk_pairs(adj, steps * BATCH, rng)
        pu, pv = (torch.as_tensor(p.copy(), dtype=torch.long, device=DEVICE) for p in (pu, pv))
        for u, v in zip(pu.split(BATCH), pv.split(BATCH)):
            r = nodes[torch.randint(0, len(nodes), (BATCH,), device=DEVICE)]
            zu, zv, zr = read(net, torch.cat([u, v, r])).split(BATCH)
            pull = F.mse_loss(zu, zv)
            if negatives:  # the first random nodes double as the negatives
                pull = pull + negative_loss(zu, zv, zr[:NEGATIVES], u, v, r[:NEGATIVES], known, n)
            loss = (1 - sigreg_weight) * pull + sigreg_weight * sigreg(zr)
            opt.zero_grad()
            loss.backward()
            opt.step()
        if epoch % CHECK_EVERY == 0:
            net.eval()
            with torch.no_grad():
                z = embed(net).cpu().numpy().astype(np.float64)
            m = score(z)
            if m > best[0]:
                best, bad = (m, z, epoch), 0
                state = {k: t.detach().clone() for k, t in net.state_dict().items()}
            else:
                bad += 1
                if bad >= PATIENCE:
                    break
    net.load_state_dict(state)
    return *best, net.eval()


def train_plain_jepa(
    text: torch.Tensor, obs: np.ndarray, adj: sps.csr_matrix, connected: np.ndarray, pairs: str, sigreg_weight: float, lr: float,
    score: Callable[[np.ndarray, np.ndarray], float], seed: int,
) -> tuple[float, np.ndarray, np.ndarray]:
    """The earlier version, closer to a standard JEPA: text only, with a predictor that guesses a connected node's embedding."""
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    text_obs, nodes = text[torch.as_tensor(obs, device=DEVICE)], torch.as_tensor(connected, device=DEVICE)
    encoder, predictor = mlp(text.shape[1], HIDDEN, DIM), mlp(DIM, 256, DIM)
    opt = torch.optim.AdamW([*encoder.parameters(), *predictor.parameters()], lr=lr, weight_decay=1e-4)
    coo = adj.tocoo()
    edges = np.stack([coo.row, coo.col], 1)
    steps = int(np.clip(len(edges) // BATCH, 8, 60))
    best, bad = (-1.0, None, None), 0
    for epoch in range(1, MAX_EPOCHS + 1):
        encoder.train()
        predictor.train()
        if pairs == "edges":
            pu, pv = edges[rng.integers(0, len(edges), size=steps * BATCH)].T
        else:
            pu, pv = random_walk_pairs(adj, steps * BATCH, rng)
        pu, pv = (torch.as_tensor(p.copy(), dtype=torch.long, device=DEVICE) for p in (pu, pv))
        for u, v in zip(pu.split(BATCH), pv.split(BATCH)):
            r = nodes[torch.randint(0, len(nodes), (BATCH,), device=DEVICE)]
            guess = predictor(encoder(text_obs[u]))
            loss = (1 - sigreg_weight) * F.mse_loss(guess, encoder(text_obs[v])) + sigreg_weight * sigreg(encoder(text_obs[r]))
            opt.zero_grad()
            loss.backward()
            opt.step()
        if epoch % CHECK_EVERY == 0:
            encoder.eval()
            predictor.eval()
            with torch.no_grad():
                z = torch.cat([encoder(b) for b in text.split(8192)])
                old, new = (unit(t.cpu().numpy().astype(np.float64)) for t in (z, predictor(z)))
            m = score(old, new)
            if m > best[0]:
                best, bad = (m, old, new), 0
            else:
                bad += 1
                if bad >= PATIENCE:
                    break
    return best


def fit_rotation(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """The rotation Q that brings a @ Q closest to b (orthogonal Procrustes)."""
    u, _, vt = np.linalg.svd(a.T @ b)
    return u @ vt


def agreement(text: np.ndarray, edge: np.ndarray, seed: int) -> float:
    """How often a node's rotated text embedding is closest to its own edge embedding.

    The rotation is fitted on half of the nodes and tested on up to 1,000 of the others, so chance is about 0.1%.
    """
    p = np.random.default_rng(seed).permutation(len(text))
    fit, test = p[: len(p) // 2], p[len(p) // 2 :][:1000]
    mt, me = text[fit].mean(0), edge[fit].mean(0)
    x, y = unit((text[test] - mt) @ fit_rotation(text[fit] - mt, edge[fit] - me)), unit(edge[test] - me)
    return float(np.mean((x @ y.T).argmax(1) == np.arange(len(test))))


def unit(z: np.ndarray) -> np.ndarray:
    return z / (np.linalg.norm(z, axis=1, keepdims=True) + 1e-12)
