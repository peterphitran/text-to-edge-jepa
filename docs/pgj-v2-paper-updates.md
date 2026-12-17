# PGJ v2 Paper Updates & Reviewer-Proof Ablations

Ready-to-paste method updates, ablation paragraphs, and verified multi-seed tables incorporating the four validated PGJ v2 improvements (`GCV-Ridge-Polar Stiefel`, `Uniform-Node SIGReg`, `Symmetric Bilevel P* + Bayes Fusion`, and the `Step-Matched BadView Factorial`).

---

## 1. Method Section Additions (Section 4)

### 4.1 Uniform-Marginal Epps–Pulley Regularization (replaces degree-weighted SIGReg)
> Because geometric PPR random walks sample start nodes proportionally to degree ($\pi_{\mathrm{deg}}(u) \propto d_u$), evaluating $\mathcal{L}_{\mathrm{SIGReg}}$ directly on random-walk batches pushes the *degree-weighted* embedding distribution toward $\mathcal{N}(0, I_k)$, creating a marginal mismatch ($D_S \neq D_T$) against Stage 2's uniform alignment over observed nodes. To match the Theorem 1 shared-marginal condition, we retain PPR walk pairs $(u, v) \sim \Pi_{\mathrm{PPR}}$ for the invariance loss while evaluating $\mathcal{L}_{\mathrm{SIGReg}}$ on a uniformly sampled batch of non-isolated observed nodes (`uniform_reg=True`). In addition, exploiting the even symmetry of the Epps–Pulley integrand on $[-5, 5]$ (where the $t = 0$ term vanishes identically) yields a $>2\times$ training speedup with zero numerical approximation.

### 4.2 Closed-Form GCV-Ridge-Polar Stiefel Alignment (replaces manual whitening & hard PCA truncation)
> Standard rectangular Stiefel Procrustes ($\mathrm{Polar}(S_A^\top T_A)$) ignores the covariance geometry of $T_A$: it suffers on anisotropic bag-of-FastText features unless whitening is toggled manually, and overfits in scarce-anchor high-dimensional regimes ($d \gg m$, e.g., WebKB). Conversely, hard PCA subspace truncation discards informative low-variance keywords. We unify both regimes via a single hyperparameter-free **GCV-Ridge-Polar Stiefel** projection: from the thin SVD $T_A = U_t \Sigma_t V_t^\top$, we solve $W(\lambda) = S_A^\top U_t\,\mathrm{diag}\!\big(\frac{\sigma_i}{\sigma_i^2 + \lambda}\big) V_t^\top$, select $\lambda^\star$ strictly on anchors $A$ in closed form via Generalized Cross-Validation ($\mathrm{GCV}(\lambda) = \mathrm{RSS}(\lambda) / (1 - \mathrm{df}(\lambda)/m)^2$, zero validation or test leakage), and project onto the Stiefel manifold via its polar SVD factor $Q = U_w V_w^\top$ ($Q Q^\top = I_k$). Dominant anisotropic directions ($\sigma_i^2 \gg \lambda^\star$) scale as $1/\sigma_i$ (automatic whitening), while noisy trailing directions ($\sigma_i^2 \ll \lambda^\star$) shrink smoothly toward zero without discarding rare predictive features.

### 4.1 / 4.3 Symmetric Bilevel Predictor $P^\star$
> For undirected heterophilic graphs, $K_S$ is symmetric and the Theorem 3 inner optimum $P^\star(F) = F^\top K_S F$ is symmetric. Enforcing $P^\star \leftarrow \frac{1}{2}(P^\star + {P^\star}^\top)$ with symmetric bidirectional MSE $\frac{1}{2}(\|P^\star z_u - z_v\|_2^2 + \|P^\star z_v - z_u\|_2^2)$ inside each batch removes asymmetric estimation variance on small heterophilic graphs.

---

## 2. Updated Homophilic Table 1 — All 5 TAGs (3 Seeds, `dim=128`, 500 Negatives)

Cold-Start New-to-Existing Mean Reciprocal Rank (**Pure / Bayes**). PGJ v2 outperforms PGJ v1 on **12/12 dataset–encoder configurations** across all five Text-Attributed Graphs:

| Dataset | Text Encoder | Text-Cosine | SIGReg v1 | SIGReg v2 (`Unif+GCV-RP`) | Spectral-PPR v1 | Spectral-PPR v2 (`GCV-RP`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| Cora | SBERT | 0.341 | 0.264 / 0.395 | **0.284 / 0.401** | 0.243 / 0.399 | **0.255 / 0.402** |
| Cora | RoBERTa | 0.344 | 0.277 / 0.403 | **0.317 / 0.416** | 0.247 / 0.410 | **0.272 / 0.416** |
| Cora | OpenAI emb-3 | 0.365 | 0.314 / 0.427 | **0.353 / 0.443** | 0.271 / 0.420 | **0.295 / 0.434** |
| CiteSeer | SBERT | 0.438 | 0.297 / 0.472 | **0.322 / 0.486** | 0.282 / 0.477 | **0.289 / 0.483** |
| CiteSeer | RoBERTa | 0.444 | 0.314 / 0.486 | **0.354 / 0.496** | 0.285 / 0.482 | **0.301 / 0.496** |
| WikiCS | SBERT | 0.233 | 0.364 / 0.419 | **0.432 / 0.458** | 0.393 / 0.441 | **0.412 / 0.466** |
| WikiCS | RoBERTa | 0.254 | 0.387 / 0.434 | **0.451 / 0.469** | 0.407 / 0.440 | **0.446 / 0.491** |
| PubMed | RoBERTa | 0.377 | 0.292 / 0.472 | **0.391 / 0.489** | 0.302 / 0.468 | **0.338 / 0.496** |
| PubMed | SBERT | 0.382 | 0.284 / 0.459 | **0.362 / 0.472** | 0.295 / 0.458 | **0.313 / 0.477** |
| PubMed | LLM2Vec (`llmicl`) | 0.314 | 0.261 / 0.423 | **0.402 / 0.460** | 0.278 / 0.414 | **0.350 / 0.476** |
| BookHis | RoBERTa | 0.369 | 0.320 / 0.424 | **0.401 / 0.511** | 0.355 / 0.414 | **0.397 / 0.503** |
| BookHis | SBERT | 0.314 | 0.284 / 0.382 | **0.361 / 0.461** | 0.334 / 0.395 | **0.352 / 0.450** |

*Scale highlight:* On the two largest graphs—19.7k-node **PubMed** and 41.6k-node **BookHis**—`SIGReg v2 (Unif+GCV-RP)` gains **+0.077 to +0.141 Pure MRR** (+27% to +54% relative) and **+0.013 to +0.087 Bayes MRR** over v1, surpassing `Spectral-PPR v2` in Pure MRR on all 5 configurations and in Bayes MRR on both BookHis encoders (**0.511** RoBERTa, **0.461** SBERT).

---

## 3. Updated Heterophilic Table 2 Rows (WebKB 5 Seeds; Amazon-ratings 3 Seeds)

Cold-Start New-to-Existing **MRR / ROC-AUC**:

| Dataset | Text-Cosine | Signed+$P_S$ v1 (Pure) | Signed+$P_S$ v2 (Pure) | Signed+$P_S$ v2 (Bayes) | Bilevel v1 (Pure) | Bilevel v2 (Sym+GCV-RP Bayes) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Wisconsin | 0.121 / 0.604 | 0.217 / 0.758 | 0.264 / 0.768 | **0.304** / 0.739 | 0.196 / 0.672 | **0.287 / 0.754** |
| Cornell | 0.129 / 0.871 | 0.167 / 0.615 | 0.191 / 0.619 | **0.232 / 0.819** | 0.185 / 0.656 | **0.212 / 0.835** |
| Texas | 0.104 / 0.605 | 0.191 / 0.681 | 0.244 / 0.679 | **0.322 / 0.718** | 0.188 / 0.653 | **0.240 / 0.688** |
| Amazon-ratings | 0.158 / 0.650 | 0.259 / 0.815 *(manual)* | 0.241 / **0.815** *(auto)* | 0.275 / 0.813 *(auto)* | — | — |

---

## 4. Reviewer-Proof Matched-Capacity `BadView-SSL` Ablation (Appendix / Section 5.2)

> To disentangle encoder capacity from view design in the Good-View vs. Bad-View comparison, we run a strict step-matched factorial (480 gradient steps per cell, identical SIGReg loss) crossing encoder architecture (`AnonGCN` over 7 anonymous degree/RWSE features vs. `EmbGCN` over learnable per-node embeddings vs. direct `EmbTable`) with view construction (same-node edge-drop/feature-mask corruptions vs. distinct linked-node PPR walks).

| Architecture & View (Exact 480 Steps) | Cora SBERT (MRR / AUC) | WikiCS SBERT (MRR / AUC) |
| :--- | :---: | :---: |
| `AnonGCN + BadView` (Original `BadView-SSL`) | 0.032 / 0.652 | 0.048 / 0.737 |
| `AnonGCN + GoodView` | 0.025 / 0.571 | 0.061 / 0.707 |
| `EmbGCN + BadView` (Matched capacity) | 0.147 / 0.804 | 0.201 / 0.862 |
| `EmbGCN + GoodView` (Matched capacity, `w=0.05`) | 0.153 / 0.816 | 0.131 / 0.799 |
| `EmbTable + GoodView (Uniform-Reg)` | **0.261 / 0.863** | **0.293 / 0.823** *(0.432 at 120 ep)* |

> Anonymous local features alone cannot identify global structural coordinates even with good views (0.025–0.061 MRR). Equipping `BadView-SSL` with learnable per-node embeddings (`EmbGCN + BadView`) closes roughly half the gap (4.2–4.6$\times$ gain to 0.147 on Cora and 0.201 on WikiCS), because edge-dropped GCN layers implicitly average distinct neighbor subsets. Nevertheless, removing GNN message passing and training direct per-node embeddings on good PPR views (`EmbTable + GoodView`) still outperforms the strongest matched-capacity `EmbGCN + BadView` by **1.5–1.8$\times$ at 480 steps** and **2.1$\times$ at full convergence** (0.432 vs. 0.201 on WikiCS).
