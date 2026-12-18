---
title: "Aligning Graph Topology and Text Through One Orthogonal Projection"
date: "2026-12-17"
excerpt: "Message-passing graph neural networks degrade when new nodes arrive with zero edges. A pure-topology Joint-Embedding Predictive Architecture and a frozen text encoder align through one closed-form Stiefel map, outperforming text cosine and supervised link predictors across five text-attributed graphs and four heterophilic networks."
---

**Full Paper:** [Read on Zenodo (DOI: 10.5281/zenodo.25229679)](https://doi.org/10.5281/zenodo.25229679)

**Contents:**
[Why cold start fails](#why-cold-start-fails) | [Decoupled good views](#decoupled-good-views) | [An alignment law](#an-alignment-law) | [Five graph benchmarks](#five-graph-benchmarks) | [Matched-capacity view control](#matched-capacity-view-control) | [Beyond homophily](#beyond-homophily) | [Few-shot anchors and transfer](#few-shot-anchors-and-transfer) | [Where alignment fails](#where-alignment-fails) | [Discussion and outlook](#discussion-and-outlook)

---

## Why cold start fails

When a new paper enters a citation network or a new article goes live on Wikipedia, its text is available immediately, yet it has zero observed edges. Standard graph link predictors rely on local neighborhoods to score candidate connections. Message-passing networks such as GraphSAGE aggregate neighbor features, and pairwise architectures such as SEAL and BUDDY count common neighbors or sketch surrounding subgraphs. When a query node has degree zero, those aggregations vanish. Under a strict zero-edge holdout on WikiCS, a 2-layer GraphSAGE drops to 0.110 Mean Reciprocal Rank (MRR), less than half the 0.233 MRR of raw cosine similarity over frozen SBERT text embeddings.

Falling back to raw text similarity avoids degree-zero collapse, yet it creates a complementary weakness. Two documents can sit in the same multi-hop relational community while using different terminology, or share surface phrasing while belonging to unrelated regions of the graph. Text alone ignores the multi-hop topology already recorded in the observed network, and supervised link predictors trained on text with negative edge sampling inherit degree bias and false negatives under the open-world assumption.

We study a decoupled alternative grounded in the Platonic Representation Hypothesis for Joint-Embedding Predictive Architectures (JEPAs), introduced theoretically by Balestriero and LeCun (2026b). An attributed homogeneous graph exposes two separate modalities observing one latent relational world: pure graph topology and node text. Rather than training a joint message-passing network with negative edge sampling, we train a topology-only structural JEPA on distinct linked node pairs and align it to a frozen text encoder through one closed-form orthogonal projection.

Our experiments support four core findings. First, unsupervised cross-modal alignment between pure topology and frozen text predicts zero-edge cold-start MRR with Pearson r = 0.926 across 60 configurations. Second, matching the structural anti-collapse marginal to the uniform node distribution (`uniform_reg`) and replacing unregularized Procrustes with closed-form Generalized Cross-Validation (GCV) Ridge-Polar Stiefel alignment improves cold-start MRR across all 16 tested Graph-COM dataset-and-encoder pairs on five Text-Attributed Graphs (TAGs), reaching 0.564 MRR on WikiCS, 0.521 on CiteSeer, 0.511 on 41.6k-node BookHis, and 0.496 on PubMed. Third, equipping the whitened JEPA with a symmetric learned linear predictor extends alignment to heterophilic graphs where connected nodes play distinct roles, reaching 0.304 MRR on Wisconsin and 0.322 on Texas. Fourth, controlled failure cases on visual-scene embeddings and sequential word graphs confirm the exact view-kernel mismatch boundary predicted by theory.

## Decoupled good views

Most graph self-supervised learning methods, including BGRL, GraphMAE, and MaskGAE, form positive training pairs by applying random edge drop and feature masking twice to the same node. Under our latent-position graphon analysis (Theorem 2b), same-node corruptions act as bad views: both views inherit the same local degree quirks and feature noise. Whenever a corruption retains local nuisance more strongly than the k-th latent community eigenvalue of the graph, a whitened encoder allocates top embedding dimensions to local nuisance instead of global relational structure, creating an irreducible alignment error floor against text representations that do not share that structural noise.

Platonic Graph Alignment replaces same-node corruptions with good structural views in three decoupled, negative-free stages:

1. **Topology-only structural JEPA:** Sample positive pairs (u, v) of distinct observed nodes using geometric Personalized PageRank (PPR) random walks over the observed graph, with zero access to node text and zero negative edges. We evaluate both an exact analytical oracle (`Spectral-PPR`, using top-k eigenvectors of the degree-regularized adjacency matrix) and a linear-time stochastic encoder (`SIGReg-JEPA`) trained with batch-scaled Epps-Pulley characteristic-function regularization (`SIGReg`) pushing embeddings toward an isotropic Gaussian. Because random walks visit high-degree hubs more often than low-degree nodes, evaluating `SIGReg` on walk batches creates a marginal mismatch against the uniform node distribution aligned in Stage 2. Evaluating `SIGReg` on a uniformly sampled batch of non-isolated observed nodes (`uniform_reg=True`) resolves this mismatch directly while keeping PPR pairs for the invariance loss.
2. **Closed-form GCV-Ridge-Polar Stiefel alignment:** Standard rectangular Stiefel Procrustes ignores the covariance geometry of frozen text embeddings: it underperforms on anisotropic bag-of-FastText features unless whitening is toggled manually, and overfits when feature dimension exceeds anchor count (such as 1,703-dimensional bag-of-words features on WebKB graphs with roughly 130 observed anchors). Hard Principal Component Analysis (PCA) truncation is also suboptimal because it discards low-variance role keywords. Instead, we solve ridge regression across all text dimensions on the paired anchor nodes, choose the ridge penalty automatically in closed form via Generalized Cross-Validation on anchors alone (zero validation or test leakage), and project the solution onto the Stiefel manifold through its polar Singular Value Decomposition (SVD) factor Q (satisfying Q Q^T = I_k). Dominant anisotropic directions are automatically whitened while noisy trailing dimensions shrink smoothly toward zero, removing manual whitening toggles across every benchmark.
3. **Bayesian degree-adaptive score fusion:** When a new zero-edge node v arrives, we project its centered text into structural space and score candidate edges against observed nodes u. On dense graphs such as WikiCS (mean observed degree 25.1), pure aligned structural scoring beats raw text cosine and supervised link MLPs by a wide margin. On sparse citation graphs where 8% to 20% of observed nodes are isolated in the training split, score-level Bayesian fusion combines standardized structural scores with full-dimensional text cosine using observed degree d_u as structural precision, w(d_u) = d_u / (d_u + tau_0), with calibration moments estimated on random observed pairs and tau_0 chosen strictly on validation cold-start nodes.

## An alignment law

Theorems 1 and 2a imply that cross-modal subspace misalignment bounds cold-start link prediction error relative to an oracle that already knows the unseen node's edges. If topology and text truly share an orthogonal latent basis up to view-kernel mismatch, then an unsupervised measure of geometric agreement computed on unlabeled observed nodes should predict cold-start link accuracy before any test edges are evaluated.

Across 60 combinations of dataset, text encoder, and structural encoder spanning five Text-Attributed Graphs (Cora, CiteSeer, PubMed, WikiCS, and BookHis), unsupervised Mutual-10NN alignment between pure topology and frozen text predicts pure zero-edge cold-start MRR with Pearson r = 0.926 (Spearman rho = 0.846, p = 3.3e-26). Within individual graphs, the linear correlation ranges from r = 0.942 on BookHis to r = 0.991 on PubMed. This gives practitioners a label-free, edge-free diagnostic for selecting text encoders and structural views prior to deployment.

## Five graph benchmarks

We evaluate strict zero-edge cold-start link prediction across all five Text-Attributed Graphs using 70% / 15% / 15% node splits over three random seeds. All edges incident to validation or test nodes are removed before structural encoding, alignment, and calibration, and each positive cold-start test edge is ranked against 500 strictly filtered non-neighbor candidates.

Combining uniform-node `SIGReg` with closed-form GCV-Ridge-Polar Stiefel alignment (PGJ v2) improves both pure and Bayesian cold-start MRR over the original unwhitened, degree-weighted pipeline (PGJ v1) on all 16 tested Graph-COM dataset-and-encoder configurations across both `SIGReg-JEPA` and `Spectral-PPR` (64/64 monotonic improvements), with zero manual whitening switches. The largest pure-alignment gains occur on the largest benchmarks (19.7k-node PubMed and 41.6k-node BookHis) and on high-dimensional language model embeddings (LLM2Vec and OpenAI emb-3).

| Dataset | Text Encoder | Text-Cosine | SIGReg v1 (Pure / Bayes) | SIGReg v2 (Pure / Bayes) | Spectral-PPR v2 (Pure / Bayes) |
| :--- | :--- | ---: | ---: | ---: | ---: |
| WikiCS | LLM2Vec | 0.319 | 0.450 / 0.515 | 0.495 / 0.521 | **0.505 / 0.564** |
| WikiCS | OpenAI emb-3 | 0.326 | 0.444 / 0.489 | 0.497 / 0.529 | **0.498 / 0.545** |
| WikiCS | RoBERTa | 0.254 | 0.387 / 0.434 | **0.451** / 0.469 | 0.446 / **0.491** |
| WikiCS | SBERT | 0.233 | 0.364 / 0.419 | **0.432** / 0.458 | 0.412 / **0.466** |
| Cora | OpenAI emb-3 | 0.365 | 0.314 / 0.427 | **0.353 / 0.443** | 0.295 / 0.434 |
| Cora | RoBERTa | 0.344 | 0.277 / 0.403 | **0.317 / 0.416** | 0.272 / **0.416** |
| Cora | SBERT | 0.341 | 0.264 / 0.395 | **0.284** / 0.401 | 0.255 / **0.402** |
| CiteSeer | OpenAI emb-3 | 0.461 | 0.328 / 0.506 | **0.369 / 0.521** | 0.307 / 0.512 |
| CiteSeer | RoBERTa | 0.444 | 0.314 / 0.486 | **0.354 / 0.496** | 0.301 / **0.496** |
| CiteSeer | SBERT | 0.438 | 0.297 / 0.472 | **0.322 / 0.486** | 0.289 / 0.483 |
| CiteSeer | LLM2Vec | 0.413 | 0.306 / 0.467 | **0.379 / 0.485** | 0.312 / 0.484 |
| PubMed | LLM2Vec | 0.314 | 0.261 / 0.423 | **0.402** / 0.460 | 0.350 / **0.476** |
| PubMed | RoBERTa | 0.377 | 0.292 / 0.472 | **0.391** / 0.489 | 0.338 / **0.496** |
| PubMed | SBERT | 0.382 | 0.284 / 0.459 | **0.362** / 0.472 | 0.313 / **0.477** |
| BookHis | RoBERTa | 0.369 | 0.320 / 0.424 | **0.401 / 0.511** | 0.397 / 0.503 |
| BookHis | SBERT | 0.314 | 0.284 / 0.382 | **0.361 / 0.461** | 0.352 / 0.450 |

On PubMed and BookHis, stochastic `SIGReg v2` gains +0.077 to +0.141 Pure MRR over v1 (+27% to +54% relative) and surpasses the analytical `Spectral-PPR v2` oracle in Pure MRR on all five configurations. On 41.6k-node BookHis, `SIGReg v2` also surpasses `Spectral-PPR v2` in Bayes MRR on both RoBERTa (0.511 versus 0.503, Hits@10 rising from 0.645 in v1 to 0.783) and SBERT (0.461 versus 0.450, Hits@10 rising from 0.606 to 0.739). On WikiCS with LLM2Vec, `Spectral-PPR v2` reaches 0.564 Bayes MRR (0.962 ROC-AUC), improving +0.022 over v1 and +0.245 over text cosine (0.319). Scaling the Epps-Pulley loss by batch size B and exploiting even integrand symmetry on [-5, 5] keeps stochastic training both full-rank and over twice as fast without numerical approximation.

![Unified five-dataset TAG and heterophilic WebKB cold-start MRR summary comparing PGJ v1 and PGJ v2](../outputs/figures/pgj_v2_full_summary.svg)
*Figure 1. Summary of PGJ v2 cold-start link prediction gains. (a) Bayes MRR across all five Text-Attributed Graphs using the strongest text encoder per graph (3 seeds, error bars show +/- 1 standard deviation). (b) Pure Q cold-start MRR shift from SIGReg v1 to SIGReg v2 across all 16 tested Graph-COM configurations, showing monotonic gains on every row. (c) Five-seed cold-start MRR on heterophilic WebKB networks.*

## Matched-capacity view control

A careful reader may ask whether the gap between `SIGReg-JEPA` and the anonymous-feature `BadView-SSL` baseline (2.3x to 12.6x in pure MRR) comes purely from view design or partly from encoder capacity, because `SIGReg-JEPA` optimizes a free embedding vector per node while `BadView-SSL` applies a 2-layer GCN to 7 anonymous local statistics (log-degree and 6-step random-walk return probabilities).

To separate encoder capacity from view design, we run a step-matched 2x2+1 factorial (480 gradient steps per cell, identical SIGReg loss) on Cora and WikiCS with SBERT text embeddings:

| Architecture and View (480 Steps, Pure Q) | Cora SBERT (MRR / AUC) | WikiCS SBERT (MRR / AUC) |
| :--- | ---: | ---: |
| AnonGCN + BadView (original BadView-SSL) | 0.032 / 0.652 | 0.048 / 0.737 |
| AnonGCN + GoodView | 0.025 / 0.571 | 0.061 / 0.707 |
| EmbGCN + BadView (learnable per-node embeddings) | 0.147 / 0.804 | 0.201 / 0.862 |
| EmbGCN + GoodView (learnable per-node embeddings) | 0.153 / 0.816 | 0.131 / 0.799 |
| EmbTable + GoodView (SIGReg-JEPA, Uniform-Reg) | 0.261 / 0.863 | 0.293 / 0.823 |

The control clarifies both sides of the picture. Anonymous 7-dimensional features cannot identify global graph coordinates even when paired with good views (0.025 on Cora, 0.061 on WikiCS). Giving `BadView-SSL` learnable per-node embeddings (`EmbGCN + BadView`) raises its pure MRR by 4.2x to 4.6x (0.147 on Cora, 0.201 on WikiCS), because edge-dropped message passing implicitly averages distinct subsets of a node's neighborhood. Nevertheless, removing GNN message passing and training direct per-node embeddings on good PPR views (`EmbTable + GoodView`) still leads matched-capacity `EmbGCN + BadView` by 1.5x to 1.8x at 480 steps and 2.1x at full convergence (0.432 versus 0.201 on WikiCS).

## Beyond homophily

An identity predictor minimizes squared distance between linked embeddings, maximizing tr(F^T K_S F) and keeping only positive (homophilic) eigenvalues. Whenever connected nodes play distinct roles (heterophily, where informative eigenvalues are negative), identity-predictor JEPA collapses toward chance.

Theorem 3 proves that adding a learned linear predictor P_S changes the whitened encoder objective to maximizing ||F^T K_S F||_F^2, selecting the top-k eigenvectors by magnitude |lambda_i| and scoring candidate links through the signed bilinear form <P_S s_u, Q t_v>. Because naive alternating updates of encoder and predictor stall at the P = 0 saddle point under strong heterophily, we differentiate end-to-end through the closed-form ridge inner optimum P*(Z) inside each batch and enforce symmetry P* <- 0.5 (P* + P*^T) to match undirected graphs. On an 800-node 4-block cyclic stochastic block model at strong heterophily (h = 0.05), raw text cosine falls to 0.393 ROC-AUC and identity-predictor JEPA drops to 0.499, whereas signed spectral JEPA reaches 0.685 and neural bilevel SIGReg + P*(Z) reaches 0.711.

On real heterophilic benchmarks, combining symmetric signed operators with GCV-Ridge-Polar Stiefel alignment and Bayesian degree-adaptive fusion resolves both small-sample BoW overfitting on WebKB and manual whitening sensitivity on Amazon-ratings:

| Dataset | Text-Cosine (MRR / AUC) | Signed+P_S v1 (MRR / AUC) | Signed+P_S v2 Bayes (MRR / AUC) | Bilevel v2 Bayes (MRR / AUC) |
| :--- | ---: | ---: | ---: | ---: |
| Wisconsin (5 seeds) | 0.121 / 0.604 | 0.217 / 0.758 | 0.304 / 0.739 | 0.287 / 0.754 |
| Cornell (5 seeds) | 0.129 / 0.871 | 0.167 / 0.615 | 0.232 / 0.819 | 0.212 / 0.835 |
| Texas (5 seeds) | 0.104 / 0.605 | 0.191 / 0.681 | 0.322 / 0.718 | 0.240 / 0.688 |
| Amazon-ratings (3 seeds) | 0.158 / 0.650 | 0.259 / 0.815 (manual) | 0.275 / 0.813 (auto) | not run |

Across Wisconsin, Cornell, and Texas, PGJ v2 lifts cold-start MRR by +39% to +69% over v1 and recovers Cornell ROC-AUC from 0.615 to 0.819 (0.835 for symmetric neural bilevel). On 24.5k-node Amazon-ratings, zero-toggle GCV-Ridge-Polar matches manual FastText whitening on pure ROC-AUC (0.815) and reaches 0.275 Bayes MRR without dataset-specific tuning.

## Few-shot anchors and transfer

Because Q is one orthogonal matrix rather than a deep neural network, small anchor sets suffice. On WikiCS (8,191 observed nodes), 256 paired anchors (3.1% of observed nodes) already beat full-text cosine similarity for both LLM2Vec and SBERT. Completely unpaired alignment via Entropic Gromov-Wasserstein (m = 0) outperforms random orthogonal rotation on stronger embeddings, yet remains vulnerable to discrete reflection and sign flips on SBERT; adding 16 paired anchors breaks those symmetries immediately and raises ROC-AUC from chance to 0.70 to 0.75.

Fitting one projection Q_src strictly on a source graph and transferring it zero-shot to New-to-New cold-start links on a completely disjoint target graph retains 75.4% to 98.7% of in-domain MRR across six transfer pairs, including 98.7% from Cora to CiteSeer on SBERT and 92.8% from Wikipedia hyperlinks (WikiCS) to machine learning citations (Cora) on OpenAI text-embedding-3-large.

## Where alignment fails

Three boundaries delineate when Platonic Graph Alignment breaks down:

1. **View-kernel mismatch (`Platonic-Wiki-BERT`):** Trained to match Wikipedia sentences against visual photographs, `Platonic-Wiki-BERT` encodes visual scene similarity rather than citation or hyperlink structure. Mutual-10NN alignment drops to 0.074 to 0.168, and CiteSeer with `Platonic-Wiki-BERT` is the sole pair out of 20 in our main study where a supervised MLP edges out Platonic alignment (0.224 versus 0.218 MRR).
2. **Disjoint latent worlds (`Roman-empire`):** Nodes in `Roman-empire` are sequential word tokens inside one long Wikipedia article, so topology encodes linear paragraph position while FastText features encode single-word identity. With almost no shared latent states between K_S and K_T, pure alignment stays near chance (0.527 ROC-AUC) and Bayesian fusion falls back to text (0.057 MRR versus 0.054 text cosine).
3. **Warm-start pairwise topology:** When both endpoints already have rich observed neighborhoods, explicit pairwise encoders such as BUDDY can count exact common neighbors and triangles that decoupled node-level inner products cannot represent.

## Discussion and outlook

Viewing an attributed graph as two independent modalities observing one relational world turns cold-start link prediction into cross-modal orthogonal alignment. A practitioner can train one topology-only structural JEPA on observed edges and swap in new frozen text encoders through a single closed-form GCV-Ridge-Polar SVD, without retraining a GNN or tuning negative edge samplers.

Three open questions remain. First, Stage 1 is transductive over the observed graph, so incorporating newly accumulated edges after a cold-start node arrives requires incremental spectral or stochastic updates. Second, for semi-inductive nodes arriving with one to three edges, aligned vectors Q t_v can initialize pairwise warm-start models to combine cold-start generalization with local triangle counting. Third, extending Theorem 3's signed linear operator P_S to relation-specific matrices P_r offers a direct negative-free path toward cold-start link prediction on directed and multi-relational knowledge graphs.
