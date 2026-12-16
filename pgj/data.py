"""Dataset loading and strict cold-start inductive splits for Text-Attributed Graphs."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch
from huggingface_hub import hf_hub_download


HF_REPO = "Graph-COM/Text-Attributed-Graphs"


@dataclass
class ColdStartSplit:
    num_nodes: int
    obs_nodes: np.ndarray          # sorted node IDs in V_obs
    val_nodes: np.ndarray          # sorted node IDs in V_val (0 edges observed)
    test_nodes: np.ndarray         # sorted node IDs in V_test (0 edges observed)
    obs_edges: np.ndarray          # [E_obs, 2] undirected edges in original node IDs
    val_new_old: np.ndarray        # [E, 2] columns: (u_obs, v_val)
    val_new_new: np.ndarray        # [E, 2] undirected edges in V_val
    test_new_old: np.ndarray       # [E, 2] columns: (u_obs, v_test)
    test_new_new: np.ndarray       # [E, 2] undirected edges in V_test
    all_adj: list[set[int]]        # full ground-truth neighbor sets for strict negative filtering
    obs_deg: np.ndarray            # degree of each node inside G_obs


def load_tag_dataset(
    name: str,
    text_encoder: str = "sbert",
    data_dir: str | Path = "data/raw",
) -> tuple[int, np.ndarray, np.ndarray, np.ndarray | None]:
    """Load a Text-Attributed Graph from Graph-COM/Text-Attributed-Graphs.

    Returns:
        num_nodes: int
        undirected_edges: np.ndarray of shape [E, 2] with u < v, no self-loops
        text_emb: np.ndarray of shape [N, d] float32
        labels: optional np.ndarray of shape [N]
    """
    data_dir = Path(data_dir)
    proc_path = hf_hub_download(
        HF_REPO,
        filename=f"{name}/processed_data.pt",
        repo_type="dataset",
        local_dir=str(data_dir),
    )
    emb_path = hf_hub_download(
        HF_REPO,
        filename=f"{name}/{text_encoder}_x.pt",
        repo_type="dataset",
        local_dir=str(data_dir),
    )

    data = torch.load(proc_path, weights_only=False)
    emb = torch.load(emb_path, weights_only=False)
    if isinstance(emb, torch.Tensor):
        text_emb = emb.detach().cpu().float().numpy()
    else:
        text_emb = np.asarray(emb, dtype=np.float32)

    num_nodes = int(data.num_nodes)
    ei = data.edge_index.detach().cpu().numpy()
    u = np.minimum(ei[0], ei[1])
    v = np.maximum(ei[0], ei[1])
    mask = u != v
    pairs = np.stack([u[mask], v[mask]], axis=1)
    pairs = np.unique(pairs, axis=0)

    labels = None
    if hasattr(data, "y") and data.y is not None:
        labels = data.y.detach().cpu().numpy().reshape(-1)

    return num_nodes, pairs, text_emb, labels


def make_cold_start_split(
    num_nodes: int,
    undirected_edges: np.ndarray,
    obs_frac: float = 0.70,
    val_frac: float = 0.15,
    seed: int = 0,
) -> ColdStartSplit:
    """Create a strict zero-leakage cold-start node split.

    Validation and test nodes have zero edges in G_obs.
    """
    rng = np.random.default_rng(seed)
    perm = rng.permutation(num_nodes)
    n_obs = int(round(num_nodes * obs_frac))
    n_val = int(round(num_nodes * val_frac))

    obs_nodes = np.sort(perm[:n_obs])
    val_nodes = np.sort(perm[n_obs : n_obs + n_val])
    test_nodes = np.sort(perm[n_obs + n_val :])

    role = np.full(num_nodes, 2, dtype=np.int8)  # 0=obs, 1=val, 2=test
    role[obs_nodes] = 0
    role[val_nodes] = 1

    u = undirected_edges[:, 0]
    v = undirected_edges[:, 1]
    ru = role[u]
    rv = role[v]

    obs_mask = (ru == 0) & (rv == 0)
    obs_edges = undirected_edges[obs_mask]

    def _new_old(target_role: int) -> np.ndarray:
        m1 = (ru == 0) & (rv == target_role)
        m2 = (ru == target_role) & (rv == 0)
        e1 = np.stack([u[m1], v[m1]], axis=1)
        e2 = np.stack([v[m2], u[m2]], axis=1)
        if len(e1) == 0 and len(e2) == 0:
            return np.zeros((0, 2), dtype=np.int64)
        return np.concatenate([e1, e2], axis=0)

    val_new_old = _new_old(1)
    test_new_old = _new_old(2)
    val_new_new = undirected_edges[(ru == 1) & (rv == 1)]
    test_new_new = undirected_edges[(ru == 2) & (rv == 2)]

    all_adj: list[set[int]] = [set() for _ in range(num_nodes)]
    for a, b in undirected_edges:
        ia, ib = int(a), int(b)
        all_adj[ia].add(ib)
        all_adj[ib].add(ia)

    obs_deg = np.zeros(num_nodes, dtype=np.int64)
    np.add.at(obs_deg, obs_edges[:, 0], 1)
    np.add.at(obs_deg, obs_edges[:, 1], 1)

    return ColdStartSplit(
        num_nodes=num_nodes,
        obs_nodes=obs_nodes,
        val_nodes=val_nodes,
        test_nodes=test_nodes,
        obs_edges=obs_edges,
        val_new_old=val_new_old,
        val_new_new=val_new_new,
        test_new_old=test_new_old,
        test_new_new=test_new_new,
        all_adj=all_adj,
        obs_deg=obs_deg,
    )


def sample_eval_negatives(
    pos_edges: np.ndarray,
    candidate_pool: np.ndarray,
    all_adj: list[set[int]],
    query_col: int,
    target_col: int,
    num_neg: int = 500,
    seed: int = 42,
) -> np.ndarray:
    """Sample strict negative target nodes per positive edge.

    For each edge, query = pos_edges[i, query_col] and true target = pos_edges[i, target_col].
    Returns array of shape [len(pos_edges), k_neg] with k_neg <= num_neg.
    """
    rng = np.random.default_rng(seed)
    pool = np.asarray(candidate_pool, dtype=np.int64)
    n_pos = len(pos_edges)
    if n_pos == 0:
        return np.zeros((0, 0), dtype=np.int64)

    max_possible = max(1, len(pool) - 1)
    k_neg = min(num_neg, max_possible)
    negs = np.empty((n_pos, k_neg), dtype=np.int64)

    for i in range(n_pos):
        q = int(pos_edges[i, query_col])
        forbidden = all_adj[q]
        chosen: set[int] = set()
        # O(k_neg) fast rejection sampling using rng.integers
        attempts = 0
        while len(chosen) < k_neg and attempts < 20:
            need = k_neg - len(chosen)
            draw_idx = rng.integers(0, len(pool), size=need * 2 + 16)
            for node in pool[draw_idx]:
                ni = int(node)
                if ni != q and ni not in forbidden and ni not in chosen:
                    chosen.add(ni)
                    if len(chosen) == k_neg:
                        break
            attempts += 1
        if len(chosen) < k_neg:
            valid = [int(n) for n in pool if int(n) != q and int(n) not in forbidden and int(n) not in chosen]
            need = k_neg - len(chosen)
            if len(valid) > 0:
                extra = rng.choice(valid, size=need, replace=len(valid) < need)
            else:
                # Pool has fewer non-neighbors than k_neg; sample remaining from already-chosen valid negatives
                extra = rng.choice(list(chosen), size=need, replace=True)
            negs[i] = np.array(list(chosen) + [int(x) for x in extra], dtype=np.int64)
        else:
            negs[i] = np.fromiter(chosen, dtype=np.int64, count=k_neg)

    return negs


def sample_hard_eval_negatives(
    pos_edges: np.ndarray,
    candidate_pool: np.ndarray,
    all_adj: list[set[int]],
    text_emb: np.ndarray,
    query_col: int,
    num_neg: int = 500,
    chunk: int = 256,
) -> np.ndarray:
    """HeaRT-style hard semantic negatives: top-K highest text-cosine non-neighbors per edge.

    Strictly filters out all true neighbors in all_adj[q] and self-loops so every negative is
    a verified non-edge that is maximally confusing under raw text similarity alone.
    """
    pool = np.asarray(candidate_pool, dtype=np.int64)
    n_pos = len(pos_edges)
    if n_pos == 0:
        return np.zeros((0, 0), dtype=np.int64)

    k_neg = min(num_neg, max(1, len(pool) - 1))
    t = np.asarray(text_emb, dtype=np.float32)
    t = t / (np.linalg.norm(t, axis=1, keepdims=True) + 1e-12)
    t_pool = t[pool]  # [M, d]
    pool_pos = {int(n): idx for idx, n in enumerate(pool)}

    negs = np.empty((n_pos, k_neg), dtype=np.int64)
    for start in range(0, n_pos, chunk):
        end = min(n_pos, start + chunk)
        q_ids = pos_edges[start:end, query_col]
        sims = t[q_ids] @ t_pool.T  # [B, M]
        for bi, q in enumerate(q_ids):
            qi = int(q)
            row = sims[bi]
            if qi in pool_pos:
                row[pool_pos[qi]] = -np.inf
            for nb in all_adj[qi]:
                pidx = pool_pos.get(nb)
                if pidx is not None:
                    row[pidx] = -np.inf
            top_local = np.argpartition(-row, kth=k_neg - 1)[:k_neg]
            # Sort descending for deterministic evaluation
            top_local = top_local[np.argsort(-row[top_local])]
            negs[start + bi] = pool[top_local]

    return negs

