# Platonic Graph JEPA

A personal study project: can Joint-Embedding Predictive Architectures (JEPAs) predict the edges of a new node that has text but no edges yet?

Two JEPAs are trained separately on the same graph. One only reads each node's text, the other only reads its list of neighbors. A rotation then lines the two up, so a new node's text can be compared with the edges of existing nodes. The idea comes from Balestriero & LeCun ([arXiv:2610.39302](https://arxiv.org/abs/2610.39302)); the negative edges and the small network are additions.

## How it works

| Step | Code |
|---|---|
| 1. Split the nodes: 70% existing, 15% validation, 15% test. Validation and test nodes lose all their edges. | [`pgj/data.py`](pgj/data.py) |
| 2. Train the text JEPA and the edge JEPA, each with SIGReg and negative edges. | [`pgj/jepa.py`](pgj/jepa.py) |
| 3. Rotate the text embeddings onto the edge embeddings, using existing nodes. | [`pgj/jepa.py`](pgj/jepa.py) |
| 4. Train a small network that starts from a node's rotated text and predicts a neighbor's edge embedding. | [`pgj/predictor.py`](pgj/predictor.py) |
| 5. Mix the score with plain text similarity and rank all existing nodes. | [`pgj/evaluate.py`](pgj/evaluate.py) |

[`pgj/deal.py`](pgj/deal.py) is a reimplementation of DEAL ([Hao et al., 2020](https://arxiv.org/abs/2007.08053)), the method it is compared with. [`scripts/run.py`](scripts/run.py) puts the steps together and chooses every setting on validation edges.

## Results

Test MRR (higher is better), averaged over 10 random splits. "+ text" means mixed with text similarity.

| Graph | Text only | My model | My model + text | DEAL + text |
|---|---|---|---|---|
| Cora | 0.223 | 0.169 | 0.262 | 0.266 |
| CiteSeer | 0.273 | 0.155 | 0.303 | 0.314 |
| PubMed | 0.096 | 0.101 | 0.128 | 0.158 |
| WikiCS | 0.083 | 0.338 | 0.344 | 0.254 |
| BookHis | 0.077 | 0.091 | 0.114 | 0.124 |

The model beats DEAL on WikiCS and trails it on the other four graphs. `python scripts/summarize.py` prints this table and the others from the per-split scores in [`results/`](results).

## Run it

```bash
uv sync
uv run python scripts/run.py cora 0 ours     # one graph, one split, one method; downloads the data
uv run python scripts/summarize.py           # tables from the saved scores
```

Use a GPU. [`scripts/modal_run.py`](scripts/modal_run.py) runs the same thing on [Modal](https://modal.com), which needs its own install and account.

The scores in `results/` were produced by an earlier version of this code. Rerunning split 0 of Cora, WikiCS and PubMed with this version matched the saved MRR of the full model to within 0.0002. DEAL on Cora came out at 0.271 instead of 0.270. Small differences between GPU runs are normal.

The graphs and SBERT embeddings come from [Graph-COM/Text-Attributed-Graphs](https://huggingface.co/datasets/Graph-COM/Text-Attributed-Graphs).
