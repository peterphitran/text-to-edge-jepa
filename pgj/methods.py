"""The methods that are compared. Each one tries its grid of settings, keeps the best on validation, and is scored on test."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from functools import partial
from itertools import product
from typing import NamedTuple

import numpy as np
import torch

from pgj.align import agreement, line_up
from pgj.common import standardize, unit
from pgj.data import Split, load_graph, make_split
from pgj.deal import train_deal
from pgj.evaluate import Evaluator
from pgj.jepa import PAIR_SOURCES, EdgeEncoder, TextEncoder, train_jepa, train_plain_jepa
from pgj.predictor import train_predictor
from pgj.training import Fit

JEPA_GRID = tuple(product((0.002, 0.02, 0.2), (1e-3, 3e-3)))  # SIGReg weight, learning rate
DEAL_GRID = tuple(product((1e-3, 3e-3), (100, 200, 400, 800, 1600, 3200, 6400)))  # learning rate, epochs
DEAL_MIX = (0.0, 0.25, 0.5, 0.75, 1.0)  # share of the edge side in DEAL's validation score


class Trained(NamedTuple):
    """A trained model and the settings it was trained with."""

    fit: Fit
    settings: dict


class JepaPair(NamedTuple):
    source: str
    text: Trained
    edge: Trained


def _best_jepa(train: Callable[[float, float], Fit]) -> Trained:
    """Train with every setting of the grid; the first one wins a tie."""
    runs = (Trained(train(weight, lr), {"sigreg": weight, "lr": lr}) for weight, lr in JEPA_GRID)
    return max(runs, key=lambda run: run.fit.score)


def _train_pair(x: torch.Tensor, split: Split, ev: Evaluator, seed: int, negatives: bool, source: str) -> JepaPair:
    """The text JEPA, chosen by how well text embeddings alone find neighbors, then the edge JEPA, chosen after the rotation."""

    def score_text(z: np.ndarray) -> float:
        return ev.val_mrr(unit(z), unit(z))

    def score_edge(z: np.ndarray) -> float:
        aligned = line_up(text.fit.embeddings, z, split)
        return ev.val_mrr(unit(aligned.edge), unit(aligned.text))

    def train(make_net: Callable, score: Callable, weight: float, lr: float) -> Fit:
        return train_jepa(make_net, split.adjacency, source, weight, lr, score, seed, negatives)

    text = _best_jepa(partial(train, lambda: TextEncoder(x, split.obs), score_text))
    edge = _best_jepa(partial(train, lambda: EdgeEncoder(split.adjacency), score_edge))
    return JepaPair(source, text, edge)


def platonic(text: np.ndarray, split: Split, ev: Evaluator, seed: int, negatives: bool) -> dict:
    x = standardize(text.astype(np.float64), split.obs)
    pairs = (_train_pair(x, split, ev, seed, negatives, source) for source in PAIR_SOURCES)
    best = max(pairs, key=lambda pair: pair.edge.fit.score)
    text_emb, edge_emb = best.text.fit.embeddings, best.edge.fit.embeddings

    aligned = line_up(text_emb, edge_emb, split)
    left = unit(aligned.edge)
    network = train_predictor(aligned, best.edge.fit.net, split, lambda guess: ev.val_mrr(left, guess), seed)
    return {
        "chosen": {
            "pairs": best.source,
            "text": {**best.text.settings, "epoch": best.text.fit.epoch},
            "edge": {**best.edge.settings, "epoch": best.edge.fit.epoch},
            "network_epoch": network.epoch,
        },
        "agreement": agreement(text_emb[split.obs[split.connected]], edge_emb[split.connected], seed),
        "rotation": ev.test_mrr(left, unit(aligned.text)),
        "rotation+network": ev.test_mrr(left, network.embeddings),
    }


def plain(text: np.ndarray, split: Split, ev: Evaluator, seed: int) -> dict:
    x = standardize(text.astype(np.float64), split.obs)

    def train(source: str, weight: float, lr: float) -> Fit:
        return train_plain_jepa(x, split.obs, split.adjacency, source, weight, lr, lambda z: ev.val_mrr(*z), seed)

    runs = ((source, _best_jepa(partial(train, source))) for source in PAIR_SOURCES)
    source, best = max(runs, key=lambda run: run[1].fit.score)
    return {"chosen": {"pairs": source, **best.settings}, "plain": ev.test_mrr(*best.fit.embeddings)}


class DealRun(NamedTuple):
    score: float
    mixed_side: np.ndarray
    edge_side: np.ndarray
    text_side: np.ndarray
    settings: dict


def deal(text: np.ndarray, split: Split, ev: Evaluator, seed: int) -> dict:
    """Two scores for an existing node: "deal" uses its edge side, "deal-own" the mix of both sides that validation picked.

    The learning rate and epochs of both are the ones that did best with that mix.
    """

    def runs() -> Iterator[DealRun]:
        for lr, epochs in DEAL_GRID:
            text_side, edge_side = train_deal(text, split, epochs, lr, seed)
            for share in DEAL_MIX:
                mixed_side = share * edge_side + (1 - share) * text_side
                settings = {"lr": lr, "epochs": epochs, "mix": share}
                yield DealRun(ev.val_mrr(mixed_side, text_side), mixed_side, edge_side, text_side, settings)

    best = max(runs(), key=lambda run: run.score)
    return {
        "chosen": best.settings,
        "deal": ev.test_mrr(best.edge_side, best.text_side),
        "deal-own": ev.test_mrr(best.mixed_side, best.text_side),
    }


_RUNNERS = {
    "platonic": partial(platonic, negatives=True),
    "platonic-no-negatives": partial(platonic, negatives=False),
    "plain": plain,
    "deal": deal,
}


def run(graph: str, split_seed: int, method: str, keep_edges: float = 1.0) -> dict:
    """Train and test one method on one random split of one graph."""
    edges, text = load_graph(graph)
    split = make_split(len(text), edges, split_seed, keep_edges)
    result = _RUNNERS[method](text, split, Evaluator(text, split, split_seed), split_seed)
    return {"graph": graph, "split": split_seed, "method": method, "keep_edges": keep_edges, **result}
