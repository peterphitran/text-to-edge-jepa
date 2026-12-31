"""Fast checks on tiny made-up graphs. Nothing is trained and nothing is downloaded."""

import numpy as np
import pytest
import torch

from pgj.align import agreement, fit_rotation, line_up
from pgj.common import DEVICE
from pgj.data import make_split, sample_negatives
from pgj.evaluate import Evaluator, mix, reciprocal_rank
from pgj.jepa import EdgeLookup, random_walk_pairs, sigreg

NODES = 400


@pytest.fixture
def edges() -> np.ndarray:
    pairs = np.sort(np.random.default_rng(0).integers(0, NODES, size=(3000, 2)), axis=1)
    return np.unique(pairs[pairs[:, 0] != pairs[:, 1]], axis=0)


@pytest.fixture
def split(edges):
    return make_split(NODES, edges, seed=0)


def test_new_nodes_have_no_visible_edges(split):
    new = np.setdiff1d(np.arange(NODES), split.obs)
    assert len(split.obs) == 280
    assert not np.isin(split.edges, new).any()
    assert split.deg[new].sum() == 0
    for held_out in (split.val, split.test):
        assert np.isin(held_out[:, 0], split.obs).all() and np.isin(held_out[:, 1], new).all()
    assert not set(split.val[:, 1]) & set(split.test[:, 1])


def test_dropping_edges_only_changes_visible_edges(edges, split):
    thin = make_split(NODES, edges, seed=0, keep_edges=0.25)
    assert len(thin.edges) == round(0.25 * len(split.edges))
    assert np.array_equal(thin.test, split.test) and np.array_equal(thin.val, split.val)


def test_negatives_are_existing_and_not_connected(split):
    for v, row in zip(split.val[:20, 1], sample_negatives(split.val[:20], split, 50, seed=0), strict=True):
        assert len(set(row)) == 50 and np.isin(row, split.obs).all() and not set(row) & split.neighbors[v]


def test_edge_lookup_matches_the_adjacency_matrix(split):
    everyone = torch.arange(len(split.obs), device=DEVICE)
    found = EdgeLookup(split.adjacency).connected(everyone, everyone).cpu().numpy()
    assert np.array_equal(found, split.adjacency.toarray() > 0)


def test_random_walks_start_and_end_at_nodes_with_edges(split):
    u, v = random_walk_pairs(split.adjacency, 1000, np.random.default_rng(0))
    assert np.isin(u, split.connected).all() and np.isin(v, split.connected).all()


def test_reciprocal_rank_counts_a_tie_as_half_a_place():
    ranks = reciprocal_rank(torch.tensor([3.0, 1.0, 2.0]), torch.tensor([[1.0, 2.0], [2.0, 3.0], [2.0, 1.0]]))
    assert ranks.tolist() == pytest.approx([1, 1 / 3, 1 / 1.5])


def test_nodes_without_edges_are_scored_by_text_alone():
    assert mix(torch.tensor([5.0, 5.0]), torch.tensor([1.0, 1.0]), torch.tensor([0.0, 3.0]), tau=3.0).tolist() == [
        1.0,
        3.0,
    ]


def test_sigreg_punishes_collapse():
    torch.manual_seed(0)
    assert sigreg(torch.zeros(1000, 128)) > 100 * sigreg(torch.randn(1000, 128))


def test_rotation_is_recovered(split):
    rng = np.random.default_rng(0)
    turn = np.linalg.qr(rng.normal(size=(128, 128)))[0]
    text = rng.normal(size=(NODES, 128))
    assert np.allclose(fit_rotation(text, text @ turn), turn)
    aligned = line_up(text, (text @ turn)[split.obs], split)
    nodes = split.obs[split.connected]
    assert np.allclose(aligned.text[nodes], aligned.edge[nodes])
    assert agreement(text, text @ turn, seed=0) == 1.0


def test_perfect_embeddings_get_a_perfect_score(edges):
    """Every new node has one neighbor and the same vector as that neighbor."""
    split = make_split(NODES, edges, seed=0)
    new = np.setdiff1d(np.arange(NODES), split.obs)
    partner = dict(zip(new, split.obs, strict=False))
    split.neighbors = [{partner[i]} if i in partner else set() for i in range(NODES)]
    pairs = np.array([(partner[v], v) for v in new])
    split.val, split.test = pairs[:30], pairs[30:]
    vectors = np.eye(NODES)
    vectors[new] = vectors[pairs[:, 0]]
    ev = Evaluator(vectors.astype(np.float32), split, seed=0)
    assert ev.val_mrr(vectors, vectors) == 1.0
    assert ev.test_mrr(vectors, vectors)["alone"] == 1.0


def test_broken_scores_are_an_error_instead_of_a_perfect_rank():
    fine, broken = torch.tensor([1.0]), torch.tensor([float("nan")])
    with pytest.raises(ValueError, match="not finite"):
        reciprocal_rank(broken, fine[None])
    with pytest.raises(ValueError, match="not finite"):
        reciprocal_rank(fine, broken[None])
    assert reciprocal_rank(fine, torch.tensor([[-torch.inf]])).item() == 1.0  # how known neighbors are left out


@pytest.mark.parametrize("share", [0.0, -0.5, 40, float("nan")])
def test_impossible_shares_of_edges_are_an_error(edges, share):
    with pytest.raises(ValueError, match="keep_edges"):
        make_split(NODES, edges, seed=0, keep_edges=share)
