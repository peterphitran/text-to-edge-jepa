---
title: "Aligning Graph Topology and Text Through a Single Orthogonal Rotation"
date: "2026-12-15"
excerpt: "Message-passing GNNs collapse when new nodes arrive with zero edges. We show that a pure-topology good-view JEPA and a frozen text encoder converge to the same relational space up to one closed-form orthogonal map."
---

**Full Paper:** [Read on Zenodo (DOI: 10.5281/zenodo.25229679)](https://doi.org/10.5281/zenodo.25229679)

**Contents:**
[Introduction](#introduction) | [Platonic alignment through decoupled good views](#platonic-alignment-through-decoupled-good-views) | [An empirical law for cold-start link accuracy](#an-empirical-law-for-cold-start-link-accuracy) | [Moving beyond homophily with a learned predictor](#moving-beyond-homophily-with-a-learned-predictor) | [How few paired nodes do you actually need?](#how-few-paired-nodes-do-you-actually-need) | [Where alignment breaks down](#where-alignment-breaks-down) | [Looking forward](#looking-forward)

---

Imagine a brand-new paper is uploaded to arXiv, or a new article goes live on Wikipedia. At the moment that node enters the network, you can read its title and abstract, yet it has **zero edges**. No citations, no incoming hyperlinks, and no neighbors.

Today's standard graph link predictors are built around neighborhoods. Message-passing networks like GraphSAGE aggregate features from adjacent nodes, and pairwise link models like SEAL, BUDDY, and LPFormer count common neighbors or attend over multi-hop paths between two endpoints. When a query node has zero edges, those neighborhood mechanisms have nothing to aggregate. Under a strict zero-edge holdout on WikiCS, a 2-layer GraphSAGE drops to **0.110 Mean Reciprocal Rank**, less than half the score of simply computing raw cosine similarity on frozen SBERT text embeddings (`0.233`).

Falling back to raw text similarity avoids the zero-edge collapse, yet it creates the opposite problem. Two documents can belong to the same tight relational community while using different phrasing, or share surface vocabulary while sitting in unrelated parts of the graph. Text alone throws away the multi-hop relational structure already recorded in the observed network.

What if we stopped forcing a single message-passing GNN to digest edges and text at the same time? What if graph topology and node text are simply **two separate modalities observing the same underlying world**?

That is the central idea of our [new preprint](https://doi.org/10.5281/zenodo.25229679). Building on Balestriero and LeCun's recent proof of the Platonic Representation Hypothesis for Joint-Embedding Predictive Architectures (`arXiv:2610.39302`), we show that a purely topological good-view JEPA and a frozen pretrained text encoder converge to the same latent relational coordinates up to **one closed-form orthogonal projection `Q`**.

## Introduction

Attributed graphs already have a natural split across modalities: **graph structure** records who connects to whom without reading a single word, while **node text** records what each entity says without seeing a single edge.

In our paper, we formalize this setting as **Platonic Graph Alignment** and study when and why a single orthogonal map `Q` (with `Q Q^T = I_k`) is enough to project a brand-new, zero-edge node from text space directly into the structural coordinate space of an observed graph. Crucially, the entire pipeline trains without joint GNN message passing, without text-encoder fine-tuning, and without negative edge sampling.

This post summarizes the main theoretical and empirical findings from the full paper:

* **Good views matter more than the loss function:** Pairing two *distinct* linked nodes sampled via Personalized PageRank random walks cancels local node noise, whereas standard graph SSL corruptions of the same node trap local nuisances in the top spectrum. Holding the anti-collapse loss fixed, switching from same-node corruptions to distinct linked pairs increases pure cold-start Mean Reciprocal Rank by **2.3x to 12.6x** across all five benchmarks.
* **Unsupervised alignment predicts cold-start accuracy:** Across 60 graph-and-encoder configurations, Mutual-10NN alignment between pure topology and frozen text predicts pure zero-edge Mean Reciprocal Rank with **Pearson `r = 0.926`** (`p = 3.3e-26`).
* **Strong performance across five Text-Attributed Graphs:** Combining orthogonal alignment with zero-leakage Bayesian degree-adaptive score fusion beats raw text cosine and supervised link MLPs on **19 of 20** dataset-and-encoder pairs, reaching **0.542 MRR** on WikiCS with LLM2Vec (versus `0.319` for text cosine and `0.395` for a supervised MLP).
* **Recovering heterophily with a learned predictor:** Identity-predictor JEPAs hard-code homophily and collapse to chance on disassortative graphs. We prove that adding a learned linear predictor `P_S` recovers both positive (homophilic) and negative (heterophilic) spectral modes, and solve the `P = 0` training saddle point with differentiable bilevel optimization.
* **Honest failure modes:** Two negative controls (`Platonic-Wiki-BERT` visual-scene embeddings and 1D word-order `Roman-empire`) confirm that alignment fails cleanly whenever the two modalities do not share latent relational states.

## Platonic alignment through decoupled good views

Most graph self-supervised learning methods (such as BGRL, GraphMAE, and MaskGAE) create positive training pairs by taking one graph or node, randomly dropping edges and masking features twice, and pulling the two corrupted copies together.

Under the Platonic nuisance framework (Theorem 2b in the paper), same-node corruptions are **bad views**: both views still belong to the same node, so they share that node's local degree quirks and feature noise. Whenever a corruption preserves local nuisance more strongly than the `k`-th latent community eigenvalue of the graph, the whitened encoder allocates its top dimensions to noise instead of relational structure.

Our framework replaces bad views with **good views** in three decoupled steps:

1. **Train a topology-only Structural JEPA on good views:** Sample positive pairs `(u, v)` of *distinct* observed nodes via geometric Personalized PageRank (PPR) random walks over a degree-regularized adjacency matrix. We study both an exact analytical oracle (`Spectral-PPR`) and a scalable neural encoder (`SIGReg-JEPA`) trained with batch-scaled Epps-Pulley SIGReg anti-collapse regularization and zero negative edges.
2. **Align to a frozen text encoder with one orthogonal map:** Using paired observed nodes (or as few as a small subset of anchors), compute the closed-form Stiefel Procrustes projection `Q = U V^T` via a single SVD in milliseconds on CPU.
3. **Score cold-start links with degree-adaptive Bayesian fusion:** When a zero-edge node `v` arrives, project its frozen text into structural space (`s_hat_v = Q t_v`) and score candidate edges to observed nodes `u`. For high-degree observed nodes, pure structural alignment dominates; for sparse or degree-0 isolated observed nodes, score-level Bayesian fusion smoothly blends standardized structural and full-dimensional text scores using `w_u = d_u / (d_u + tau_0)`, calibrated strictly on random observed pairs with zero label leakage.

![Empirical verification of Theorems 1, 2a, 2b, and 3 across 285 synthetic worlds, the nuisance phase transition, and the heterophily sweep](/images/platonic-graph-jepa/fig2_theory_verification.png)
*Figure 1. Numerical verification of our three theorems. Top left and top right: Davis-Kahan alignment bounds (Theorem 1) and cold-start link RMSE bounds (Theorem 2a) hold with 0 violations across 285 random graphon worlds. Bottom left: Under Theorem 2b, bad-view alignment drops sharply as soon as local nuisance persistence crosses the k-th latent eigenvalue, while good views stay at 1.0. Bottom right: On a 4-block cyclic heterophilic SBM, identity-predictor JEPA collapses to chance (0.50 AUC), whereas signed spectral and neural bilevel SIGReg + P*(Z) recover strong accuracy across every homophily level.*

Getting the neural `SIGReg-JEPA` and high-dimensional fusion right also surfaced two practical lessons that were easy to miss on paper. First, Epps-Pulley SIGReg must scale by batch size `B` (its asymptotic test statistic); without that factor, MSE invariance overwhelmed anti-collapse in our earliest runs and collapsed effective rank. Once properly scaled, neural `SIGReg-JEPA` maintains full rank (`103` to `123` out of `128`) and matches or exceeds the exact `Spectral-PPR` oracle on **10 of 18** rows in our main benchmark. Second, compressing 4096-dimensional LLM2Vec vectors into a 128-dimensional subspace discards fine-grained lexical detail on sparse citation graphs; shifting from embedding-space blending to standardized **score-level** Bayesian fusion lifted PubMed LLM2Vec from `0.290` to **0.422 MRR**.

## An empirical law for cold-start link accuracy

Theorem 1 and Theorem 2a make a testable prediction: if two modalities truly share an orthogonal latent basis up to kernel mismatch, then an **unsupervised** measure of geometric alignment between pure topology and frozen text should predict **supervised** zero-edge link ranking accuracy before any links are ever evaluated.

To test this, we ran 60 configurations across five Text-Attributed Graphs (`Cora`, `CiteSeer`, `PubMed`, `WikiCS`, and 41k-node Amazon `BookHis`), five frozen text encoders (`RoBERTa`, `SBERT`, `LLM2Vec`, `OpenAI text-embedding-3-large`, and `Platonic-Wiki-BERT`), and three structural encoders (`Spectral-PPR`, `SIGReg-JEPA`, and `BadView-SSL`), averaged over three strict zero-edge holdout seeds (500 filtered negatives per test edge).

![Mutual-10NN cross-modal alignment versus pure zero-edge cold-start Mean Reciprocal Rank across 60 configurations](/images/platonic-graph-jepa/fig1_alignment_law.png)
*Figure 2. The Platonic Alignment Law across 60 configurations. Each point is a (dataset, text encoder, structural encoder) tuple. Unsupervised Mutual-10NN alignment between pure topology and frozen text strongly predicts pure zero-edge Mean Reciprocal Rank (Pearson r = 0.926, p = 3.3e-26). BadView-SSL clusters at the bottom left; good-view Spectral-PPR and SIGReg-JEPA push cleanly into the top right.*

The relationship is strikingly tight. Across all 60 runs, Mutual-10NN alignment predicts pure cold-start Mean Reciprocal Rank with **Pearson `r = 0.926`** (`Spearman rho = 0.846`), and within every single graph the correlation ranges from **`0.942` (BookHis) to `0.991` (PubMed)**.

Holding the SIGReg anti-collapse loss fixed and swapping only the view construction separates the plot into two clean regimes: `BadView-SSL` stays trapped in the bottom left (`0.025` to `0.126` MRR), while good-view `SIGReg-JEPA` and `Spectral-PPR` climb into the top right, delivering **2.3x to 12.6x** higher pure cold-start MRR.

| Dataset (Text Encoder) | Text-Cosine MRR | Sup-MLP MRR | BadView-SSL MRR | SIGReg-JEPA Bayes MRR | Spectral-PPR Bayes MRR |
| :--- | ---: | ---: | ---: | ---: | ---: |
| WikiCS (LLM2Vec) | 0.319 | 0.395 | 0.041 | 0.521 | **0.542** |
| PubMed (RoBERTa) | 0.377 | 0.389 | 0.038 | **0.475** | 0.468 |
| CiteSeer (OpenAI emb-3) | 0.461 | 0.457 | 0.064 | **0.503** | **0.503** |
| Cora (OpenAI emb-3) | 0.365 | 0.370 | 0.027 | **0.428** | 0.423 |
| BookHis (RoBERTa) | 0.369 | 0.395 | 0.126 | **0.426** | 0.414 |

Across the full 20-configuration table, Platonic Graph Alignment with Bayesian score fusion outperforms both `Text-Cosine` and `Sup-MLP-Link` on **19 of 20** pairs. On WikiCS, even pure structural alignment with zero text score blending (`0.487` MRR for LLM2Vec) beats every baseline by a wide margin.

![Main cold-start Mean Reciprocal Rank comparison across five Text-Attributed Graphs](/images/platonic-graph-jepa/fig4_main_comparison.png)
*Figure 3. Main benchmark comparison across all five Text-Attributed Graphs (3 seeds, 500 filtered negatives per edge). Good-view Platonic alignment consistently outperforms raw text cosine, supervised link MLPs, and same-node BadView-SSL without GNN message passing or negative edge sampling.*

## Moving beyond homophily with a learned predictor

Balestriero and LeCun left non-identity predictors as an open problem. On graphs, that limitation shows up immediately: an identity predictor minimizes `||z_u - z_v||^2`, which maximizes `tr(F^T K_S F)` and only keeps **positive** (homophilic) eigenvalues. Whenever connected nodes belong to distinct roles (heterophily, where informative eigenvalues are negative), identity-predictor JEPA collapses to random chance.

In **Theorem 3**, we prove that equipping a whitened Structural JEPA with a learned linear predictor `P_S` changes the optimal objective from `tr(F^T K_S F)` to **`||F^T K_S F||_F^2`**. Instead of selecting the most positive eigenvalues, the model selects the top-`k` eigenvectors by **magnitude `|lambda_i|`** and learns `P_S* = diag(lambda_1, ..., lambda_k)` to score candidate links via the signed bilinear form `<P_S s_u, Q t_v>`.

Training that objective with SGD revealed a subtle trap: naive alternating updates of the encoder `Z` and predictor `P` stalled at the `P = 0` saddle point on strongly heterophilic graphs (`0.493` ROC-AUC). Differentiating end-to-end through the closed-form inner optimal predictor `P*(Z) = (1/B Z_u^T Z_u + eps I)^{-1} (1/B Z_u^T Z_v)` inside each minibatch eliminates the saddle point without any negative edge sampling, lifting strong-heterophily (`h = 0.05`) cyclic SBM accuracy to **0.711 ROC-AUC** (compared to `0.393` for raw text cosine and `0.499` for identity JEPA).

On real heterophilic benchmarks, the same signed operator translates cleanly:

* **WebKB (5 seeds):** `Signed + P_S` beats both `Text-Cosine` and `Identity-JEPA` on Mean Reciprocal Rank across all three networks, nearly doubling `Text-Cosine` on Wisconsin (`0.218` vs `0.121` MRR; `0.755` vs `0.604` ROC-AUC) and Texas (`0.197` vs `0.104` MRR).
* **Amazon-ratings (24k nodes, 3 seeds):** Whitening the skewed bag-of-FastText node features and applying `Signed + P_S` reaches **0.293 MRR / 0.809 ROC-AUC**, well ahead of raw `Text-Cosine` (`0.161 / 0.651`) and `Text-Whitened` (`0.267 / 0.764`).

## How few paired nodes do you actually need?

Because `Q` is a single orthogonal matrix rather than a multi-layer neural network, it has very few degrees of freedom. That opens up two regimes that joint GNNs struggle with: **few-shot anchor alignment** and **zero-shot cross-graph transfer**.

![Few-shot paired anchor scaling and unpaired Gromov-Wasserstein alignment on Cora and WikiCS](/images/platonic-graph-jepa/fig3_anchor_scaling.png)
*Figure 4. Cold-start accuracy as a function of the number of paired anchor nodes m used to fit Q. On WikiCS (8,191 observed nodes), just 256 anchors (3.1% of the graph) already surpass full-text cosine similarity. Completely unpaired Gromov-Wasserstein (m = 0) beats random rotation on stronger embeddings, while 16 paired anchors immediately resolve rotational symmetries.*

* **Few-shot anchors:** On WikiCS, fitting `Q` on only **256 paired nodes (3.1% of observed nodes)** already outperforms full-text cosine similarity for both LLM2Vec (`0.340` vs `0.319` MRR) and SBERT (`0.242` vs `0.233` MRR).
* **Unpaired alignment (`m = 0`):** Matching structural and textual clusters purely by Entropic Gromov-Wasserstein with zero paired nodes beats random orthogonal rotation on stronger embeddings (reaching `0.555` vs `0.477` ROC-AUC and `4x` Hits@10 on Cora OpenAI), yet remains vulnerable to global reflection and sign flips on SBERT. Adding just **16 paired anchors** breaks those symmetries immediately (`0.70` to `0.75` ROC-AUC).
* **Zero-shot cross-graph transfer:** If we align two disjoint graphs into a shared spectral hub space (`k = 64`), fit `Q_src` purely on a source graph, and apply it with zero target-graph text pairs to a completely separate target graph, it retains **75.4% to 98.7%** of in-domain accuracy (`98.7%` Cora to CiteSeer, `96.0%` CiteSeer to Cora, and `92.8%` WikiCS to Cora on OpenAI embeddings).

## Where alignment breaks down

A theory is only useful if it also tells you when a method will fail. Two deliberate negative controls and one architectural boundary mark the exact limits of Platonic Graph Alignment:

1. **View-kernel mismatch (`Platonic-Wiki-BERT`):** Balestriero and LeCun's released `platonic-jepa-wiki-bert-l` was trained to match Wikipedia text against imagined *photographs* of visual scenes. Visual scene similarity is poorly aligned with academic citation topology. As Theorem 1 predicts, its Mutual-10NN alignment drops to `0.074` to `0.168`, and CiteSeer with `Platonic-Wiki-BERT` is the sole pair out of 20 where our method trails a supervised MLP (`0.218` vs `0.224`).
2. **Disjoint latent worlds (`Roman-empire`):** In the `Roman-empire` graph, each node is a single token from one long Wikipedia article linked to the next word in the sentence. Graph topology encodes linear position inside the article, while FastText features encode single-word identity. Because the two modalities share almost no latent structure, pure cross-modal alignment stays near chance (`0.527` ROC-AUC) and Bayesian fusion appropriately falls back to text (`0.057` MRR vs `0.054` text cosine).
3. **Cold-start vs. warm-start regimes:** Platonic Graph Alignment operates at the zero-edge and low-degree end of the spectrum. When *both* candidate endpoints already sit inside a dense observed graph with rich local neighborhoods, explicit pairwise encoders like BUDDY or LPFormer can count exact triangles and adaptively weight local common neighbors against global paths in ways decoupled node-level inner products cannot.

## Looking forward

Treating an attributed graph as two modalities observing one latent relational world simplifies cold-start link prediction dramatically. You do not need to retrain a GNN or sample negative edges every time a new foundation text encoder drops; you train one topology-only JEPA on good structural views, solve a single SVD, and plug in whatever text representation best matches the domain.

The same geometry points to natural next steps. For semi-inductive nodes that arrive with one to three initial edges, Platonic-aligned vectors `Q t_v` can serve as warm initial embeddings inside pairwise warm-start architectures like LPFormer, bridging both ends of the degree spectrum. And beyond homogeneous text-attributed graphs, extending Theorem 3's learned bilinear predictor `P_S` to directed, temporal, and multi-relational knowledge graphs offers a direct path toward lightweight, negative-free graph world models.

---

*Full proofs, all 60 configuration numbers, and experimental details are in the [preprint on Zenodo](https://doi.org/10.5281/zenodo.25229679).*
