# Text-to-Edge JEPA

A personal study project that tries the platonic representation idea on a graph.

When a new node joins a graph, it often has text but no edges yet, like a new paper that nothing cites. This project uses Joint-Embedding Predictive Architectures (JEPAs) to predict which existing nodes it will connect to.

Two JEPAs are trained separately on the same graph. One reads each node's text, and the other reads its list of neighbors. A rotation then lines the two up, so a new node's text can be compared with the edges of existing nodes.

The two JEPAs and the rotation follow Balestriero & LeCun ([arXiv:2610.39302](https://arxiv.org/abs/2610.39302)). The negative edges and the small network described below are additions, so this is a JEPA-inspired design rather than a pure JEPA.

## How it works

1. **Split the nodes.** 70% are existing nodes, 15% are for validation and 15% for testing. Validation and test nodes lose all their edges, so they look brand new.
2. **Train the two JEPAs.** Each one learns to give two nodes similar embeddings when they are connected or a short random walk apart. SIGReg keeps the embeddings spread out, and negative edges teach each JEPA to score real pairs above random ones.
3. **Rotate the text onto the edges.** The rotation is fitted on existing nodes, which have both text and edges.
4. **Train a small network.** It starts from a node's rotated text and learns to predict a neighbor's edge embedding. To practice, it treats a random 10% of the existing nodes as new in each epoch.
5. **Mix in text similarity.** The more edges an existing node has, the more its score relies on the model instead of plain text similarity.

## Results

The score is Mean Reciprocal Rank (MRR): each new node ranks all existing nodes, and a true neighbor in 1st place scores 1, in 2nd place 0.5, and in 10th place 0.1. Higher is better. The model is compared with DEAL ([Hao et al., 2020](https://arxiv.org/abs/2007.08053)), a method built for new nodes without edges. "+ text" means mixed with text similarity, as in step 5.

| Graph | Text only | My model | My model + text | DEAL + text |
|---|---|---|---|---|
| Cora | 0.223 | 0.169 | 0.262 | **0.266** |
| CiteSeer | 0.273 | 0.155 | 0.303 | **0.314** |
| PubMed | 0.096 | 0.101 | 0.128 | **0.158** |
| WikiCS | 0.083 | 0.338 | **0.344** | 0.254 |
| BookHis | 0.077 | 0.091 | 0.114 | **0.124** |

The model beats DEAL on WikiCS, on all 10 splits, and trails it on the other four graphs, though Cora is close.

What each part added, all mixed with text:

| Graph | Plain JEPA (text only) | Two JEPAs + rotation | + small network | + negative edges |
|---|---|---|---|---|
| Cora | 0.253 | 0.249 | 0.257 | 0.262 |
| CiteSeer | 0.288 | 0.292 | 0.302 | 0.303 |
| PubMed | 0.129 | 0.111 | 0.117 | 0.128 |
| WikiCS | 0.241 | 0.267 | 0.310 | 0.344 |
| BookHis | 0.090 | 0.090 | 0.095 | 0.114 |

**Do the two JEPAs learn the same thing?** Only partly. After the rotation, a node's text embedding is closest to its own edge embedding 13% to 25% of the time, depending on the graph. Random guessing would get about 0.1%.

### Keep in mind

- All scores are averages over 10 random splits, each tested on up to 3,000 held-out edges.
- DEAL is my own reimplementation. Its learning rate and epochs were chosen with a mix of its text side and edge side, while the table uses the edge side alone. That may understate DEAL a little on Cora, CiteSeer and PubMed.
- The saved scores come from an earlier version of this code. Rerunning split 0 of Cora, WikiCS and PubMed matched the model's saved MRR to within 0.0002. DEAL came out slightly higher: 0.271 instead of 0.270 on Cora, and 0.256 instead of 0.252 on WikiCS.

## Run it

You need [uv](https://docs.astral.sh/uv/) and, for training, a GPU.

```bash
uv sync
uv run python scripts/summarize.py             # print the tables from the saved scores
uv run pytest                                  # quick checks, no training
uv run python scripts/run.py cora 0 platonic   # train and test on Cora, split 0 (downloads the data)
```

The last command takes a graph (`cora`, `citeseer`, `pubmed`, `wikics` or `bookhis`), a split (0 to 9 in the results) and a method:

| Method | What it trains |
|---|---|
| `platonic` | The full model; also reports the score before the small network |
| `platonic-no-negatives` | The same without negative edges |
| `plain` | An earlier JEPA that only reads text |
| `deal` | DEAL |

[`scripts/modal_run.py`](scripts/modal_run.py) runs many of these at once on [Modal](https://modal.com), which needs its own install and account.

## Where things are

| File | What it does |
|---|---|
| [`pgj/methods.py`](pgj/methods.py) | Start here: puts the steps together and picks settings on validation edges |
| [`pgj/data.py`](pgj/data.py) | Loads the graphs and splits the nodes |
| [`pgj/jepa.py`](pgj/jepa.py) | The two JEPAs, SIGReg and negative edges |
| [`pgj/align.py`](pgj/align.py) | The rotation |
| [`pgj/predictor.py`](pgj/predictor.py) | The small network |
| [`pgj/evaluate.py`](pgj/evaluate.py) | Text mixing and MRR |
| [`pgj/deal.py`](pgj/deal.py) | DEAL |
| [`pgj/training.py`](pgj/training.py) | The training loop shared by the JEPAs and the small network |
| [`results/`](results) | Saved scores for every split |

The graphs and their SBERT text embeddings come from [Graph-COM/Text-Attributed-Graphs](https://huggingface.co/datasets/Graph-COM/Text-Attributed-Graphs).
