"""Train one method on one graph and split, and print its test scores.

    uv run python scripts/run.py cora 0 ours

Methods:
    ours                two JEPAs with negative edges, the rotation, then the small network (reports both stages)
    ours-no-negatives   the same without negative edges
    plain               the earlier JEPA that only reads text
    deal                DEAL
Settings are chosen on validation edges only. A GPU is strongly recommended.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pgj.data import GRAPHS, Split, load_graph, make_split  # noqa: E402
from pgj.deal import train_deal  # noqa: E402
from pgj.evaluate import Evaluator  # noqa: E402
from pgj.jepa import DEVICE, DIM, HIDDEN, EdgeEncoder, agreement, fit_rotation, mlp, train_jepa, train_plain_jepa, unit  # noqa: E402
from pgj.predictor import train_predictor  # noqa: E402

METHODS = ["ours", "ours-no-negatives", "plain", "deal"]
JEPA_GRID = list(itertools.product([0.002, 0.02, 0.2], [1e-3, 3e-3]))  # SIGReg weight, learning rate
DEAL_GRID = list(itertools.product([1e-3, 3e-3], [100, 200, 400, 800, 1600, 3200, 6400]))  # learning rate, epochs
DEAL_MIX = [0.0, 0.25, 0.5, 0.75, 1.0]  # share of the edge side in DEAL's validation score


def standardize(text: np.ndarray, obs: np.ndarray) -> torch.Tensor:
    x = text.astype(np.float64)
    return torch.tensor((x - x[obs].mean(0)) / (x[obs].std(0) + 1e-6), dtype=torch.float32, device=DEVICE)


def ours(text: np.ndarray, split: Split, ev: Evaluator, seed: int, negatives: bool) -> dict:
    x, adj, obs, connected = standardize(text, split.obs), split.adjacency(), split.obs, split.connected
    x_obs, nodes, everyone = x[torch.as_tensor(obs, device=DEVICE)], obs[connected], torch.arange(len(obs), device=DEVICE)

    def line_up(T: np.ndarray, S: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Center both sides and rotate the text side onto the edge side, fitted on existing nodes that have edges."""
        mt, ms = T[nodes].mean(0), S[connected].mean(0)
        edge = np.zeros((split.n, DIM))
        edge[nodes] = S[connected] - ms
        return edge, (T - mt) @ fit_rotation(T[nodes] - mt, S[connected] - ms)

    best = None
    for pairs in ("edges", "walks"):
        side = None  # the text JEPA, chosen by how well text embeddings alone find neighbors
        for reg, lr in JEPA_GRID:
            m, z, epoch, _ = train_jepa(
                lambda: mlp(x.shape[1], HIDDEN, DIM), lambda f, i: f(x_obs[i]), lambda f: torch.cat([f(b) for b in x.split(8192)]),
                adj, connected, pairs, reg, lr, lambda z: ev.val_mrr(unit(z), unit(z)), seed, negatives,
            )
            if side is None or m > side[0]:
                side = m, z, {"sigreg": reg, "lr": lr, "epoch": epoch}
        T = side[1]
        for reg, lr in JEPA_GRID:  # the edge JEPA, chosen after the rotation
            m, S, epoch, net = train_jepa(
                lambda: EdgeEncoder(adj), lambda f, i: f(i), lambda f: f(everyone), adj, connected, pairs, reg, lr,
                lambda S: ev.val_mrr(*map(unit, line_up(T, S))), seed, negatives,  # noqa: B023
            )
            if best is None or m > best[0]:
                best = m, T, S, net, {"pairs": pairs, "text": side[2], "edge": {"sigreg": reg, "lr": lr, "epoch": epoch}}
    _, T, S, net, chosen = best
    edge, rotated = line_up(T, S)
    L = unit(edge)
    _, guess, epoch = train_predictor(rotated, obs, connected, net, S[connected].mean(0), lambda P: ev.val_mrr(L, P), seed)
    return {"chosen": {**chosen, "network_epoch": epoch}, "agreement": agreement(T[nodes], S[connected], seed),
            "rotation": ev.test_mrr(L, unit(rotated)), "rotation+network": ev.test_mrr(L, guess)}


def plain(text: np.ndarray, split: Split, ev: Evaluator, seed: int) -> dict:
    x, best = standardize(text, split.obs), None
    for pairs, (reg, lr) in itertools.product(("edges", "walks"), JEPA_GRID):
        m, L, R = train_plain_jepa(x, split.obs, split.adjacency(), split.connected, pairs, reg, lr, ev.val_mrr, seed)
        if best is None or m > best[0]:
            best = m, L, R, {"pairs": pairs, "sigreg": reg, "lr": lr}
    return {"chosen": best[3], "plain": ev.test_mrr(best[1], best[2])}


def deal(text: np.ndarray, split: Split, ev: Evaluator, seed: int) -> dict:
    best = None
    for lr, epochs in DEAL_GRID:
        text_side, edge_side = train_deal(text, split.obs, split.edges, epochs, lr, seed)
        for a in DEAL_MIX:
            m = ev.val_mrr(a * edge_side + (1 - a) * text_side, text_side)
            if best is None or m > best[0]:
                best = m, a, text_side, edge_side, {"lr": lr, "epochs": epochs, "mix": a}
    _, a, text_side, edge_side, chosen = best
    # "deal" compares a new node's text side with an existing node's edge side; "deal-own" uses the mix chosen above instead
    return {"chosen": chosen, "deal": ev.test_mrr(edge_side, text_side), "deal-own": ev.test_mrr(a * edge_side + (1 - a) * text_side, text_side)}


def run(graph: str, split_seed: int, method: str, keep_edges: float = 1.0) -> dict:
    edges, text = load_graph(graph)
    split = make_split(len(text), edges, split_seed, keep_edges)
    ev = Evaluator(text, split, split_seed)
    if method.startswith("ours"):
        out = ours(text, split, ev, split_seed, negatives=method == "ours")
    else:
        out = {"plain": plain, "deal": deal}[method](text, split, ev, split_seed)
    return {"graph": graph, "split": split_seed, "method": method, "keep_edges": keep_edges, **out}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("graph", choices=GRAPHS)
    p.add_argument("split", type=int, help="random split, 0 to 9 in the results")
    p.add_argument("method", choices=METHODS)
    p.add_argument("--keep-edges", type=float, default=1.0, help="share of the edges between existing nodes to keep")
    a = p.parse_args()
    print(json.dumps(run(a.graph, a.split, a.method, a.keep_edges), indent=2))
