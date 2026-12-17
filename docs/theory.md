# Theoretical Foundations: Platonic Graph Alignment with JEPAs

This document formalizes the three theorems underpinning our paper, extending the spectral JEPA analysis of Balestriero and LeCun (arXiv:2610.39302) to attributed homogeneous graphs, cold-start inductive link prediction, and learned non-identity predictors for heterophilic graphs.

## Setup: Attributed Latent-Position Graphs

Let a finite latent world consist of $M$ relational states $\mathcal{Z} = \{1, \dots, M\}$ with positive marginal distribution $p(z) > 0$ and diagonal matrix $D = \mathrm{diag}(p)$. Each node $u$ in an attributed homogeneous graph $G = (V, E, X)$ has an unobserved latent state $z_u \in \mathcal{Z}$ observed through two separate modalities:
1. **Graph Topology (Modality $S$):** Positive structural views $(u, v) \sim \Pi_S$ (e.g., edges or multi-hop Personalized PageRank random walks), inducing normalized symmetric link operator $K_S = D^{-1/2} \Pi_S D^{-1/2}$ with eigenvalues $\lambda_1^{(S)}, \dots, \lambda_M^{(S)} \in [-1, 1]$.
2. **Node Attributes / Text (Modality $T$):** Positive semantic views $(x, x') \sim \Pi_T$, inducing normalized positive-pair operator $K_T = D^{-1/2} \Pi_T D^{-1/2}$ with eigenvalues $\lambda_1^{(T)}, \dots, \lambda_M^{(T)} \in [-1, 1]$.

Let $F_S = D^{1/2} H_S \in \mathbb{R}^{M \times k}$ denote the probability-weighted embedding matrix of a centered, whitened encoder $h_S: \mathcal{Z} \to \mathbb{R}^k$ satisfying $F_S^\top F_S = I_k$ (equivalently $\mathbb{E}_{z \sim p}[h_S(z) h_S(z)^\top] = I_k$), and similarly $F_T \in \mathbb{R}^{M \times k}$ for the text encoder.

---

## Theorem 1: Graph Platonic Alignment and View-Kernel Mismatch Bound

Suppose $f_S^\star$ and $f_T^\star$ minimize the whitened identity-predictor JEPA objective on $\Pi_S$ and $\Pi_T$ respectively, spanning the top-$k$ non-trivial algebraic eigenvectors $V_S, V_T \in \mathbb{R}^{M \times k}$ of $K_S$ and $K_T$. Assume the two-sided spectral gap $\delta_k = \lambda_k^{(S)} - \lambda_{k+1}^{(T)} > 0$ (or $\gamma_k = \lambda_k^{(S)} - \lambda_{k+1}^{(S)} > \|K_S - K_T\|_{\mathrm{op}}$). Then:

1. **Exact Platonic Convergence:** If $\Pi_S = \Pi_T$ and $\gamma_k > 0$, there exists a unique orthogonal matrix $Q^\star \in O(k)$ such that $Q^\star f_T^\star(x) = f_S^\star(u)$ for every node rendering state $z$.
2. **View-Kernel Mismatch Bound:** In general, the optimal orthogonal alignment error satisfies
   $$\min_{Q \in O(k)} \| V_S - V_T Q^\top \|_F \le \frac{\sqrt{2} \| K_S - K_T \|_F}{\delta_k} \quad \text{and} \quad \min_{Q \in O(k)} \| V_S - V_T Q^\top \|_F \le \frac{2\sqrt{2} \| K_S - K_T \|_F}{\gamma_k}.$$

*Proof sketch:* By Balestriero and LeCun (Section 2.1), whitened identity-predictor JEPAs solve $\max_{F^\top F = I_k} \mathrm{tr}(F^\top K_m F)$, whose unique optimal subspace under a spectral gap is the top-$k$ eigenspace $V_m$. Applying the Yu-Wang-Samworth (2015) variant of the Davis-Kahan $\sin\Theta$ theorem directly bounds the Procrustes distance $\min_{Q \in O(k)} \|V_S - V_T Q^\top\|_F \le \sqrt{2} \|\sin\Theta(V_S, V_T)\|_F \le \frac{\sqrt{2} \|K_S - K_T\|_F}{\delta_k}$.

---

## Theorem 2: Cold-Start Inductive Link Error Bound and Good vs. Bad Structural Views

### Part (a): Cold-Start Link Error Bound
Let $P_S \in \mathbb{R}^{k \times k}$ be any structural link operator in the latent structural space. For an observed node $u \in V_{\mathrm{obs}}$ with structural representation $s_u = f_S^\star(u)$ and an unseen zero-edge cold-start node $v \in V_{\mathrm{test}}$ with text $x_v$, define the oracle structural link score $L^\star(u, v) = \langle P_S f_S^\star(u), f_S^\star(v) \rangle$ and the Platonic cold-start score $\hat{L}_Q(u, v) = \langle P_S f_S^\star(u), Q f_T^\star(x_v) \rangle$.

Then the population root-mean-square cold-start link score error over $(u, v) \sim p \times p$ satisfies:
$$\sqrt{\mathbb{E}_{u, v}\!\left[\big(\hat{L}_Q(u, v) - L^\star(u, v)\big)^2\right]} = \| P_S (F_S^\top F_S)^{1/2} \|_F \text{ bound: } \le \|P_S\|_{\mathrm{op}} \cdot \sqrt{k} \cdot \mathrm{RMSE}_Q(f_S^\star, f_T^\star),$$
where $\mathrm{RMSE}_Q(f_S^\star, f_T^\star) = \sqrt{\mathbb{E}_v \|Q f_T^\star(x_v) - f_S^\star(v)\|_2^2} = \|V_S - V_T Q^\top\|_F$ for whitened embeddings ($F_S^\top F_S = I_k$), yielding the sharper exact identity:
$$\sqrt{\mathbb{E}_{u, v}\!\left[\big(\hat{L}_Q(u, v) - L^\star(u, v)\big)^2\right]} = \left\| P_S \big(V_S - V_T Q^\top\big)^\top \right\|_F \le \|P_S\|_{\mathrm{op}} \cdot \|V_S - V_T Q^\top\|_F.$$

*Proof:* Because $u$ and $v$ are drawn independently from $p$ and $\mathbb{E}_u[s_u s_u^\top] = I_k$,
$$\mathbb{E}_{u,v}\!\left[\langle P_S s_u, Q t_v - s_v \rangle^2\right] = \mathbb{E}_v\!\left[(Q t_v - s_v)^\top P_S \underbrace{\mathbb{E}_u[s_u s_u^\top]}_{I_k} P_S^\top (Q t_v - s_v)\right] = \mathbb{E}_v \|P_S^\top (Q t_v - s_v)\|_2^2 \le \|P_S\|_{\mathrm{op}}^2 \mathbb{E}_v \|Q t_v - s_v\|_2^2.$$
Combining with Theorem 1 bounds cold-start link error directly by $\|P_S\|_{\mathrm{op}} \frac{\sqrt{2} \|K_S - K_T\|_F}{\delta_k}$.

### Part (b): Good-View vs. Bad-View Graph SSL under Local Node Nuisance
Let each node $u$ carry a latent state $z_u \in \mathcal{Z}$ and an independent discrete local nuisance $\nu_u \in \mathcal{N}$ (representing local degree/feature noise).
* **Bad-View Graph SSL** pairs two random corruptions (edge-drop / feature-mask) of the *same* node $u$, retaining both $z_u$ (with factor $1$) and local nuisance $\nu_u$ (with retention factor $\beta_\nu \in (0, 1]$). Its positive-pair operator on $\mathcal{Z} \times \mathcal{N}$ is $K_{\mathrm{bad}} = I_{\mathcal{Z}} \otimes K_{\nu}$, whose nuisance modes have eigenvalue $\beta_\nu$. Whenever $\beta_\nu > \lambda_k^{(S)}$, the top-$k$ whitened eigenspace allocates $k_{\mathrm{nuis}} \ge 1$ dimensions purely to local nuisance $\nu_u$, reducing the world-explained fraction $\rho(f_S)$ by $k_{\mathrm{nuis}} / k$ and imposing an irreducible alignment error floor of $\sqrt{2 k_{\mathrm{nuis}}}$ against any text encoder that does not share node $u$'s structural corruption noise.
* **Good-View Structural JEPA** pairs two *distinct* linked nodes $(u, v) \sim \Pi_S$ whose local nuisances $(\nu_u, \nu_v)$ are independent. Its positive-pair operator on $\mathcal{Z} \times \mathcal{N}$ is $K_{\mathrm{good}} = K_S \otimes (\pi_\nu \pi_\nu^\top)$, whose non-trivial nuisance eigenvalues are identically $0$. Thus $k_{\mathrm{nuis}} = 0$ and the encoder devotes all $k$ dimensions to the latent graphon $\mathcal{Z}$.

---

## Theorem 3: Beyond Identity Predictors, Learned Linear Predictor $P_S$ for General (Homophilic and Heterophilic) Graphons

Directly resolving the open question stated in Section 2.1 of Balestriero and LeCun (arXiv:2610.39302), consider a general symmetric (possibly heterophilic or bipartite) graphon kernel $K_S$ with signed eigenvalues $\lambda_1, \dots, \lambda_M \in [-1, 1]$ ordered by magnitude $|\lambda_1| \ge |\lambda_2| \ge \dots \ge |\lambda_M|$.

1. **Identity-Predictor JEPA Collapses Heterophilic Signal:**
   Minimizing $\mathbb{E}_{(u,v) \sim \Pi_S} \|f_S(u) - f_S(v)\|_2^2 = 2k - 2\,\mathrm{tr}(F^\top K_S F)$ subject to $F^\top F = I_k$ selects only the top-$k$ *algebraic* (positive) eigenvectors of $K_S$. Any heterophilic link mode with $\lambda_i < 0$ is actively penalized and discarded, incurring an irreducible link-kernel reconstruction error of at least $\sqrt{\sum_{\lambda_i < 0} \lambda_i^2}$.

2. **Learned Linear Predictor $P_S$ Recovers the Full Signed Spectrum Up to Orthogonal Conjugation:**
   Consider the predictor-equipped whitened JEPA objective:
   $$\min_{F^\top F = I_k, \; P \in \mathbb{R}^{k \times k}} \mathcal{L}(F, P) = \mathbb{E}_{(u, v) \sim \Pi_S} \| P f_S(u) - f_S(v) \|_2^2.$$
   Expanding the expectation under whitening $\mathbb{E}[f_S(u) f_S(u)^\top] = \mathbb{E}[f_S(v) f_S(v)^\top] = I_k$ yields
   $$\mathcal{L}(F, P) = \|P\|_F^2 - 2\,\mathrm{tr}(P F^\top K_S F) + k.$$
   For any fixed $F$, the unique optimal predictor is $P^\star(F) = F^\top K_S F$ (or $F^\top K_S^\top F$ for directed/asymmetric graphs). Substituting $P^\star(F)$ back yields the reduced encoder objective:
   $$\min_{F^\top F = I_k} \left( k - \| F^\top K_S F \|_F^2 \right) \iff \max_{F^\top F = I_k} \| F^\top K_S F \|_F^2.$$
   By the Ky Fan / von Neumann trace inequality, $\|F^\top K_S F\|_F^2 \le \sum_{i=1}^k \lambda_i^2$, with equality if and only if $F^\star = V_{|k|} Q^\top$ spans the top-$k$ eigenvectors $V_{|k|}$ of $K_S$ **by largest magnitude $|\lambda_i|$** (recovering both positive homophilic and negative heterophilic modes simultaneously).

3. **Platonic Equivariance of the Predictor:**
   Under a spectral gap $|\lambda_k| > |\lambda_{k+1}|$, the solution $(F^\star, P^\star)$ is unique up to a single orthogonal rotation $Q \in O(k)$ acting jointly as
   $$F^\star \mapsto F^\star Q^\top, \qquad P^\star \mapsto Q P^\star Q^\top.$$
   Consequently, if a text JEPA recovers the same latent states up to rotation $Q$, the signed structural link predictor transfers directly to unseen zero-edge nodes via $\langle P_S^\star f_S(u), Q f_T(x_v) \rangle$ (New-to-Existing) and $\langle P_S^\star Q f_T(x_{v_1}), Q f_T(x_{v_2}) \rangle$ (New-to-New), solving cold-start link prediction on heterophilic graphs where raw text cosine similarity $\langle f_T(x_{v_1}), f_T(x_{v_2}) \rangle$ fails. For undirected graphs where $K_S = K_S^\top$, the population optimum $P^\star(F) = F^\top K_S F$ is symmetric; enforcing $P^\star \leftarrow \frac{1}{2}(P^\star + {P^\star}^\top)$ with symmetric bidirectional MSE $\frac{1}{2}(\|P^\star z_u - z_v\|_2^2 + \|P^\star z_v - z_u\|_2^2)$ inside differentiable bilevel training removes asymmetric finite-batch variance.

---

## Practical Extensions (PGJ v2): Bridging Theory Assumptions to Real TAGs

Three implementation refinements close gaps between the finite-world population theorems above and finite-sample Text-Attributed Graphs:

1. **Shared-Marginal Epps–Pulley Regularization (`uniform_reg=True`):** Theorem 1 assumes a shared marginal $D$ across modalities $S$ and $T$. Because geometric PPR random walks visit start nodes proportionally to degree ($\pi_{\mathrm{deg}}(u) \propto d_u$), applying $\mathcal{L}_{\mathrm{SIGReg}}$ to random-walk batches whitens the degree-weighted distribution instead of the uniform node distribution aligned in Stage 2 ($D_S \neq D_T$). Keeping PPR pairs for the invariance loss while evaluating $\mathcal{L}_{\mathrm{SIGReg}}$ on uniformly sampled non-isolated observed nodes aligns the structural marginal directly with $D_T$ and lifts cold-start MRR across both sparse citation graphs and dense encyclopedia graphs.
2. **Closed-Form GCV-Ridge-Polar Stiefel Alignment (`fit_gcv_ridge_aligner`):** Theorem 1 assumes two $k$-dimensional whitened spaces aligned by $Q \in O(k)$, whereas frozen text encoders in practice have $d \gg k$ (up to $d = 4096$), vary widely in spectral anisotropy (isotropic transformers vs. stopword-skewed FastText), and can have $d \gg m$ in scarce-anchor regimes (WebKB). Hard PCA truncation discards informative low-variance features, whereas unprojected ridge regression breaks the isotropic geometry of structural space. Solving ridge regression across all $d$ dimensions via thin SVD of $T_A = U_t \Sigma_t V_t^\top$,
   $$W(\lambda^\star) = S_A^\top U_t\,\mathrm{diag}\!\left(\frac{\sigma_i}{\sigma_i^2 + \lambda^\star}\right) V_t^\top,$$
   with $\lambda^\star$ chosen strictly on anchors $A$ via closed-form Generalized Cross-Validation ($\mathrm{GCV}(\lambda) = \mathrm{RSS}(\lambda) / (1 - \mathrm{df}(\lambda)/m)^2$), and projecting onto the Stiefel manifold via its polar SVD factor $Q = U_w V_w^\top$ ($Q Q^\top = I_k$), unifies automatic whitening of dominant anisotropic modes ($\sigma_i^2 \gg \lambda^\star \implies \sim 1/\sigma_i$) with smooth Tikhonov damping of trailing noise ($\sigma_i^2 \ll \lambda^\star \implies \to 0$) while preserving exact Stiefel orthogonality.
3. **Matched-Capacity View Controls (`train_matched_view_control`):** To separate Theorem 2(b)'s good-view vs. bad-view nuisance effect from encoder capacity (anonymous degree/RWSE features vs. learnable node embeddings), PGJ v2 evaluates a step-matched Architecture $\times$ View factorial (`AnonGCN`, `EmbGCN`, and `EmbTable` under identical SIGReg loss and gradient-step budgets).

