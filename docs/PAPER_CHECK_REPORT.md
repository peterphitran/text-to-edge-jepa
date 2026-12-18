# AI Paper Checking Report: Platonic Graph Alignment with JEPAs (PGJ v2)

> **Disclaimer:** Every finding in this report must be manually verified by the author. Automated regex checks and LLM reviews can produce both false positives and false negatives. Treat every item as a diagnostic lead to confirm against the compiled PDF and experimental logs.
>
> **Environment Note:** `pdflatex`, `xelatex`, and `pandoc` are not installed in this workspace container. Phase 1–6 checks were executed directly against the full LaTeX source (`paper/main.tex`, `paper/references.bib`, `paper/tables/*.tex`), all four high-resolution original figure PNGs (`paper/figs/fig1_alignment_law.png` through `fig4_main_comparison.png`), and live web searches for all 21 references. Final page-count, widow/orphan (`S.9`), and 100%-zoom compiled-PDF layout checks must be verified after compiling in Overleaf.

---

## 1. Summary

| Phase | 🔴 FAIL | 🟡 WARN | 🟢 PASS | 🔵 INFO |
| :--- | :---: | :---: | :---: | :---: |
| Phase 2: Python Automated Checks (`scripts/check_paper_zlab.py`) | 0 *(1 regex FP resolved in Phase 3)* | 15 | 27 | 1 |
| Phase 3: LLM Content, Language, Visual & Consistency Review | 7 | 8 | 14 | 2 |
| Phase 4: Section-by-Section Holistic Review | — | — | — | 8 sections reviewed |
| Phase 5: Live Web Reference Verification (21 entries) | 1 | 4 | 16 | 0 |
| **Total Unique Actionable Issues** | **8** | **22** | **57** | **3** |

### All 🔴 FAIL Items (Must Fix)

1. **🔴 FAIL [Data/Arithmetic — Section 4.3]:** Search: `"SIGReg-JEPA outperforms anonymous BadView-SSL by 2.9 to 13.7$\times$ in pure MRR"` — Across the 16 public rows in `paper/tables/tab1_main.tex`, the true min/max pure MRR ratio is **2.9x** (BookHis SBERT: `0.361 / 0.125 = 2.89x`) to **13.1x** (Cora OpenAI emb-3: `0.353 / 0.027 = 13.07x`), not `13.7x`.
2. **🔴 FAIL [Data/Arithmetic — Section 4.2]:** Search: `"and in Bayes MRR on 7 of 16 rows"` — Direct comparison of `SIGReg v2 (Bayes)` versus `Spectral-PPR v2 (Bayes)` in `paper/tables/tab1_main.tex` shows SIGReg v2 matches or exceeds Spectral-PPR v2 on **8 of 16 rows** (Cora OpenAI-3, Cora RoBERTa tie, CiteSeer OpenAI-3, CiteSeer RoBERTa tie, CiteSeer SBERT, CiteSeer LLM2Vec, BookHis RoBERTa, BookHis SBERT), not 7 of 16.
3. **🔴 FAIL [Table-Prose Mismatch — Section 4.2]:** Search: `"CiteSeer with Platonic-Wiki-BERT is the only configuration out of 20 where Sup-MLP-Link edges ahead (0.224 versus 0.218)"` — `paper/tables/tab1_main.tex` contains **18 rows** and omits `CiteSeer Platonic-Wiki-BERT` (and `PubMed`/`BookHis` Platonic-Wiki-BERT). Clarify that 20 refers to an extended 5-dataset sweep (or add the missing CiteSeer Platonic-Wiki-BERT row to Table 1 or Appendix).
4. **🔴 FAIL [Figure-Table Data Mismatch — Figure 1]:** `paper/figs/fig1_alignment_law.pdf` (`Search: "figs/fig1_alignment_law.pdf"`) still plots **PGJ v1** Pure MRR values (`SIGReg-JEPA` WikiCS squares around `0.42–0.43`), whereas Table 1 and Figure 4 report **PGJ v2** (`SIGReg v2` WikiCS Pure MRR up to `0.497`). Either recompute the 60-configuration alignment-law plot with PGJ v2 or state explicitly in the caption that Figure 2 (`fig1_alignment_law.pdf`) displays the v1 alignment-law sweep.
5. **🔴 FAIL [Figure Font Standard — ZLab Figure Guide]:** `paper/figs/fig1_alignment_law.pdf`, `fig2_theory_verification.pdf`, and `fig3_anchor_scaling.pdf` all use **serif fonts** (DejaVu Serif), violating the ZLab Figure Guide's top rule (*"Please use Arial (or Helvetica) for all text in figures. Do not use serif fonts in figures in any case"*), and visually clashing with sans-serif `fig4_main_comparison.pdf`.
6. **🔴 FAIL [Figure 2 Legend Collision & Raw ASCII Math — ZLab Figure Guide]:** `paper/figs/fig2_theory_verification.png` (`Search: "figs/fig2_theory_verification.pdf"`) has (a) legend box in Panel (c) overlapping the `Text-Cosine` and `Identity-Predictor JEPA` curves around `h = 0.40–0.55`, (b) literal ASCII strings `beta`, `rho`, `lambda_k`, `P_S`, `P*(Z)` instead of LaTeX math symbols, and (c) legend threshold rounded to `0.14` while the caption and body text state `0.135`.
7. **🔴 FAIL [Figure 3 Legend Overlap & Naming — ZLab Figure Guide & T.3]:** `paper/figs/fig3_anchor_scaling.png` (`Search: "figs/fig3_anchor_scaling.pdf"`) has (a) Panel (a) legend overlapping the dashed `Text-Cosine (LLM2Vec)` reference line and (b) Panel (b) legend writing `Cora (OpenAI text-emb-3)` instead of `OpenAI emb-3` (inconsistent with Table 1 and prose).
8. **🔴 FAIL [Published Reference Available — ZLab C.4]:** `paper/references.bib` (`Search: "skenderi2024graphjepa"`) cites `arXiv preprint arXiv:2309.16014 (2024)`, whereas the paper was **published in Transactions on Machine Learning Research (TMLR), 2025** (`https://mlanthology.org/tmlr/2025/skenderi2025tmlr-graphlevel/`).

### Summary of All 🟡 WARN Items (Should Fix)

- **Structure & Paragraphs:** Abstract is 258 words (~16–18 single-column lines; target <=15 lines, `S.3`); two body paragraphs exceed 150 words (`"Our experiments across 285 synthetic graphon worlds..."` and `"Four concrete boundaries define the scope..."`, `S.2`); two brief lead-in paragraphs in Section 3 (`"Given an observed graph..."`, `"We instantiate two topology-only..."`) are <3 lines (`S.2`).
- **Visuals & Diagrams:** No conceptual teaser/overview diagram illustrating Good Views vs. Bad Views and the 3-stage PGJ v2 pipeline (ZLab Figure Guide: *Diagrams & Teasers*); `fig1_alignment_law.png` prints literal ASCII `Spearman rho = 0.846` instead of `$\rho$`; `fig1` and `fig2` filenames are swapped relative to appearance order (`fig2_theory_verification.pdf` is Figure 1, `fig1_alignment_law.pdf` is Figure 2).
- **Terminology (`T.1`):** `MSE` (`Search: "MSE invariance"`), `ROC-AUC` (`Search: "ROC-AUC"` in Figure 1 caption), and `Mutual-10NN` (`Search: "Mutual-10NN"`) are used before being spelled out or operationally defined.
- **Bibliography (`C.4`, `C.10`):** Only 21 references (ZLab `C.10` expects 60+ for a conference submission; missing primary dataset, encoder, and theory citations); `huh2024platonic` omits `"Position: "` from its published ICML 2024 title; `wang2025generalization` omits `"Peter"` from `"Wang, Haoyu Peter"`; missing diacritics on `R\'emi Munos`, `Petar Veli\v{c}kovi\'c`, and `Gabriel Peyr\'e`.
- **Reproducibility & Experimental Scope:** Appendix B lists ranges (`120--140 epochs`, `M = 128--256`) rather than exact per-dataset values; Table 1 mixes v1 baseline columns (`Sup-MLP`, `BadView-SSL`) with v2 PGJ columns without noting in the caption that identical `Text-Cosine` scores verify identical splits and negative pools; no wall-clock/memory table comparing Spectral-PPR vs. SIGReg-JEPA v2 vs. GCV-Ridge-Polar; GraphSAGE-ColdStart and Cold-Brew (`Text-kNN-Struct`) are quoted on only one dataset each in prose instead of a full comparison table.

---

## 2. Phase 2 Results: Python Automated Checks

Executed via `scripts/check_paper_zlab.py` against `paper/main.tex`, `paper/references.bib`, and `paper/tables/*.tex`.

### Project Hygiene
- 🟢 PASS **[P.3/P.5]** Single root `.tex` file named `main.tex`.
- 🟢 PASS **[A.6/SUB.8]** Zero LaTeX comment lines in `paper/main.tex`.

### Structure
- 🟡 WARN **[S.3]** Search: `"\begin{abstract}"` — Abstract is 258 words (~16–18 single-column lines); trim 25–35 words to stay comfortably under 15 lines.
- 🟢 PASS **[S.1]** Related Work is placed after Experiments and immediately before Conclusion.
- 🟢 PASS **[S.4]** Zero `\subsubsection` commands; all main-body section and subsection titles are 1–4 words.
- 🟢 PASS **[S.11]** No main-body section contains a lone subsection.

### Paragraph Length
- 🟡 WARN **[S.2]** Search: `"Our experiments across 285 synthetic graphon worlds and nine real"` — ~159 words (~12 lines in two-column layout); split into two focused paragraphs.
- 🟡 WARN **[S.2]** Search: `"Four concrete boundaries define the scope of these results. First,"` — ~170 words (~13 lines in two-column layout); split into two paragraphs (negative controls vs. architectural/methodological scope).
- 🟡 WARN **[S.2]** Search: `"Given an observed graph $G_{\mathrm{obs}} = (V_{\mathrm{obs}}, E_{\mathrm{obs}})$ and frozen"` — 23 words (<3 lines); can stay as a short bridge or merge with the start of Section 3.1.
- 🟡 WARN **[S.2]** Search: `"We instantiate two topology-only good-view structural encoders on $G_{\mathrm{obs}}$ without"` — 17 words (<3 lines); merge into the first `\paragraph{}` or expand slightly.
- 🔵 INFO **[S.2 False Positives Filtered]** Seven short-paragraph warnings from the regex script corresponded to prose immediately before/after display equations (`\[...\]` / `\begin{equation}`) within a single continuous paragraph; those are NOT separate short paragraphs.
- 🟢 PASS **[AP.6]** All four paragraphs in Appendix B (`Implementation Details and Hyperparameters`) are well-proportioned (55–115 words each).

### Citations & Bibliography
- 🟢 PASS **[C.6]** Every `\citep` and `\citet` has leading whitespace.
- 🟢 PASS **[C.1]** All multi-paper citations are chronologically ordered; zero true `\citep`-as-subject errors (the automated regex flagged `Search: "\citep{huh2024platonic,balestriero2026prh} shows"`, which Phase 3 verified is a false positive because removing the citation leaves the grammatically complete sentence `"Recent theory proving the Platonic Representation Hypothesis shows..."`).
- 🟢 PASS **[C.2/C.7]** Related Work uses three concise `\paragraph{}` blocks.
- 🟢 PASS **[C.11]** Zero duplicate keys across 21 BibTeX entries; 21/21 cited.
- 🟢 PASS **[C.4]** All conference entries use 4-letter abbreviations (`ICML`, `CVPR`, `NeurIPS`, `ICLR`, `KDD`) with no volume/number/pages clutter.
- 🟡 WARN **[C.10]** Search: `"references.bib"` — 21 references total versus ZLab target of 60+.

### Language, Terminology, Tables & Figures (Programmatic)
- 🟢 PASS **[L.9/L.7/L.2/L.5/L.10/L.3]** Zero em dashes (`---`), zero contractions, zero AI-cliché/promotional words, zero uncited `"commonly assumed"` claims, restrained `which` usage (3 occurrences).
- 🟡 WARN **[T.1]** Search: `"MSE invariance"` — spell out `"mean squared error (MSE)"` on first use.
- 🟡 WARN **[T.1]** Search: `"ROC-AUC"` — first used in Figure 1 caption without spelling out `"receiver operating characteristic area under the curve (ROC-AUC)"`.
- 🟡 WARN **[T.1]** Search: `"Mutual-10NN"` — define operationally on first use (average fraction of shared top-10 nearest neighbors between structural and text spaces).
- 🟢 PASS **[FG-Format/Tables/Refs/Order]** All four `\includegraphics` calls load vector `.pdf` files, all four tables have zero vertical lines, all 9 floats/algorithms are referenced, and figure reference order matches float order.
- 🔵 INFO **[FG-Caption]** No explicit `\captionsetup{font=footnotesize}`; `icml2026.sty` sets caption formatting automatically (verify at 100% zoom in Overleaf).

---

## 3. Phase 3 Results: Exhaustive LLM Review (Content, Language, Visuals, Layout)

### 3.1 Content & Numerical Consistency Audit
- **🔴 FAIL [Ratio Arithmetic]:** Search: `"SIGReg-JEPA outperforms anonymous BadView-SSL by 2.9 to 13.7$\times$ in pure MRR"` — Exact ratios across the 16 public Graph-COM rows in `tab1_main.tex` span `2.89x` (BookHis SBERT: `0.361 / 0.125`) to `13.07x` (Cora OpenAI emb-3: `0.353 / 0.027`). Fix `13.7` to `13.1`.
- **🔴 FAIL [Win-Count Arithmetic]:** Search: `"matches or exceeds Spectral-PPR v2 in Pure MRR on 14 of 16 rows and in Bayes MRR on 7 of 16 rows"` — Pure MRR count `14 of 16` is exact, while Bayes MRR count is **8 of 16** (Cora OpenAI-3 `0.443 > 0.434`, Cora RoBERTa `0.416 = 0.416`, CiteSeer OpenAI-3 `0.521 > 0.512`, CiteSeer RoBERTa `0.496 = 0.496`, CiteSeer SBERT `0.486 > 0.483`, CiteSeer LLM2Vec `0.485 > 0.484`, BookHis RoBERTa `0.511 > 0.503`, BookHis SBERT `0.461 > 0.450`). Fix `7 of 16` to `8 of 16`.
- **🔴 FAIL [Row-Count Mismatch]:** Search: `"CiteSeer with Platonic-Wiki-BERT is the only configuration out of 20 where Sup-MLP-Link edges ahead (0.224 versus 0.218)"` — Table 1 (`paper/tables/tab1_main.tex`) displays **18 rows** and omits CiteSeer Platonic-Wiki-BERT. Either include CiteSeer Platonic-Wiki-BERT in Table 1 / an appendix table or state clearly that 20 refers to the full extended benchmark including two additional Platonic-Wiki-BERT runs omitted from Table 1 for space.
- **🟡 WARN [Cross-Harness Transparency in Table 1]:** Search: `"Cold-start New-to-Existing link prediction Mean Reciprocal Rank"` in `paper/tables/tab1_main.tex` — `Sup-MLP` and `BadView-SSL` columns come from the v1 harness while `SIGReg v2` and `Spectral-PPR v2` come from the v2 harness. Because `Text-Cosine` matches identically to 3 decimal places on all 16 rows, the splits and 500-negative pools are identical; stating this explicitly in the caption eliminates reviewer suspicion of cross-run drift.
- **🟡 WARN [Reproducibility Precision in Appendix B]:** Search: `"120--140 epochs (100 epochs on 41.6k-node BookHis), SIGReg weight $0.05$, $M = 128$--$256$ random unit slices"` — Specify exact per-dataset epoch counts (120 on Cora/CiteSeer/WikiCS, 140 on PubMed, 100 on BookHis) and slice counts (`M = 128` for the v2 multi-seed sweep, `M = 256` for the v1 runner).
- **🟡 WARN [Equation Spacing & Notation]:** Search: `"P^\star(Z) = \tfrac{1}{2}(\tilde{P}(Z) + \tilde{P}(Z)^\top)"` — Theorem 3 defines $P^\star(F)$ for the population kernel, while Section 3.1 defines $P^\star(Z)$ as the symmetrized finite-batch ridge estimator; add a brief clause clarifying that symmetry holds automatically in the population limit because $K_S$ is symmetric, whereas finite mini-batch noise breaks exact symmetry unless symmetrized.

### 3.2 Visual Inspection of Original High-Resolution Figures (ZLab Figure Guide)
Every original figure PNG in `paper/figs/` was inspected directly:

1. **Figure 1 (`paper/figs/fig2_theory_verification.png`, referenced as `fig:theory`):**
   - **🔴 FAIL [Font]:** Uses serif font (`DejaVu Serif`) instead of Arial/Helvetica.
   - **🔴 FAIL [Legend Overlap]:** Panel (c) legend box sits directly over the `Text-Cosine` and `Identity-Predictor JEPA` lines at `h = 0.40–0.55`. Move the legend cleanly outside below the axes or into the upper-center whitespace (`y > 0.72`).
   - **🔴 FAIL [ASCII Math & Rounding]:** Panel (b) uses literal ASCII `beta`, `rho`, and `Threshold beta = lambda_k (0.14)` (whereas body text and caption state `0.135`); Panel (c) uses literal `P_S` and `P*(Z)`. Render all symbols in LaTeX math mode (`$\beta$`, `$\rho$`, `$\lambda_k = 0.135$`, `$P_S$`, `$P^\star(Z)$`).
   - 🟢 PASS: Clean landscape panel aspect ratios, readable log-log ticks in Panel (a), sharp step transition in Panel (b), vector PDF format.
2. **Figure 2 (`paper/figs/fig1_alignment_law.png`, referenced as `fig:alignment_law`):**
   - **🔴 FAIL [v1 vs. v2 Data Mismatch]:** Plots PGJ v1 Pure MRR values (`SIGReg-JEPA` WikiCS squares top out near `0.43`), conflicting with Table 1 and Figure 4 where PGJ v2 `SIGReg v2` reaches `0.495–0.497`. Update with PGJ v2 points or explicitly label as the v1 alignment-law sweep in the caption.
   - **🔴 FAIL [Font]:** Uses serif font instead of Arial/Helvetica.
   - **🟡 WARN [ASCII Math]:** Annotation box prints literal `Spearman rho = 0.846` instead of `$\rho = 0.846$`.
   - 🟢 PASS: Excellent landscape aspect ratio, clean grid, well-separated colorblind-friendly palette, zero legend collision.
3. **Figure 3 (`paper/figs/fig4_main_comparison.png`, referenced as `fig:main_bars`):**
   - 🟢 PASS [Font & Style]: Clean sans-serif typography, sharp rectangular bars, outside legends with zero data overlap, round y-axis ticks (`0.0, 0.1, ..., 0.6`), all 16 Graph-COM configs + 3 WebKB graphs matching Table 1 and Table 2 identically.
   - 🟡 WARN [Font Size at Full Page Width]: In Panel (b), the 16 row labels (`7.6pt`) and `+delta` annotations (`7.2pt`) are crisp at 100% zoom on a 16.5-inch canvas, which scales to ~`6.5pt` when shrunk to a 6.75-inch ICML `\textwidth` — increase figsize font sizes by ~20% (or reduce `figsize` width to `13.5` inches so scaling is closer to 1:1!) so printed text matches caption size (`8–9pt`).
4. **Figure 4 (`paper/figs/fig3_anchor_scaling.png`, referenced as `fig:anchors`):**
   - **🔴 FAIL [Font]:** Uses serif font instead of Arial/Helvetica.
   - **🔴 FAIL [Legend Overlap & Naming]:** Panel (a) legend overlaps the `Text-Cosine (LLM2Vec)` dashed line (`y = 0.319`); Panel (b) legend writes `Cora (OpenAI text-emb-3)` instead of `Cora (OpenAI emb-3)`. Move Panel (a) legend to upper-left above `0.33` or below the x-axis.
   - 🟢 PASS: Clear error bars, landscape aspect ratio, round y-axis ticks.
5. **Overall Paper Visual Rhythm (ZLab Figure Guide):**
   - **🟡 WARN [Missing Method/Teaser Diagram]:** No conceptual pipeline diagram illustrating Good Views (distinct PPR nodes) vs. Bad Views (same-node corruptions) and the 3-stage PGJ v2 flow on Page 1–2. Adding one clean side-by-side diagram would immediately satisfy ZLab's *"Express your core idea in one simple figure"* guideline.
   - **🟡 WARN [Filename-Number Drift]:** `fig2_theory_verification.pdf` renders as Figure 1, `fig1_alignment_law.pdf` as Figure 2, `fig4_main_comparison.pdf` as Figure 3, and `fig3_anchor_scaling.pdf` as Figure 4. Renaming files to match rendered figure order prevents confusion during Overleaf edits.

### 3.3 Caption Grammar & Clarity Audit (`SUB.1`)
- All 4 figure captions and 4 table captions were checked sentence by sentence:
  - 🟢 PASS: Zero typos or grammatical errors in any caption.
  - 🟡 WARN (`tab2_heterophilic.tex`, `Search: "0.615 to 0.819--0.835"`): Clear, but specify `"Cornell ROC-AUC (0.615 in v1 to 0.819 for Signed+$P_S$ v2 and 0.835 for Bilevel+$P^\star$ v2)"` so a reader scanning only Table 2 sees which method achieved `0.835`.
  - 🟡 WARN (`fig1_alignment_law.pdf`, `Search: "(dataset, text, structure)"`): Use italicized math `(\text{dataset}, \text{text}, \text{structure})` or plain `"dataset, text encoder, and structural encoder"` rather than raw parenthesized words.

---

## 4. Phase 4 Results: Section-by-Section Holistic Review (ICML Reviewer Lens)

### 4.1 Abstract
- **Weaknesses (ranked):**
  1. Slightly dense (258 words, ~16–18 single-column lines): packs four dataset MRRs, WebKB percentages, anchor fraction, and cross-graph retention into the final two sentences (`Search: "reaching 0.564 MRR on WikiCS"`). Trimming ~30 words will sharpen impact (`S.3`).
  2. Mentions `"64/64 monotonic gains"` before explaining what the 64 pairs are (16 configurations x 2 structural encoders x Pure/Bayes). Replace with `"improves both pure and Bayesian cold-start MRR on all 16 public configurations for both neural and spectral encoders"`.
- **Strengths:**
  1. Crisp problem-mechanism-evidence arc with zero hype.
  2. Honest inclusion of the matched-capacity control right alongside the main gains.

### 4.2 Section 1: Introduction
- **Weaknesses (ranked):**
  1. The final paragraph (`Search: "Our experiments across 285 synthetic graphon worlds"`) runs 159 words and repeats almost all headline numbers just stated in the abstract; split into two shorter paragraphs and keep the intro summary conceptual with only 1–2 anchor numbers.
  2. Missing a Page 1–2 teaser diagram contrasting bad-view same-node SSL vs. decoupled good-view Platonic alignment.
- **Strengths:**
  1. Directly motivates strict zero-edge cold start without generic AI filler.
  2. Clearly states the three concrete gaps solved beyond \citet{balestriero2026prh} (marginal matching, automatic alignment geometry, heterophily).

### 4.3 Section 2: Theoretical Analysis
- **Weaknesses (ranked):**
  1. **Score RMSE vs. ranking gap:** Theorem 2(a) bounds population $\mathrm{RMSE}_{\mathrm{cold}}$ of inner-product scores, whereas empirical evaluation uses ranking metrics (MRR, Hits@10, ROC-AUC). Add 2 sentences in Section 2.2 noting that ranking metrics are monotone in signal-to-noise separation when score noise is bounded, while acknowledging exact MRR bounds remain an open step.
  2. **Finite discrete latent world assumption:** Real text-attributed graphs have continuous semantic manifolds and heavy-tailed degree distributions ($D_S \neq D_T$). Briefly note in Section 2.1 that finite-state $D$ is an analytical idealization whose degree-marginal mismatch on real power-law graphs directly motivates uniform-node regularization in Section 3.1.
  3. **No finite-sample anchor bound:** Theorem 1 assumes population Procrustes on $V_S, V_T$, whereas Section 3.2 motivates GCV-Ridge-Polar from finite-sample overfitting when $d > m$ (WebKB). A brief remark connecting finite-sample variance $O(kd/m)$ to ridge shrinkage would bridge Sections 2 and 3 tightly.
- **Strengths:**
  1. Theorems 1–3 are clean, self-contained, and rigorously proved in Appendix A.
  2. Immediate numerical verification (285 worlds, 0 violations, exact nuisance threshold $\lambda_k = 0.135$, SBM heterophily sweep) builds high reviewer trust before real datasets.

### 4.4 Section 3: Method
- **Weaknesses (ranked):**
  1. **Missing complexity & runtime analysis:** Section 3.1 claims SIGReg-JEPA scales linearly in edges and Section 3.2 claims primal/dual Gram `eigh` scales to 4,096 dimensions in seconds, yet no complexity formula ($O(|E| k + T B M k)$ vs. Lanczos $O(|E| k \cdot \text{iter})$, $O(\min(m, d)^2 \max(m, d))$ for Gram GCV) or wall-clock table is included.
  2. **Post-training propagation step hidden in Appendix B:** Appendix B mentions `"followed by one regularized degree-smoothed propagation step on G_obs"` for SIGReg-JEPA, which is omitted from Section 3.1 and Algorithm 1 (`Search: "one regularized degree-smoothed propagation step"`). Mention it briefly in Section 3.1 so Algorithm 1 is 100% faithful to the code.
  3. **Short bridge paragraphs:** Two 1-sentence paragraphs (`"Given an observed graph..."`, `"We instantiate two topology-only..."`) break rhythm slightly.
- **Strengths:**
  1. Every v2 component (`uniform_reg`, half-domain Epps-Pulley symmetry, closed-form GCV-Ridge-Polar, symmetric bilevel $P^\star$, Bayesian degree fusion) is motivated by a concrete failure mode before giving its formula.
  2. Zero-leakage discipline (anchors-only GCV, $V_{\mathrm{obs}}$-only calibration moments, validation-only $\tau_0$) is completely airtight.

### 4.5 Section 4: Empirical Studies
- **Weaknesses (ranked):**
  1. **Arithmetic & row-count mismatches (🔴 FAILs #1–3 above):** Fix `13.7x -> 13.1x`, `7 of 16 -> 8 of 16`, and the `"out of 20"` vs. 18-row Table 1 discrepancy.
  2. **Limited baseline breadth on GraphSAGE / Cold-Brew / GNN-SSL:** GraphSAGE-ColdStart (`0.110` on WikiCS SBERT) and Cold-Brew-style `Text-kNN-Struct` (`0.289` on Cora) are mentioned only as single-number parentheticals in Section 4.2 (`Search: "0.110 MRR on SBERT"`). Reviewers will ask for a compact multi-dataset table (at least across Cora, CiteSeer, WikiCS) in the appendix plus a comparison to a standard text-input BGRL/GraphMAE baseline.
  3. **Missing component-wise ablation table in main/appendix:** PGJ v2 changes two things simultaneously on homophilic TAGs (`uniform_reg` + `GCV-Ridge-Polar`). Adding a small 2x2 ablation table (already computed in our verified Qualia tables `C-31cba0f60395` and `C-c1f330967c91`!) showing `v1` vs. `+Uniform-Reg` vs. `+GCV-RP` vs. `+Both` (and showing why hard PCA cap and raw unprojected GCV-Ridge fail) would make the empirical case airtight for ICML reviewers!
  4. **Figure 1 (`fig1_alignment_law.pdf`) v1-vs-v2 mismatch (🔴 FAIL #4):** Must be reconciled with PGJ v2 Table 1.
- **Strengths:**
  1. Exhaustive 16-configuration multi-seed coverage across 5 TAGs up to 41.6k nodes (64/64 monotonic improvements) + 4 heterophilic benchmarks + anchor scaling + cross-graph transfer.
  2. Section 4.3 (`Capacity Versus View Control`) proactively addresses the sharpest possible reviewer critique (anonymous-GCN confound) with an exact 480-step controlled factorial.

### 4.6 Section 5: Related Work
- **Weaknesses (ranked):**
  1. **Citation breadth (`C.10`):** Covers 21 papers well, but omits key graph-text / TAG link-prediction and heterophilic spectral papers (e.g., LinkBERT/TAG benchmarks, H2GCN/FAGCN/GPR-GNN for signed/heterophilic spectra, DeepWalk/Node2Vec/PPR embeddings, DGI/GRACE/CCA-SSG, Procrustes Schönemann 1966, Epps & Pulley 1983).
  2. Could explicitly contrast Platonic Graph Alignment with multimodal graph-text contrastive pretraining (e.g., GraphCLIP / G2P2), explaining why PGJ needs zero joint backpropagation or negative sampling.
- **Strengths:**
  1. Ideal placement before Conclusion (`S.1`), crisp 3-paragraph `\paragraph{}` structure (`C.2`, `C.7`), clear differentiation in every paragraph.

### 4.7 Section 6: Conclusion and Discussion
- **Weaknesses (ranked):**
  1. The second paragraph (`Search: "Four concrete boundaries define the scope"`) is 170 words (~13 lines); split into two focused paragraphs (Failure Cases: Roman-empire & unpaired symmetry; Methodological Scope: matched-capacity attribution & transductive/warm-start limits).
- **Strengths:**
  1. Goes well beyond the abstract (`S.8`) with real negative controls (`Roman-empire`), honest attribution of the matched-capacity control, and three concrete, testable open directions.

### 4.8 Appendix (Proofs + Implementation Details)
- **Weaknesses (ranked):**
  1. Appendix B (`Search: "120--140 epochs"`) uses ranges rather than exact per-dataset hyperparameters and omits the exact `GCV` runtime comparison and component ablation table.
  2. Proof of Theorem 3 Part 2 (`Search: "By Cauchy's interlacing"`) is mathematically sound, though citing Fan's / Ky Fan's singular-value interlacing inequality for orthogonal compression $F^\top K_S F$ (since singular values of a compression of a Hermitian matrix are bounded by $|\lambda_i|$) is slightly more precise than "Cauchy's interlacing and von Neumann's trace inequality."
- **Strengths:**
  1. Complete, self-contained, clean proofs of all three theorems with zero handwaving.
  2. Appendix B is cleanly structured into four readable `\paragraph{}` blocks (`AP.6`).

---

## 5. Phase 5 Results: Live Web Reference Verification (21/21 Entries)

Every single entry in `paper/references.bib` was verified via live web search (zero reliance on memory). **0 fabricated or non-existent papers found (`C.13` PASS).**

| # | BibTeX Key | Status | Verification Finding & URL |
| :-: | :--- | :---: | :--- |
| 1 | `balestriero2026prh` | 🟢 PASS | Verified exact title, authors (Randall Balestriero, Yann LeCun), arXiv:2610.39302 (Oct 2026). [arXiv](https://arxiv.org/abs/2610.39302) |
| 2 | `balestriero2026platonicreasoning` | 🟢 PASS | Verified exact title, authors (Randall Balestriero, Yann LeCun), arXiv:2611.41696 (Nov 2026). [arXiv](https://arxiv.org/abs/2611.41696) |
| 3 | `huh2024platonic` | 🟡 WARN | Exists at ICML 2024, exact published title is *"Position: The Platonic Representation Hypothesis"*. [PMLR v235](https://proceedings.mlr.press/v235/huh24a.html) |
| 4 | `lecun2022path` | 🟢 PASS | Verified exact title, author (Yann LeCun), OpenReview 2022. [OpenReview](https://openreview.net/pdf?id=BZ5a1r-kVsf) |
| 5 | `assran2023ijepa` | 🟢 PASS | Verified exact title, all 8 authors, CVPR 2023. [CVF OpenAccess](https://openaccess.thecvf.com/content/CVPR2023/html/Assran_Self-Supervised_Learning_From_Images_With_a_Joint-Embedding_Predictive_Architecture_CVPR_2023_paper.html) |
| 6 | `skenderi2024graphjepa` | **🔴 FAIL** | **Published version exists!** Update from `arXiv:2309.16014 (2024)` to **TMLR (2025)** (`journal = {TMLR}`, `year = {2025}`; update key or keep key + update year/journal). [ML Anthology TMLR 2025](https://mlanthology.org/tmlr/2025/skenderi2025tmlr-graphlevel/) |
| 7 | `wang2025generalization` | 🟡 WARN | Verified at ICML 2025; published first author name is `Wang, Haoyu Peter` (not `Wang, Haoyu`). [PMLR v267](https://proceedings.mlr.press/v267/wang25bq.html) |
| 8 | `hamilton2017graphsage` | 🟢 PASS | Verified exact title, authors (William L. Hamilton, Rex/Zhitao Ying, Jure Leskovec), NeurIPS 2017. [NeurIPS](https://proceedings.neurips.cc/paper_files/paper/2017/hash/5dd9db5e033da9c6fb5ba83c7a7ebea9-Abstract.html) |
| 9 | `zheng2022coldbrew` | 🟢 PASS | Verified exact title, all 6 authors, ICLR 2022. [ICLR 2022](https://www.iclr.cc/virtual/2022/poster/7094) |
| 10 | `zhang2018seal` | 🟢 PASS | Verified exact title, authors (Muhan Zhang, Yixin Chen), NeurIPS 2018. [NeurIPS](https://proceedings.neurips.cc/paper/2018/hash/53f0d7c537d99b3824f0f99d62ea2428-Abstract.html) |
| 11 | `chamberlain2023buddy` | 🟢 PASS | Verified exact title, all 8 authors, ICLR 2023 (Oral). [OpenReview](https://openreview.net/forum?id=m1oqEOAozQU) |
| 12 | `thakoor2022bgrl` | 🟡 WARN | Verified exact title, authors, ICLR 2022; add LaTeX accents to `R\'emi Munos` and `Petar Veli\v{c}kovi\'c`. [ICLR 2022](https://iclr.cc/virtual/2022/poster/6390) |
| 13 | `hou2022graphmae` | 🟢 PASS | Verified exact title, all 7 authors, KDD 2022. [ACM DL](https://dl.acm.org/doi/10.1145/3534678.3539321) |
| 14 | `li2023maskgae` | 🟢 PASS | Verified exact title, all 9 authors, KDD 2023. [ACM DL](https://dl.acm.org/doi/10.1145/3580305.3599546) |
| 15 | `haochen2021spectral` | 🟢 PASS | Verified exact title, all 4 authors, NeurIPS 2021. [NeurIPS](https://proceedings.neurips.cc/paper/2021/hash/27debb435021eb68b3965290b5e24c49-Abstract.html) |
| 16 | `bardes2022vicreg` | 🟢 PASS | Verified exact title, all 3 authors, ICLR 2022. [OpenReview](https://openreview.net/forum?id=xm6YD62D1Ub) |
| 17 | `qin2013regularized` | 🟢 PASS | Verified exact title, authors (Tai Qin, Karl Rohe), NeurIPS 2013. [NeurIPS](https://papers.nips.cc/paper_files/paper/2013/hash/0ed9422357395a0d4879191c66f4faa2-Abstract.html) |
| 18 | `yu2015daviskahan` | 🟢 PASS | Verified exact title, authors (Yi Yu, Tengyao Wang, Richard J. Samworth), Biometrika 2015. [Biometrika](https://academic.oup.com/biomet/article-abstract/102/2/315/246953) |
| 19 | `golub1979gcv` | 🟢 PASS | Verified exact title, authors (Gene H. Golub, Michael Heath, Grace Wahba), Technometrics 1979. [Taylor & Francis](https://www.tandfonline.com/doi/abs/10.1080/00401706.1979.10489751) |
| 20 | `platonov2023critical` | 🟢 PASS | Verified exact title, all 5 authors, ICLR 2023. [OpenReview](https://openreview.net/forum?id=tJbbQfw-5wv) |
| 21 | `peyre2016gromov` | 🟡 WARN | Verified exact title, authors, ICML 2016; add accent to `Gabriel Peyr\'e`. [PMLR v48](https://proceedings.mlr.press/v48/peyre16.html) |

---

## 6. Prioritized Action Items

### Must Fix (All 8 🔴 FAIL Items)
1. **Fix two arithmetic inaccuracies in `paper/main.tex`:** Change `13.7$\times$` to `13.1$\times$` (Section 4.3) and `7 of 16 rows` to `8 of 16 rows` (Section 4.2).
2. **Resolve the 18-row Table 1 vs. `"out of 20"` discrepancy:** Either add the CiteSeer Platonic-Wiki-BERT row to Table 1 / Appendix or explicitly state that the 20-configuration count includes two additional local-only Platonic-Wiki-BERT evaluations omitted from Table 1.
3. **Update `skenderi2024graphjepa` in `paper/references.bib`** to its published **TMLR 2025** citation.
4. **Regenerate `fig1_alignment_law.pdf`, `fig2_theory_verification.pdf`, and `fig3_anchor_scaling.pdf`** in clean sans-serif font (Arial/Helvetica, matching `fig4`), replacing all literal ASCII math (`beta`, `rho`, `lambda_k`, `P_S`, `P*(Z)`) with LaTeX math symbols, fixing `0.14 -> 0.135`, moving overlapping legends out of data curves in `fig2(c)` and `fig3(a)`, fixing `OpenAI text-emb-3 -> OpenAI emb-3`, and reconciling `fig1_alignment_law.pdf` with PGJ v2 (or explicitly noting v1 sweep in its caption).

### Should Fix (High-Impact 🟡 WARN Items)
1. **Trim Abstract to <=220 words** (`S.3`) and **split the two >150-word paragraphs** in Section 1 and Section 6 (`S.2`).
2. **Define `MSE`, `ROC-AUC`, and `Mutual-10NN`** at first use (`T.1`), mention the 1-step degree-smoothed propagation in Section 3.1, and list exact per-dataset epochs/slices in Appendix B.
3. **Add a 2x2 PGJ v2 component-ablation table** (v1 vs. +Uniform-Reg vs. +GCV-RP vs. +Both, plus hard PCA cap vs. unprojected GCV-Ridge) in Appendix C using already-verified results from `C-31cba0f60395` and `C-c1f330967c91`.
4. **Fix minor BibTeX details** (`Position: ` on `huh2024platonic`, `Wang, Haoyu Peter` on `wang2025generalization`, accents on `thakoor2022bgrl` and `peyre2016gromov`) and **expand `references.bib`** with primary citations for datasets, encoders, and foundational theory (toward ZLab `C.10`).
5. **Increase font size in `fig4_main_comparison.pdf` Panel (b)** so printed labels stay >=8pt at ICML `\textwidth`.

### Nice to Have
1. **Add a clean Page 1–2 conceptual pipeline diagram** (Good Views vs. Bad Views + 3-stage PGJ v2) per ZLab Figure Guide *Diagrams & Teasers*.
2. **Add a compact wall-clock & memory table** (Spectral-PPR vs. SIGReg-JEPA v2 vs. Gram-eigh GCV-Ridge-Polar) and **multi-dataset GraphSAGE-ColdStart / Cold-Brew comparison** in the Appendix.
3. **Rename figure filenames** (`fig1`..`fig4`) to match their rendered figure numbers and verify final 8/9-page fit, widows (`S.9`), and caption sizes in Overleaf.
