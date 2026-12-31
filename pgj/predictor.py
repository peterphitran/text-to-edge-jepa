"""The small network: starts from a node's rotated text embedding and learns to land on a neighbor's edge embedding.

To practice for new nodes, a random 10% of the existing nodes with edges are treated as new in every epoch: their edges are
hidden when the edge JEPA is read, and the network has to find their neighbors from text alone. Both JEPAs stay frozen.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from pgj.align import Aligned
from pgj.common import DEVICE, DIM, on_device, to_numpy, unit
from pgj.data import Split
from pgj.jepa import EdgeEncoder
from pgj.training import BATCH, DROPOUT, Fit, embed_in_batches, fit

HIDDEN = 512
HIDDEN_NODES = 0.1  # share of the connected nodes that are treated as new in an epoch
STEPS_PER_EPOCH = 10
MAX_EPOCHS = 400
LR = 1e-3


class Predictor(nn.Module):
    def __init__(self) -> None:
        super().__init__()
        self.body = nn.Sequential(nn.Linear(DIM, HIDDEN), nn.GELU(), nn.Dropout(DROPOUT))
        self.out = nn.Linear(HIDDEN, DIM)
        with torch.no_grad():
            self.out.weight.mul_(0.1)  # start close to the plain rotation
            self.out.bias.zero_()

    def forward(self, rotated_text: torch.Tensor) -> torch.Tensor:
        return rotated_text + self.out(self.body(rotated_text))


def train_predictor(
    aligned: Aligned, edge_net: EdgeEncoder, split: Split, score: Callable[[np.ndarray], float], seed: int
) -> Fit:
    """The embeddings of the result are the network's guesses for all nodes, with length 1."""
    text = torch.as_tensor(aligned.text, dtype=torch.float32, device=DEVICE)
    edge_mean = torch.as_tensor(aligned.edge_mean, dtype=torch.float32, device=DEVICE)
    text_obs, connected = text[on_device(split.obs)], on_device(split.connected)
    n_hidden = max(1, int(HIDDEN_NODES * len(connected)))
    row, col = edge_net.index
    torch.manual_seed(seed)
    rng, net = np.random.default_rng(seed), Predictor().to(DEVICE)

    def epoch_losses() -> Iterator[torch.Tensor]:
        hidden = torch.zeros(len(split.obs), dtype=torch.bool, device=DEVICE)
        hidden[connected[on_device(rng.choice(len(connected), n_hidden, replace=False))]] = True
        touches_hidden_node = hidden[row] | hidden[col]  # one answer per edge
        keep = ~touches_hidden_node
        readable = torch.zeros_like(hidden)
        readable[row[keep]] = True  # nodes that still have an edge to read
        with torch.no_grad():
            target = (edge_net.embed_all(keep.float()) - edge_mean) * readable[:, None]
        practice = (hidden[row] & readable[col]).nonzero()[:, 0]  # edges from a hidden node to a node that isn't
        if not len(practice):
            return
        for _ in range(STEPS_PER_EPOCH):
            pick = practice[torch.randint(0, len(practice), (BATCH,), device=DEVICE)]
            yield F.mse_loss(net(text_obs[row[pick]]), target[col[pick]])

    return fit(net, LR, epoch_losses, lambda: unit(to_numpy(embed_in_batches(net, text))), score, MAX_EPOCHS)
