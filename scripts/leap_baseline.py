"""LEAP (Samy, Kefato and Girdzijauskas, arXiv 2503.03331) ported to the strict cold-start split.

Follows the released code (github.com/AhmedESamy/LEAP, leap.py and models/), reading only:
  anchors      the K observed nodes with the highest PageRank in the largest component of G_obs
  pseudo-new   the next K by PageRank; their edges are removed from the message graph in training
  connector    Linear(d, 128) + BatchNorm on node features; the logit of an augmented edge
               (anchor -> new node) is the dot product of the two connector outputs, its weight the sigmoid
  encoder      out = rrelu(E(x, msg + aug, w) + E(x, aug, w)), E = VGAE-style GraphConv encoder
               (mu = Linear(GraphConv(x)), log_std = Linear(GraphConv(x)), sampled in training),
               then dropout; GraphConv(x)_i = W_rel sum_j w_ji x_j + W_root x_i
  loss         VGAE reconstruction on all edges of G_obs (uniform negatives) + KL / N
               + 0.0005 * cross-entropy between the augmented-edge logits and 1 / sigmoid(shortest-path length)
  score        <z_u, z_v>
Where the port differs from the released code:
  * The connector is trained. The released script builds it outside the model and leaves it out of the
    optimizer, so its weights stay at their random initialization; the paper describes a learned connector.
  * Negatives in the reconstruction loss are drawn from observed nodes only; validation and test nodes
    have no features in the training graph.
  * At evaluation the message graph is either the training message graph (as released: pseudo-new nodes
    keep no edges) or all of G_obs, chosen on validation with the other settings.
No PyTorch Geometric dependency: GraphConv, VGAE sampling and the losses are written out below.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import scipy.sparse as sp_sparse
import torch
import torch.nn as nn
import torch.nn.functional as F
from scipy.sparse.csgraph import connected_components, shortest_path

EPS = 1e-15
MAX_LOGSTD = 10.0


def _device() -> torch.device:
    # not MPS: it has no rrelu kernel
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def _pagerank(adj: sp_sparse.csr_matrix, alpha: float = 0.85, iters: int = 100) -> np.ndarray:
    """networkx.pagerank on an undirected graph (no dangling nodes inside a connected component)."""
    deg = np.asarray(adj.sum(axis=1)).ravel()
    p = adj.T.multiply(1.0 / deg).T.tocsr()  # row-stochastic
    n = adj.shape[0]
    r = np.full(n, 1.0 / n)
    for _ in range(iters):
        r_new = alpha * (p.T @ r) + (1 - alpha) / n
        if np.abs(r_new - r).sum() < n * 1e-6:
            return r_new
        r = r_new
    return r


class GraphConv(nn.Module):
    """W_rel (sum_j w_ji x_j) + W_root x_i. Message edges come as a sparse matrix; the anchor -> new-node
    edges as a dense [new, anchor] weight block, aggregated by one matrix product."""

    def __init__(self, d_in: int, d_out: int):
        super().__init__()
        self.lin_rel = nn.Linear(d_in, d_out)
        self.lin_root = nn.Linear(d_in, d_out, bias=False)

    def forward(self, x: torch.Tensor, msg: torch.Tensor | None, aug: tuple) -> torch.Tensor:
        new, anchors, a_w = aug
        agg = torch.sparse.mm(msg, x) if msg is not None else torch.zeros_like(x)
        agg = agg.index_add(0, new, a_w @ x[anchors])
        return self.lin_rel(agg) + self.lin_root(x)


class VariationalEncoder(nn.Module):
    """The inductive branch of LEAP's VariationalGCNEncoder, wrapped in VGAE.encode."""

    def __init__(self, d_in: int, d_out: int):
        super().__init__()
        self.conv_mu, self.conv_logstd = GraphConv(d_in, d_out), GraphConv(d_in, d_out)
        self.lin_mu, self.lin_std = nn.Linear(d_out, d_out), nn.Linear(d_out, d_out)
        self.mu = self.logstd = None

    def forward(self, x, msg, aug):
        self.mu = self.lin_mu(self.conv_mu(x, msg, aug))
        self.logstd = self.lin_std(self.conv_logstd(x, msg, aug)).clamp(max=MAX_LOGSTD)
        if self.training:
            return self.mu + torch.randn_like(self.logstd) * torch.exp(self.logstd)
        return self.mu

    def kl_loss(self) -> torch.Tensor:
        return -0.5 * torch.mean(torch.sum(1 + 2 * self.logstd - self.mu**2 - self.logstd.exp() ** 2, dim=1))


class Leap(nn.Module):
    def __init__(self, d_in: int, out_dim: int = 128, dropout: float = 0.99):
        super().__init__()
        self.connector = nn.Sequential(nn.Linear(d_in, 128), nn.BatchNorm1d(128))
        self.enc = VariationalEncoder(d_in, out_dim)
        self.dropout = dropout

    def aug_logits(self, x: torch.Tensor, new: torch.Tensor, anchors: torch.Tensor) -> torch.Tensor:
        """[len(new), len(anchors)] logits. BatchNorm statistics over the unique nodes equal those of the
        released code's repeated pair batch, since every node is repeated equally often there."""
        return self.connector(x[new]) @ self.connector(x[anchors]).T

    def _encode(self, x, msg, aug):
        h = F.rrelu(self.enc(x, msg, aug), training=self.training)
        return F.dropout(h, p=self.dropout, training=self.training)

    def forward(self, x, msg, new, anchors, logits):
        aug = (new, anchors, torch.sigmoid(logits))
        return F.rrelu(self._encode(x, msg, aug) + self._encode(x, None, aug), training=self.training)


def train_leap(
    feats: np.ndarray,
    obs_nodes: np.ndarray,
    obs_edges: np.ndarray,
    val_score: Callable[[Callable[[np.ndarray, bool], np.ndarray]], float],
    num_anchors: int = 500,
    dropout: float = 0.99,
    lr: float = 0.01,
    max_epochs: int = 3000,
    eval_every: int = 25,
    patience: int = 20,
    seed: int = 0,
) -> dict:
    """Train LEAP on G_obs; keep the checkpoint and evaluation graph with the best val_score.

    val_score(embed) gets embed(new_nodes, full_graph) -> [n_all, out_dim] embeddings (observed and the given
    new nodes filled in, by global id) and returns validation MRR. Returns the best state and an embed function.
    """
    torch.manual_seed(seed)
    dev = _device()
    n_all = len(feats)
    n_obs = len(obs_nodes)

    adj = sp_sparse.coo_matrix((np.ones(len(obs_edges)), (obs_edges[:, 0], obs_edges[:, 1])), shape=(n_all, n_all))
    adj = ((adj + adj.T) > 0).astype(np.float64).tocsr()
    _, comp = connected_components(adj, directed=False)
    cc = obs_nodes[comp[obs_nodes] == np.argmax(np.bincount(comp[obs_nodes]))]
    pr = _pagerank(adj[cc][:, cc])
    order = cc[np.argsort(-pr, kind="stable")]
    k = min(num_anchors, len(cc) // 2)
    anchors_np, inputs_np = order[:k], order[k : 2 * k]
    dist = shortest_path(adj, method="D", unweighted=True, indices=inputs_np)[:, anchors_np]
    target_weight = 1.0 / (1.0 / (1.0 + np.exp(-dist)))

    src_all = np.concatenate([obs_edges[:, 0], obs_edges[:, 1]])
    dst_all = np.concatenate([obs_edges[:, 1], obs_edges[:, 0]])
    is_input = np.zeros(n_all, dtype=bool)
    is_input[inputs_np] = True
    keep = ~(is_input[src_all] | is_input[dst_all])

    def t(a):
        return torch.tensor(a, dtype=torch.long, device=dev)

    x = torch.tensor(feats, dtype=torch.float32, device=dev)
    def sparse_adj(src, dst):  # row = receiving node
        idx = torch.stack([t(dst), t(src)])
        return torch.sparse_coo_tensor(idx, torch.ones(len(src), device=dev), (n_all, n_all)).coalesce()

    msg = sparse_adj(src_all[keep], dst_all[keep])
    full = sparse_adj(src_all, dst_all)
    pos_u, pos_v = t(obs_edges[:, 0]), t(obs_edges[:, 1])
    obs_t = t(obs_nodes)
    anchors, inputs = t(anchors_np), t(inputs_np)
    tw = torch.tensor(target_weight, dtype=torch.float32, device=dev).reshape(-1)

    model = Leap(feats.shape[1], dropout=dropout).to(dev)
    opt = torch.optim.Adam(model.parameters(), lr=lr)

    def embed(new_nodes: np.ndarray, full_graph: bool) -> np.ndarray:
        model.eval()
        with torch.no_grad():
            new = t(new_nodes)
            z = model(x, full if full_graph else msg, new, anchors, model.aug_logits(x, new, anchors))
        return z.cpu().numpy().astype(np.float64)

    best = {"val": -1.0, "epoch": 0, "full_graph": False, "state": None}
    stale = 0
    for epoch in range(1, max_epochs + 1):
        model.train()
        logits = model.aug_logits(x, inputs, anchors)
        z = model(x, msg, inputs, anchors, logits)
        nu = obs_t[torch.randint(0, n_obs, (len(pos_u),), device=dev)]
        nv = obs_t[torch.randint(0, n_obs, (len(pos_u),), device=dev)]
        pos = -torch.log(torch.sigmoid((z[pos_u] * z[pos_v]).sum(-1)) + EPS).mean()
        neg = -torch.log(1 - torch.sigmoid((z[nu] * z[nv]).sum(-1)) + EPS).mean()
        loss = pos + neg + model.enc.kl_loss() / n_all
        loss = loss + 0.0005 * F.cross_entropy(logits.reshape(-1), tw)
        opt.zero_grad()
        loss.backward()
        opt.step()

        if epoch % eval_every:
            continue
        improved = False
        for fg in (False, True):
            v = val_score(lambda nodes, fg=fg: embed(nodes, fg))
            if v > best["val"]:
                best.update(val=float(v), epoch=epoch, full_graph=fg,
                            state={kk: vv.detach().clone() for kk, vv in model.state_dict().items()})
                improved = True
        stale = 0 if improved else stale + 1
        if stale >= patience:
            break

    model.load_state_dict(best["state"])
    return {"val": best["val"], "epoch": best["epoch"], "full_graph": best["full_graph"], "anchors": int(k),
            "embed": lambda nodes: embed(nodes, best["full_graph"])}
