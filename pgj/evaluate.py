"""Scoring. A method gives every existing node u a vector L[u] and every new node v a vector R[v]; the pair scores L[u] . R[v].

The mixed score is w * model + (1 - w) * text similarity, with w = d / (d + tau) and d the number of edges u has. Both scores
are first put on the same scale (z-scores over random pairs). tau is chosen on validation edges.
"""

from __future__ import annotations

import numpy as np
import torch

from pgj.data import Split, sample_negatives
from pgj.jepa import DEVICE

TAUS = [0.1, 0.5, 1.5, 3.0, 8.0, 20.0, 50.0, 100.0, 200.0, 500.0]
MAX_EDGES, VAL_NEGATIVES, TIE = 3000, 200, 1e-9


def reciprocal_rank(true: torch.Tensor, others: torch.Tensor) -> torch.Tensor:
    """1 / rank of each true score among the others in its row; a tie counts as half a place."""
    gap = others - true[:, None]
    return 1.0 / (1.0 + (gap > TIE).sum(1) + 0.5 * (gap.abs() <= TIE).sum(1)).double()


def mix(model: torch.Tensor, text: torch.Tensor, d: torch.Tensor, tau: float) -> torch.Tensor:
    w = d / (d + tau)
    return w * model + (1 - w) * text


def tensor(a: np.ndarray) -> torch.Tensor:
    return torch.as_tensor(a, dtype=torch.float64, device=DEVICE)


class Evaluator:
    def __init__(self, text: np.ndarray, split: Split, seed: int) -> None:
        self.split, self.seed = split, seed
        rng = np.random.default_rng(seed + 99)
        self.val, self.test = (e[rng.choice(len(e), MAX_EDGES, replace=False)] if len(e) > MAX_EDGES else e for e in (split.val, split.test))
        self.val_neg = sample_negatives(self.val, split, VAL_NEGATIVES, seed + 500)
        self.text = text / (np.linalg.norm(text, axis=1, keepdims=True) + 1e-12)
        n = len(split.connected)
        self.text_scale = self._scale(self.text, self.text, min(5000, max(500, 2 * n)))

    def _scale(self, L: np.ndarray, R: np.ndarray, count: int) -> tuple[float, float]:
        rng, nodes = np.random.default_rng(self.seed), self.split.obs[self.split.connected]
        u, v = rng.choice(nodes, count), rng.choice(nodes, count)
        s = (L[u] * R[v]).sum(1)
        return float(s.mean()), float(s.std()) + 1e-8

    def _val_scores(self, L: np.ndarray, R: np.ndarray, mean: float = 0.0, std: float = 1.0) -> tuple[torch.Tensor, torch.Tensor]:
        q = R[self.val[:, 1]]
        neg = [np.einsum("ek,ejk->ej", q[i:i + 512], L[self.val_neg[i:i + 512]]) for i in range(0, len(q), 512)]
        return tensor(((q * L[self.val[:, 0]]).sum(1) - mean) / std), tensor((np.concatenate(neg) - mean) / std)

    def val_mrr(self, L: np.ndarray, R: np.ndarray) -> float:
        """The model alone on validation edges, against 200 random unconnected nodes each. Every setting is chosen by this."""
        return float(reciprocal_rank(*self._val_scores(L, R)).mean())

    def test_mrr(self, L: np.ndarray, R: np.ndarray) -> dict[str, float]:
        """Test MRR against all existing nodes, leaving out the new node's other true neighbors."""
        scale, deg = self._scale(L, R, 5000), tensor(self.split.deg)
        (mp, mn), (tp, tn) = self._val_scores(L, R, *scale), self._val_scores(self.text, self.text, *self.text_scale)
        dp, dn = deg[torch.as_tensor(self.val[:, 0], device=DEVICE)], deg[torch.as_tensor(self.val_neg, device=DEVICE)]
        tau = max(TAUS, key=lambda t: float(reciprocal_rank(mix(mp, tp, dp, t), mix(mn, tn, dn, t)).mean()))

        obs, loc = self.split.obs, np.full(self.split.n, -1)
        loc[obs] = np.arange(len(obs))
        d, left, left_text = deg[torch.as_tensor(obs, device=DEVICE)], tensor(L[obs]).T, tensor(self.text[obs]).T
        ranks: dict[str, list[torch.Tensor]] = {"text": [], "alone": [], "mixed": []}
        for edges in np.array_split(self.test, max(1, len(self.test) // 256)):
            u, v = torch.as_tensor(loc[edges[:, 0]], device=DEVICE), edges[:, 1]
            model = (tensor(R[v]) @ left - scale[0]) / scale[1]
            text = (tensor(self.text[v]) @ left_text - self.text_scale[0]) / self.text_scale[1]
            true = np.zeros((len(v), len(obs)), dtype=bool)
            for i, node in enumerate(v):
                known = loc[list(self.split.neighbors[node])]
                true[i, known[known >= 0]] = True
            true = torch.as_tensor(true, device=DEVICE)
            for name, s in (("text", text), ("alone", model), ("mixed", mix(model, text, d, tau))):
                ranks[name].append(reciprocal_rank(s.gather(1, u[:, None])[:, 0], s.masked_fill(true, -torch.inf)))
        return {**{k: float(torch.cat(r).mean()) for k, r in ranks.items()}, "tau": tau}
