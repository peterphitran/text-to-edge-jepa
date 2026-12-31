# Platonic Graph JEPA

A personal study project: can Joint-Embedding Predictive Architectures (JEPAs) predict the edges of a new node that has text but no edges yet?

Two JEPAs are trained separately on the same graph. One only reads each node's text, the other only reads its list of neighbors. A rotation then lines the two up, so a new node's text can be compared with the edges of existing nodes. The idea comes from Balestriero & LeCun ([arXiv:2610.39302](https://arxiv.org/abs/2610.39302)); the negative edges and the small network are additions.

## How it works

| Step | Code |
|---|---|
| 1. Split the nodes: 70% existing, 15% validation, 15% test. Validation and test nodes lose all their edges. | [`pgj/data.py`](pgj/data.py) |
| 2. Train the text JEPA and the edge JEPA, each with SIGReg and negative edges. | [`pgj/jepa.py`](pgj/jepa.py) |
| 3. Rotate the text embeddings onto the edge embeddings, using existing nodes. | [`pgj/align.py`](pgj/align.py) |
| 4. Train a small network that starts from a node's rotated text and predicts a neighbor's edge embedding. | [`pgj/predictor.py`](pgj/predictor.py) |
| 5. Mix the score with plain text similarity and rank all existing nodes. | [`pgj/evaluate.py`](pgj/evaluate.py) |

[`pgj/deal.py`](pgj/deal.py) is a reimplementation of DEAL ([Hao et al., 2020](https://arxiv.org/abs/2007.08053)), the method it is compared with. [`pgj/methods.py`](pgj/methods.py) puts the steps together and chooses every setting on validation edges. [`pgj/training.py`](pgj/training.py) is the training loop they share.

## Results

Test MRR (higher is better), averaged over 10 random splits. "+ text" means mixed with text similarity.

| Graph | Text only | My model | My model + text | DEAL + text |
|---|---|---|---|---|
| Cora | 0.223 | 0.169 | 0.262 | 0.266 |
| CiteSeer | 0.273 | 0.155 | 0.303 | 0.314 |
| PubMed | 0.096 | 0.101 | 0.128 | 0.158 |
| WikiCS | 0.083 | 0.338 | 0.344 | 0.254 |
| BookHis | 0.077 | 0.091 | 0.114 | 0.124 |

Each split is tested on up to 3,000 held-out edges. DEAL's learning rate and epochs were chosen with its own score, a mix of its text side and edge side, while the table uses the edge side alone. That may understate DEAL a little on Cora, CiteSeer and PubMed.

The model beats DEAL on WikiCS and trails it on the other four graphs. `uv run python scripts/summarize.py` prints this table and the others from the per-split scores in [`results/`](results).

## Run it

```bash
uv sync
uv run python scripts/run.py cora 0 platonic # one graph, one split, one method; downloads the data
uv run python scripts/summarize.py           # tables from the saved scores
uv run pytest                                # quick checks, no training
```

Use a GPU. [`scripts/modal_run.py`](scripts/modal_run.py) runs the same thing on [Modal](https://modal.com), which needs its own install and account.

The scores in `results/` were produced by an earlier version of this code. Rerunning split 0 of Cora, WikiCS and PubMed with this version matched the saved MRR of the full model to within 0.0002. DEAL came out slightly higher: 0.271 instead of 0.270 on Cora, and 0.256 instead of 0.252 on WikiCS. Small differences between GPU runs are normal.

The graphs and SBERT embeddings come from [Graph-COM/Text-Attributed-Graphs](https://huggingface.co/datasets/Graph-COM/Text-Attributed-Graphs).
