"""Scoring. A method gives every existing node u a vector left[u] and every new node v a vector right[v]; a pair scores
left[u] . right[v].

The mixed score is w * model + (1 - w) * text similarity, with w = d / (d + tau) and d the number of edges u has. Both scores
are first put on the same scale (z-scores over random pairs). tau is chosen on validation edges.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property

import numpy as np
import torch

from pgj.common import DEVICE, on_device, unit
from pgj.data import Split, sample_negatives

TAUS = (0.1, 0.5, 1.5, 3.0, 8.0, 20.0, 50.0, 100.0, 200.0, 500.0)
MAX_EDGES = 3000  # validation and test edges used per split
VAL_NEGATIVES = 200
SCALE_PAIRS, MIN_SCALE_PAIRS = 5000, 500  # random pairs behind a z-score
VAL_BATCH, TEST_BATCH = 512, 256
TIE = 1e-9
SUBSAMPLE_SEED, NEGATIVES_SEED = 99, 500  # added to the split's seed


def reciprocal_rank(true: torch.Tensor, others: torch.Tensor) -> torch.Tensor:
    """1 / rank of each true score among the others in its row; a tie counts as half a place."""
    if not torch.isfinite(true).all() or others.isnan().any():  # comparisons with NaN are false, which would mean rank 1
        raise ValueError("some scores are not finite; training probably diverged")
    gap = others - true[:, None]
    return 1.0 / (1.0 + (gap > TIE).sum(1) + 0.5 * (gap.abs() <= TIE).sum(1)).double()


def mix(model: torch.Tensor, text: torch.Tensor, deg: torch.Tensor, tau: float) -> torch.Tensor:
    w = deg / (deg + tau)
    return w * model + (1 - w) * text


def _double(a: np.ndarray) -> torch.Tensor:
    return torch.as_tensor(a, dtype=torch.float64, device=DEVICE)


def _subsample(edges: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    return edges[rng.choice(len(edges), MAX_EDGES, replace=False)] if len(edges) > MAX_EDGES else edges


@dataclass
class Scorer:
    """Scores (existing u, new v) pairs as (left[u] . right[v] - mean) / std."""

    left: np.ndarray
    right: np.ndarray
    obs: np.ndarray
    mean: float = 0.0
    std: float = 1.0

    @cached_property
    def _left_obs(self) -> torch.Tensor:
        return _double(self.left[self.obs]).T

    def edges_and_negatives(self, edges: np.ndarray, negatives: np.ndarray) -> tuple[torch.Tensor, torch.Tensor]:
        """Scores of the edges, and of the same new nodes with each of their negatives."""
        new = self.right[edges[:, 1]]
        real = (new * self.left[edges[:, 0]]).sum(1)
        batches = [slice(i, i + VAL_BATCH) for i in range(0, len(new), VAL_BATCH)]
        fake = np.concatenate([np.einsum("ek,ejk->ej", new[b], self.left[negatives[b]]) for b in batches])
        return _double((real - self.mean) / self.std), _double((fake - self.mean) / self.std)

    def against_all(self, new_nodes: np.ndarray) -> torch.Tensor:
        """[len(new_nodes), len(obs)] scores with every existing node."""
        return (_double(self.right[new_nodes]) @ self._left_obs - self.mean) / self.std


class Evaluator:
    """Validation and test scores for one split."""

    def __init__(self, text: np.ndarray, split: Split, seed: int) -> None:
        self.split, self.seed = split, seed
        rng = np.random.default_rng(seed + SUBSAMPLE_SEED)
        self.val, self.test = _subsample(split.val, rng), _subsample(split.test, rng)
        self.val_negatives = sample_negatives(self.val, split, VAL_NEGATIVES, seed + NEGATIVES_SEED)
        text = unit(text)
        # small graphs use fewer pairs here than a model's score does; kept, because the saved results depend on it
        self.text_scorer = self._scaled(text, text, min(SCALE_PAIRS, max(MIN_SCALE_PAIRS, 2 * len(split.connected))))

    def _scaled(self, left: np.ndarray, right: np.ndarray, pairs: int = SCALE_PAIRS) -> Scorer:
        """A scorer whose scores have mean 0 and spread 1 over random pairs of existing nodes."""
        rng, nodes = np.random.default_rng(self.seed), self.split.obs[self.split.connected]
        u, v = rng.choice(nodes, pairs), rng.choice(nodes, pairs)
        scores = (left[u] * right[v]).sum(1)
        return Scorer(left, right, self.split.obs, float(scores.mean()), float(scores.std()) + 1e-8)

    def val_mrr(self, left: np.ndarray, right: np.ndarray) -> float:
        """The model alone on validation edges, against random unconnected nodes. Every setting except tau is chosen by this."""
        scorer = Scorer(left, right, self.split.obs)
        return float(reciprocal_rank(*scorer.edges_and_negatives(self.val, self.val_negatives)).mean())

    def _choose_tau(self, model: Scorer) -> float:
        model_real, model_fake = model.edges_and_negatives(self.val, self.val_negatives)
        text_real, text_fake = self.text_scorer.edges_and_negatives(self.val, self.val_negatives)
        deg_real, deg_fake = _double(self.split.deg[self.val[:, 0]]), _double(self.split.deg[self.val_negatives])

        def mixed_mrr(tau: float) -> float:
            real, fake = mix(model_real, text_real, deg_real, tau), mix(model_fake, text_fake, deg_fake, tau)
            return float(reciprocal_rank(real, fake).mean())

        return max(TAUS, key=mixed_mrr)

    def _true_neighbors(self, new_nodes: np.ndarray) -> torch.Tensor:
        """[len(new_nodes), len(obs)] whether each existing node is a true neighbor."""
        mask = np.zeros((len(new_nodes), len(self.split.obs)), dtype=bool)
        for row, node in enumerate(new_nodes):
            positions = self.split.position[list(self.split.neighbors[node])]
            mask[row, positions[positions >= 0]] = True
        return on_device(mask)

    def test_mrr(self, left: np.ndarray, right: np.ndarray) -> dict[str, float]:
        """Test MRR against all existing nodes, leaving out the new node's other true neighbors."""
        scorer = self._scaled(left, right)
        tau, deg = self._choose_tau(scorer), _double(self.split.deg[self.split.obs])
        ranks: dict[str, list[torch.Tensor]] = {"text": [], "alone": [], "mixed": []}
        for edges in np.array_split(self.test, max(1, len(self.test) // TEST_BATCH)):
            new_nodes, target = edges[:, 1], on_device(self.split.position[edges[:, 0]])[:, None]
            true_neighbors = self._true_neighbors(new_nodes)
            model, text = scorer.against_all(new_nodes), self.text_scorer.against_all(new_nodes)
            for name, scores in (("text", text), ("alone", model), ("mixed", mix(model, text, deg, tau))):
                ranks[name].append(
                    reciprocal_rank(scores.gather(1, target)[:, 0], scores.masked_fill(true_neighbors, -torch.inf))
                )
        return {**{name: float(torch.cat(r).mean()) for name, r in ranks.items()}, "tau": tau}
