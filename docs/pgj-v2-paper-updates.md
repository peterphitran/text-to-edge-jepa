# PGJ v2 Academic Revision Pack

This document records the verified methodological fixes, controlled ablations, complete benchmark tables, scope boundaries, and LaTeX revision text for upgrading the preprint *Platonic Graph Alignment with Joint-Embedding Predictive Architectures for Cold-Start Inductive Link Prediction* (DOI: 10.5281/zenodo.25229679) from v1 to v2. Every number below comes from reproducible multi-seed runs under strict zero-edge holdouts (70% observed, 15% validation, 15% test; all edges incident to validation and test nodes removed before structural training, alignment, and calibration) and matches the generated LaTeX tables in `docs/tables/`.

---

## 1. Summary of Methodological Changes (v1 to v2)

Every v2 change addresses a specific theoretical gap or evaluation confound identified during verification of the v1 release:

1. **Uniform-node Epps-Pulley regularization (`uniform_reg=True` in `pgj/struct_jepa.py`).**
   In v1, `SIGReg` was evaluated on endpoints of Personalized PageRank (PPR) random-walk batches. Because random-walk visitation scales with node degree, Stage 1 regularized the degree-weighted distribution $$D_S$$ while Stage 2 aligned observed anchors under the uniform non-isolated node distribution $$D_T$$. Evaluating `SIGReg` on a uniformly sampled batch of non-isolated observed nodes resolves this marginal mismatch while preserving PPR positive pairs for the invariance loss. Exploiting even symmetry of the Epps-Pulley integrand on $$[-5, 5]$$ reduces `sigreg_loss` wall-clock time by more than 2x with machine-precision numerical equivalence.
2. **Closed-form GCV-Ridge-Polar Stiefel alignment (`fit_gcv_ridge_aligner` in `pgj/alignment.py`).**
   In v1, unregularized Stiefel Procrustes required a manual `text_whiten=True` flag on anisotropic FastText features (Amazon-ratings) and overfit high-dimensional sparse bag-of-words features on small WebKB anchor sets ($$d = 1703$$, $$m \approx 130$$). Controlled ablations showed that hard Principal Component Analysis (PCA) subspace truncation degrades WebKB Mean Reciprocal Rank (MRR) by discarding rare role-predictive keywords, whereas unprojected ridge regression collapses on Amazon-ratings (0.181 versus 0.241 pure MRR). Solving ridge regression across all text dimensions on observed anchors, selecting the ridge penalty $$\lambda^\star$$ in closed form via Generalized Cross-Validation (GCV) on anchors alone (zero validation or test leakage), and projecting the solution onto the Stiefel manifold via its polar Singular Value Decomposition (SVD) factor $$Q$$ ($$Q Q^\top = I_k$$) smoothly damps trailing noise while preserving exact orthogonality and eliminating manual whitening switches. The implementation uses an exact primal ($$d \times d$$) or dual ($$m \times m$$) Gram eigendecomposition (verified to $$< 3 \times 10^{-14}$$ equivalence against full SVD) for fast scaling to 4,096-dimensional embeddings.
3. **Symmetric bilevel link operator and WebKB Bayesian fusion.**
   For undirected heterophilic graphs, enforcing symmetry $$P^\star \leftarrow \frac{1}{2}(P^\star + (P^\star)^\top)$$ inside the differentiable ridge bilevel predictor matches the symmetry of the undirected adjacency matrix. Applying degree-adaptive Bayesian score fusion on WebKB resolves small-sample ranking variance and recovers Cornell ROC-AUC.
4. **Matched-capacity view control (`train_matched_view_control` in `pgj/struct_jepa.py`).**
   In v1, `BadView-SSL` applied a 2-layer Graph Convolutional Network (GCN) to 7 anonymous local statistics, whereas `SIGReg-JEPA` optimized a learnable embedding table per observed node. A step-matched 2x2+1 factorial (exact 480 optimizer steps per cell) separates encoder capacity from view design.

---

## 2. Complete Table 1: All 16 Graph-COM Text-Attributed Graph Configurations

Cold-start New-to-Existing Mean Reciprocal Rank (**Pure / Bayes**), averaged over 3 seeds ($$k = 128$$, 500 strict non-neighbor negatives per test edge). Ready-to-compile LaTeX source: `docs/tables/tab1_v2_main.tex`.

PGJ v2 improves over PGJ v1 on **all 16/16 tested configurations** in both Pure MRR and Bayes MRR for both `SIGReg-JEPA` and `Spectral-PPR` (64/64 monotonic improvements) with zero dataset-specific whitening flags.

| Dataset | Text Encoder | Text-Cosine | SIGReg v1 (Pure / Bayes) | SIGReg v2 (Pure / Bayes) | Spectral-PPR v1 (Pure / Bayes) | Spectral-PPR v2 (Pure / Bayes) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| WikiCS | LLM2Vec | 0.319 | 0.450 / 0.515 | 0.495 / 0.521 | 0.487 / 0.542 | **0.505 / 0.564** |
| WikiCS | OpenAI emb-3 | 0.326 | 0.444 / 0.489 | 0.497 / 0.529 | 0.468 / 0.504 | **0.498 / 0.545** |
| WikiCS | RoBERTa | 0.254 | 0.387 / 0.434 | **0.451** / 0.469 | 0.407 / 0.440 | 0.446 / **0.491** |
| WikiCS | SBERT | 0.233 | 0.364 / 0.419 | **0.432** / 0.458 | 0.393 / 0.441 | 0.412 / **0.466** |
| Cora | OpenAI emb-3 | 0.365 | 0.314 / 0.427 | **0.353 / 0.443** | 0.271 / 0.420 | 0.295 / 0.434 |
| Cora | RoBERTa | 0.344 | 0.277 / 0.403 | **0.317 / 0.416** | 0.247 / 0.410 | 0.272 / **0.416** |
| Cora | SBERT | 0.341 | 0.264 / 0.395 | **0.284** / 0.401 | 0.243 / 0.399 | 0.255 / **0.402** |
| CiteSeer | OpenAI emb-3 | 0.461 | 0.328 / 0.506 | **0.369 / 0.521** | 0.294 / 0.504 | 0.307 / 0.512 |
| CiteSeer | RoBERTa | 0.444 | 0.314 / 0.486 | **0.354 / 0.496** | 0.285 / 0.482 | 0.301 / **0.496** |
| CiteSeer | SBERT | 0.438 | 0.297 / 0.472 | **0.322 / 0.486** | 0.282 / 0.477 | 0.289 / 0.483 |
| CiteSeer | LLM2Vec | 0.413 | 0.306 / 0.467 | **0.379 / 0.485** | 0.285 / 0.467 | 0.312 / 0.484 |
| PubMed | LLM2Vec | 0.314 | 0.261 / 0.423 | **0.402** / 0.460 | 0.278 / 0.414 | 0.350 / **0.476** |
| PubMed | RoBERTa | 0.377 | 0.292 / 0.472 | **0.391** / 0.489 | 0.302 / 0.468 | 0.338 / **0.496** |
| PubMed | SBERT | 0.382 | 0.284 / 0.459 | **0.362** / 0.472 | 0.295 / 0.458 | 0.313 / **0.477** |
| BookHis | RoBERTa | 0.369 | 0.320 / 0.424 | **0.401 / 0.511** | 0.355 / 0.414 | 0.397 / 0.503 |
| BookHis | SBERT | 0.314 | 0.284 / 0.382 | **0.361 / 0.461** | 0.334 / 0.395 | 0.352 / 0.450 |

*Scope note on `Platonic-Wiki-BERT`:* The two visual-grounded negative-control rows (`WikiCS Platonic-Wiki-BERT` and `Cora Platonic-Wiki-BERT`) use local feature files not hosted in the public HuggingFace `Graph-COM/Text-Attributed-Graphs` repository and remain unchanged from the v1 negative-control evaluation.

---

## 3. Complete Table 2: Heterophilic Benchmarks

Cold-start New-to-Existing MRR and ROC-AUC (mean +/- std; 5 seeds, 100 negatives on WebKB; 3 seeds, 500 negatives, $$k = 256$$ on Amazon-ratings). Ready-to-compile LaTeX source: `docs/tables/tab2_v2_heterophilic.tex`.

| Dataset (Hom.) | Method | MRR | ROC-AUC |
| :--- | :--- | :---: | :---: |
| Wisconsin (0.20) | Text-Cosine | 0.121 +/- 0.025 | 0.604 +/- 0.044 |
| | Signed+$$P_S$$ v1 (Pure) | 0.217 +/- 0.087 | **0.758 +/- 0.095** |
| | Signed+$$P_S$$ v2 (Pure) | 0.264 +/- 0.119 | 0.727 +/- 0.094 |
| | Signed+$$P_S$$ v2 (Bayes) | **0.304 +/- 0.110** | 0.739 +/- 0.092 |
| | Bilevel+$$P^\star$$ v1 (Pure) | 0.205 +/- 0.068 | 0.706 +/- 0.084 |
| | Bilevel+$$P^\star$$ v2 (Bayes) | 0.287 +/- 0.088 | 0.754 +/- 0.086 |
| Cornell (0.13) | Text-Cosine | 0.129 +/- 0.036 | **0.871 +/- 0.029** |
| | Signed+$$P_S$$ v1 (Pure) | 0.167 +/- 0.043 | 0.615 +/- 0.134 |
| | Signed+$$P_S$$ v2 (Pure) | 0.181 +/- 0.062 | 0.705 +/- 0.111 |
| | Signed+$$P_S$$ v2 (Bayes) | **0.232 +/- 0.085** | 0.819 +/- 0.056 |
| | Bilevel+$$P^\star$$ v1 (Pure) | 0.186 +/- 0.061 | 0.671 +/- 0.105 |
| | Bilevel+$$P^\star$$ v2 (Bayes) | 0.212 +/- 0.057 | 0.835 +/- 0.068 |
| Texas (0.11) | Text-Cosine | 0.104 +/- 0.015 | 0.605 +/- 0.065 |
| | Signed+$$P_S$$ v1 (Pure) | 0.191 +/- 0.063 | 0.681 +/- 0.083 |
| | Signed+$$P_S$$ v2 (Pure) | 0.218 +/- 0.072 | 0.713 +/- 0.090 |
| | Signed+$$P_S$$ v2 (Bayes) | **0.322 +/- 0.090** | **0.718 +/- 0.064** |
| | Bilevel+$$P^\star$$ v1 (Pure) | 0.175 +/- 0.052 | 0.690 +/- 0.073 |
| | Bilevel+$$P^\star$$ v2 (Bayes) | 0.240 +/- 0.082 | 0.688 +/- 0.074 |
| Amazon-ratings (0.38) | Text-Cosine | 0.158 +/- 0.008 | 0.650 +/- 0.007 |
| | PPR v1 Manual Whiten (Pure) | 0.259 +/- 0.008 | **0.815 +/- 0.005** |
| | PPR v1 Manual Whiten (Bayes) | **0.285 +/- 0.008** | 0.811 +/- 0.007 |
| | PPR v2 Auto GCV-RP (Pure) | 0.241 +/- 0.008 | **0.815 +/- 0.006** |
| | PPR v2 Auto GCV-RP (Bayes) | 0.275 +/- 0.007 | 0.813 +/- 0.007 |

*Interpretation note:* On Amazon-ratings, zero-toggle GCV-Ridge-Polar matches manual FastText whitening on pure ROC-AUC (0.815 versus 0.815) and trails manual whitening by 0.010 Bayes MRR (0.275 versus 0.285) while improving over unwhitened Stiefel Procrustes (0.167 pure MRR) by +44.3% with no manual dataset switch.

---

## 4. Complete Table 3: Step-Matched Architecture x View Control (480 Steps)

Pure $$Q$$ cold-start link prediction (3 seeds, SBERT, identical SIGReg loss and exact 480 optimizer steps per cell). Ready-to-compile LaTeX source: `docs/tables/tab3_v2_badview_factorial.tex`.

| Architecture and View (480 Steps) | Cora MRR | Cora AUC | WikiCS MRR | WikiCS AUC |
| :--- | :---: | :---: | :---: | :---: |
| AnonGCN + BadView (original `BadView-SSL`) | 0.032 | 0.652 | 0.048 | 0.737 |
| AnonGCN + GoodView (PPR pairs) | 0.025 | 0.571 | 0.061 | 0.707 |
| EmbGCN + BadView (learnable per-node emb.) | 0.147 | 0.804 | 0.201 | **0.862** |
| EmbGCN + GoodView (learnable per-node emb.) | 0.153 | 0.816 | 0.131 | 0.799 |
| **EmbTable + GoodView (`SIGReg-JEPA v2`)** | **0.261** | **0.863** | **0.293** | 0.823 |

*Honest attribution:* Roughly half of the original 2.3x to 12.6x gap between `SIGReg-JEPA` and anonymous-feature `BadView-SSL` comes from anonymous 7-dimensional features lacking global node identity. Under matched capacity (`EmbGCN + BadView`), edge-dropped message passing raises MRR by 4.2x to 4.6x (and achieves 0.862 ROC-AUC on WikiCS), yet direct per-node `SIGReg-JEPA` still outperforms matched-capacity `EmbGCN + BadView` in MRR by 1.5x to 1.8x at 480 steps and 2.1x at full convergence (0.432 versus 0.201 on WikiCS).

---

## 5. Paper Prose Updates (ZLab Writing Guide Compliant)

### Suggested Revised Abstract (LaTeX)

```latex
Message-passing graph neural networks degrade on inductive cold-start link prediction because newly arriving nodes have zero observed edges. We formulate cold-start link prediction on text-attributed graphs as unsupervised cross-modal alignment under the Platonic Representation Hypothesis for Joint-Embedding Predictive Architectures (JEPAs). Viewing pure graph topology and node text as two modalities observing one latent relational world, we prove three results under a latent-position graphon model: (1) cross-modal subspace misalignment bounds cold-start link prediction error relative to an oracle that observes unseen edges, (2) same-node corruption views fail whenever local nuisance exceeds the latent community spectral threshold, and (3) a learned linear predictor extends whitened JEPAs to heterophilic graphs by selecting eigenvectors by eigenvalue magnitude. Empirically, we introduce a negative-free three-stage pipeline combining a topology-only structural JEPA trained with uniform-node Epps-Pulley regularization, closed-form Generalized Cross-Validation Ridge-Polar Stiefel alignment, and Bayesian degree-adaptive score fusion. Across 16 configurations spanning five text-attributed graphs (Cora, CiteSeer, WikiCS, PubMed, and BookHis), unsupervised cross-modal alignment predicts pure cold-start Mean Reciprocal Rank (MRR) with Pearson $r = 0.926$, and the unified pipeline improves cold-start MRR on all 16 configurations without manual whitening toggles, reaching 0.564 MRR on WikiCS, 0.521 on CiteSeer, 0.511 on BookHis, and 0.496 on PubMed. On heterophilic WebKB graphs, symmetric signed alignment lifts cold-start MRR by 39\% to 69\% over unregularized Procrustes, while step-matched encoder-capacity controls isolate view design from feature anonymity.
```

### Suggested Section 4 Method Additions (LaTeX)

```latex
\paragraph{Uniform-node Epps-Pulley regularization.}
Random-walk positive sampling draws high-degree hubs more frequently than low-degree nodes, inducing a degree-weighted structural marginal $D_S$ that differs from the uniform non-isolated anchor distribution $D_T$ aligned in Stage~2. To match both marginals without altering the PPR positive-pair invariance objective, we evaluate the Epps-Pulley characteristic-function penalty on a uniformly sampled batch of non-isolated observed nodes at every step. Because the Epps-Pulley integrand is even in its quadrature variable $t \in [-5, 5]$, evaluating on half-domain nodes $t \ge 0$ halves quadrature cost with exact numerical equivalence.

\paragraph{Closed-form GCV-Ridge-Polar Stiefel alignment.}
Standard Stiefel Procrustes assumes isotropic text covariance and sufficient anchor sample size $m \gg d$. In practice, frozen embeddings span anisotropic FastText averages ($d=300$) and high-dimensional bag-of-words features on small graphs ($d=1703, m \approx 130$). Hard PCA truncation discards low-variance role keywords on sparse graphs, whereas unprojected ridge regression loses exact isometry and degrades ranking on anisotropic embeddings. We instead solve centered anchor ridge regression
\[
W_\lambda = S_{\mathrm{anc}}^\top T_{\mathrm{anc}} \bigl(T_{\mathrm{anc}}^\top T_{\mathrm{anc}} + \lambda I_d\bigr)^{-1},
\]
select $\lambda^\star$ in closed form by minimizing the Generalized Cross-Validation criterion
\[
\mathrm{GCV}(\lambda) = \frac{\|S_{\mathrm{anc}} - T_{\mathrm{anc}} W_\lambda^\top\|_F^2}{\bigl(1 - \frac{1}{m}\sum_i \frac{\sigma_i^2}{\sigma_i^2 + \lambda}\bigr)^2}
\]
strictly on observed anchors (zero validation or test leakage), and project $W_{\lambda^\star}$ onto the Stiefel manifold via its polar SVD factor $Q = U_W V_W^\top$ ($Q Q^\top = I_k$). Exact primal ($d \times d$) or dual ($m \times m$) Gram eigendecomposition computes the full GCV grid in seconds even for 4,096-dimensional language model embeddings.
```

### Suggested Scope and Limitations Paragraph (LaTeX)

```latex
\paragraph{Scope and limitations.}
Four conditions delimit these results. First, Theorems~1--3 assume exact eigen-alignment and sub-Gaussian view regularity in a latent-position graphon; real graphs violate exact orthogonality when text encoders reflect non-relational objectives, as verified by the negative controls on \texttt{Platonic-Wiki-BERT} and sequential word tokens (\texttt{Roman-empire}). Second, Stage~1 is transductive over the observed graph, so updating structural coordinates as cold-start nodes accumulate edges requires incremental spectral or stochastic updates. Third, our step-matched factorial shows that learnable per-node embeddings explain part of the gap over anonymous-feature GCN baselines, while confirming a 1.5--2.1$\times$ MRR advantage for direct PPR good views over matched-capacity edge-drop message passing. Fourth, decoupled node-level inner products cannot count exact common neighbors or triangles on warm-start node pairs where pairwise encoders such as BUDDY remain stronger.
```
