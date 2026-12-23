# Paper Check Report: Platonic Graph JEPA (ICML 2026 revision)

> **Disclaimer.** This report was produced automatically by AI models following the ZLab AI Paper Checking prompt (zlab-princeton-internal/ai-paper-checking). It can be wrong: it can miss real problems, flag things that are fine, misread tables, or misjudge what a reviewer would care about. Every item must be checked by a human author against the paper before acting on it. It is not a substitute for review by the authors, co-authors or advisors, and passing it does not mean the paper is correct or ready to submit.

**Date:** 2026-12-21 · **Source:** `paper/main.tex` on branch `paper-latex` (commit dbc9025), tables in `paper/tables/`, figures in `paper/figs/`, `paper/references.bib`.

**What was not run.** No PDF could be built on this machine (no LaTeX or pandoc), so the PDF-only checks were not run: page limit and layout (LA.1–LA.4, SUB.1), paragraph line counts in the printed PDF (S.2), appendix layout (AP.1–AP.3, AP.6), and printed figure-text size, table width, caption size and float placement (FG font size, table width, caption size, layout distance, variety). Font sizes below were estimated from the figure files and table source. This report also has no PDF version for the same reason.

**Counts overlap.** Several batches checked the same sentence under different rules, so one problem can appear more than once. The action items below are deduplicated.

## Summary

| Phase | What it checks | 🔴 FAIL | 🟡 WARN | 🟢 PASS | 🔵 INFO |
|---|---|---|---|---|---|
| 2 | Mechanical rules (script `scripts/check_paper_zlab.py`) | 0 | 99 | 54 | 65 |
| 3 | Rule-by-rule LLM review (14 batches) | 47 | 350 | 297 | 183 |
| 4 | Section-by-section review (10 sections) | weaknesses and strengths, see below | | | |
| 5 | Reference verification (51 entries) | 1 | 9 | 41 | 0 |

**The main problems, in plain words:**

1. **Claims stated without their conditions.** The intro, teaser caption, abstract and conclusion say the gate works with any structural score, beats a constant weight on every graph and helps the supervised two-tower. LEAP (2 wins, 4 losses against a fixed weight), arXiv (needs τ0 widened to 500, only for PGJ; does not help the two-tower; text + popularity prior beats gated PGJ) and DEAL (beats or ties PGJ on all 20 comparisons) contradict this.
2. **Cross-graph transfer is sold and disowned.** The intro says "up to 98.7% retention"; §4.9 calls it a negative result, and Table 3 gives 99%.
3. **Numbers that disagree with the tables.** Amazon 0.167 vs Table 5's 0.169 (so 44.3% should be 42.6%); "0.139 to 0.225" vs Table 8's 0.133; view-control 0.255/0.299 vs Table 1's 0.284/0.432; "five regularizers" vs four rows; Table 10's "2 of 20" vs 5 by the printed numbers; CiteSeer Spectral-PPR fused 0.478 / 0.482 / 0.483 across tables.
4. **Wrong citation.** Epps–Pulley SIGReg is credited to `balestriero2026prh`; it comes from LeJEPA (arXiv:2511.08544), which is not in the bib.
5. **Gate is under-specified and its motivation conflicts with the results.** τ0 grid, selection metric, chosen τ0 values and calibration pairs are not given in the main text; the "per-node reliability" motivation is rejected by the paper's own calibration analysis; $d/(d+\tau_0)$ is classic shrinkage and is not linked to prior work.
6. **Grammar errors:** comma splices (l.300, l.366), a dangling modifier in the abstract that also states the mapping direction backwards, and sentences that do not parse (l.87, l.198, l.280, l.292).
7. **Figures and tables print too small:** figure text about 4–6 pt and `\resizebox` tables about 5 pt, against a 9 pt caption.
8. **Theory does not cover the gate**, and has proof slips ($Q^\star$ transposed, $F=V$ assumed, Eckart–Young misnamed, shared marginal unstated).

## Action Items

### Must Fix (🔴)

1. **Rescope the gate claims** in abstract, intro paragraph 2, teaser caption (Fig. 1) and conclusion: say where it fails (LEAP, arXiv two-tower) and that arXiv needs τ0 > 20. Quotes: "works with any structural score"; "beats a constant mixing weight on every graph we test and also improves supervised structural scores"; "The gate also improves a supervised two-tower model".
2. **Cross-graph transfer:** drop "up to 98.7\% retention" from the intro or frame it as the negative result §4.9 reports; 98.7% does not follow from Table 3 (0.409/0.413 = 99.0%).
3. **Fix numbers that disagree with tables:** "(0.167 to 0.241)" and "44.3\%" (Table 5: 0.169, +42.6%); "0.139 to 0.225" (Table 8: 0.133); view control "0.255" / "0.299" (Table 1: 0.284 / 0.432); "compares five alignment regularizers" (four rows); "by up to 0.11 on WikiCS" (0.118 at $d_u=0$); Table 10 caption "2 of 20" and "18 of 20 and ties in 2"; CiteSeer Spectral-PPR fused 0.478 (Table 12) vs 0.482 (Table 14) vs 0.483 (Tables 1, 6, 10).
4. **Cite LeJEPA** for Epps–Pulley SIGReg ("LeJEPA's Epps-Pulley SIGReg", l.194 and l.388) and add it to the bib.
5. **Grammar:** comma splices "does not help LEAP, it helps DEAL" (l.300) and "Table~\ref{tab:webkb_signed} isolates the signed operator:" (l.366); abstract "As a label-free structural score, we map topology-only embeddings into text space" (dangling modifier and the mapping direction is reversed relative to Method); "followed after training by one regularized degree-smoothed propagation step" (l.198); "and its training-free Spectral-PPR variant trains 4 to 20 times faster" (l.87).
6. **Name and acronym:** "Platonic Graph Alignment (\method)" does not spell PGJ; Theorem 1 says "Graph Platonic Alignment".
7. **"popularity alone beats"** is text + popularity prior; say so.
8. **Appendix "All experiments use strict zero-leakage 70\% / 15\% / 15\% node splits"** is contradicted by the chronological arXiv split.
9. **Table 15 caption** "We run the baselines with random and degree-matched candidates only": the two-tower rows have Random only.
10. **Fig. 3 caption** "structure alone trails text cosine on the sparse citation graphs": the PubMed (RoBERTa) bar shows structure above text.
11. **Spell out MLP and SSL** at first use ("a supervised MLP and bad-view SSL on every row").
12. **Text size:** figure text prints at about 4–6 pt (main_comparison, theory_verification, anchor_scaling, alignment_law); tab4 and tab6 `\resizebox` shrink to about 5 pt. Redraw at final width and drop `\resizebox`. (Confirm on the compiled PDF.)
13. **Related-work paragraph "Inductive cold-start link prediction"** is about 343–350 words (about 3× the guide's limit) and restates results; split it.
14. **Paragraphs that mix several points** (intro L87, L91; L276, L286, L366, L379, L392): one point per paragraph.

### Should Fix (🟡)

1. **Specify the gate in the main text:** τ0 grid (including the widening to 500 for PGJ on arXiv), selection metric, negative set, chosen τ0 per graph, calibration pairs ($V_{obs}$ vs "validation pairs" in the LEAP port). Report that DEAL picks τ0 = 20 (grid edge) on every seed.
2. **Same τ0 grid for every method,** or state plainly that only PGJ (and LEAP) got the wider grid on arXiv.
3. **Reconcile the gate's motivation** ("reliability", "higher structural variance") with §4.3's cross-degree calibration finding; cite shrinkage / count-based weighting (form $d/(d+\tau_0)$), feature-weighted linear stacking (Sill et al. 2009), recommender hybrids and Link-MoE (NeurIPS 2024); add degree/popularity bias work (preferential attachment, degree-biased and tail GNNs).
4. **Speed claim "4 to 20 times faster":** compares only to the two-tower; DEAL is 1.4–6.1× Spectral-PPR's time and stronger; on arXiv Spectral-PPR is only 1.8× faster.
5. **Abstract "Link-supervised structure scores higher there"** understates DEAL's lead (beats or ties PGJ on all 20 comparisons, including Cora and CiteSeer).
6. **Uncertainty:** Table 1 has no std; Fig. 4(a) has no error bars; win/tie counts depend on bootstrap intervals the tables do not show; add * markers or intervals.
7. **Results with no table:** GraphSAGE-ColdStart (0.110), Text-kNN-Struct (0.289), Mutual-10NN (0.074–0.168), ROC-AUC numbers. Table 1 omits CiteSeer and PubMed Platonic-Wiki-BERT rows.
8. **Same configuration, different values across tables** (Table 2 vs 11, 9 vs 10, 12 vs 1, 8 vs 1; Table 1 vs 6 up to 0.012): explain (different runs) or unify.
9. **Theory:** add a section on the gate or move the theory to the appendix; state the shared marginal; fix $Q^\star=R_SR_T^\top$ → $R_S^\top R_T$; state $F=V$; derive $K_S\otimes K_\nu$ for Theorem 2(b); Theorem 3(1) is the distance to the PSD cone, not Eckart–Young. Soften "backed by spectral error bounds".
10. **Reproducibility:** define $k$, the "degree-smoothed propagation step", the homophilic loss, $P_S$ on homophilic graphs, an epoch, how the SIGReg weight scales with $B$; add appendix entries for the two-tower, DEAL, the arXiv split, gate-ablation grids, negative sampling, synthetic worlds and timing setup. Say whether SIGReg settings "tuned earlier in development" used validation only. "lists all training and alignment settings" overclaims until then.
11. **Limitations:** add the τ0 grid edge and widening, incomplete degree matching, results from the earlier aligner, SIGReg tuned in development, 3 seeds, the negative cross-graph result; gather them in one place.
12. **Off-claim subsections:** five of six "other experiments" do not test the gate; consider moving them to the appendix and merging Degree Breakdown into the gate section (Table 9 is cited before it appears). The heterophilic "39–69%" compares fused against old structure-only.
13. **Citations:** I-JEPA and LeCun cited for convergence theory (l.76); `wang2025generalization` cited for link-prediction uses it does not cover; "corrupting the same node or subgraph twice" does not describe DGI/GraphMAE/MaskGAE (they mask once); add GRACE/GraphCL and Pei et al. 2020 (Geom-GCN) for WebKB; add citations for Mutual-10NN, FastText, InfoNCE, Sinkhorn, VGAE, Adam; `platonicreasoning` views are LLM text descriptions, not "photographs".
14. **Bib:** `samy2025leap` is published at LOD 2024 (LNCS, 2025, DOI 10.1007/978-3-031-82481-4_31) → @inproceedings; `yu2015daviskahan` is never cited (cite or remove); `lecun2022path` non-standard journal field; brace proper nouns in titles so they keep capitals; shorten `li2023evaluating` booktitle for consistency.
15. **Link color:** `icml2026.sty` loads after hyperref and resets `\hypersetup`, so the #0071BC cite color never renders; add `\hypersetup{citecolor=...}` after it.
16. **Language:** about 35–50 long sentences; filler "strictly"/"strict" ×9; "visual photographs"; "M = 128 slices" said 3×; words: delineate, lens, exhibits, "define practical scope"; past-tense switches ("We tried two ways"); dangling participles l.244, l.263, "Comparing structure-only scores"; l.280 and l.292 do not parse; missing "respectively" l.334; "the two-tower's" l.304; "Hugging Face"; en dashes for Davis–Kahan, Epps–Pulley, Gromov–Wasserstein, Eckart–Young.
17. **Undefined acronyms/names:** SIGReg, BCE, InfoNCE, std, LeJEPA, EmbTable/EmbGCN/AnonGCN.
18. **Consistent names:** "degree gate" vs "degree-adaptive fusion"; "SIGReg"/"Spectral" in tables vs "SIGReg-JEPA"/"Spectral-PPR"; "Sup-MLP" vs "Sup-MLP-Link"; inconsistent capitalization (Mean Reciprocal Rank, Text-Attributed Graphs, "Source to Target", "Capacity Versus View Control").
19. **Precision:** "98.7%", "54.0%", "13.1×", Table 7 timings like "1684.0 ± 441.7" (use 3 significant figures); about nine quoted differences off by 0.001 from rounded table values ("within 0.014" ×5, Table 6 gives 0.013).
20. **Figures:** Fig. 2(b) bad-view step drops at β = 0.10, left of the λ_k = 0.135 line (`step(where="pre")` in the plot script); alignment_law prints p = 3.3e-26 while the text calls coefficients descriptive; teaser draws the gate's degree path in gray; anchor title "Lock In Rotation Q" claims more than the text.
21. **Tables:** no caption says what bold means; tab9 bolds only the matched half; `\arraystretch{0.92}` in tab1, tab2, tab5; Table 10 "beats it in 18 of 20" is ambiguous.
22. **Section structure:** `\section{Method}` title is generic; proof subsection titles long and do not match theorem names; Appendix A has no text before A.1; the gate subsection is the shortest in Method; the JEPA paragraph restates results.
23. **Intro jargon:** "uniform-node Epps-Pulley", "GCV-Ridge-Polar", "anonymous input features", "earlier, unregularized pipeline", "τ0 grid is widened".
24. **BookHis:** 69% of edges observed, where a 70% node split should keep about 49%; BookHis "100 epochs" vs text saying SIGReg-JEPA "trains longer" there.
25. **Abstract** is 243 words (about 16 lines); "PGJ" written literally 3× instead of `\method`.

### Nice to Have (🔵)

1. Bold text in prose (14 `\textbf`); table headers capitalized; tables in separate files (P.2); 24 comment lines in the bib; missing `\section*{\Large Appendix}` heading (AP.8).
2. Report Cornell text cosine's ROC-AUC (0.871), the best on that graph.
3. Report a stronger Sup-MLP (it is untuned and loses to text cosine) or say why; Sup-MLP and BadView-SSL come from an earlier run.
4. Optional bib polish: `reimers2019sbert` venue EMNLP-IJCNLP 2019; `skenderi2024graphjepa` key year; `mernyei2020wikics` workshop note.
5. Every gate control uses SBERT only; one other encoder would strengthen it.

### Where Phase 3 corrected Phase 2

- False positives in Phase 2: C.5 citation-as-subject, `eprint`/`archivePrefix` fields, F.4 colon before "Cora", F.6 `0.0005`, and the hyphenation WARNs for cold-start, closed-form, bad-view and message-passing.
- Phase 2 was wrong to PASS C.10 (the link color is overridden by `icml2026.sty`).
- Phase 2 under-rated S.9 (the related-work paragraph is a FAIL, not a WARN) and missed the L.6 word choices.

---

# Phase 2: Mechanical checks

Generated by `scripts/check_paper_zlab.py` from `paper/main.tex`, `paper/tables/*.tex`, `paper/references.bib` and the figure PDFs. Word counts estimate line counts (about 11 words per two-column line, 15 per single-column line); layout rules are checked again in the compiled PDF.

Counts: 🔴 FAIL **0** · 🟡 WARN **99** · 🟢 PASS **54** · 🔵 INFO **65**

### Checking plan (Phase 2.2)

| Rule | Checked by | What |
| :-- | :-- | :-- |
| G.1 | LLM | writing for readers; minimal new terms (Py lists candidate coined terms) |
| G.2 | LLM | contributions explicit in abstract and intro |
| G.3 | LLM | story with a conflict |
| G.4 | LLM | experiments support the core claims |
| G.5 | LLM | no overclaiming |
| S.1 | LLM | one point per paragraph |
| S.2 | Py+PDF | paragraph length (word counts here; line counts in the PDF) |
| S.3 | Py | abstract length |
| S.4 | LLM | no method details in the introduction |
| S.5 | LLM | core-contribution sections long enough |
| S.6 | LLM | failure cases shown |
| S.7 | Py+LLM | limitations discussed |
| S.8 | Py | related work before the conclusion |
| S.9 | Py | related work short, \paragraph topics |
| S.10 | Py+LLM | conclusion goes beyond the abstract (n-gram overlap here) |
| S.11 | LLM | short, specific section titles (Py lists them) |
| S.12 | Py | no subsubsections, no lone subsection |
| L.1 | Py+LLM | cut wordy phrases |
| L.2 | Py+LLM | no self-praising words |
| L.3 | Py+LLM | grammar and spelling, captions included (Py: repeated words, dictionary misses) |
| L.4 | Py+LLM | sentence variety; overuse of which/that/and |
| L.5 | Py | no uncited 'commonly assumed' claims |
| L.6 | Py | no AI-sounding words |
| L.7 | Py+LLM | simple present tense |
| L.8 | Py | no contractions |
| L.9 | Py+LLM | abbreviations spelled out at first use |
| L.10 | Py | e.g. / i.e. punctuation |
| F.1 | Py | consistent spelling, hyphenation and names |
| F.2 | Py | few dashes |
| F.3 | Py | bold only where necessary |
| F.4 | Py+LLM | capitalize only where needed (after colons, table headers) |
| F.5 | Py | paragraph-title format and capitalization |
| F.6 | Py | precision of results |
| F.7 | Py | numbers in math mode or not, consistently |
| LA.1-LA.4 | PDF | widows, page-limit squeeze, float placement, spacing |
| C.1 | LLM | citations precise and most relevant |
| C.2 | Phase 5 | every reference verified online |
| C.3 | Py | number of references |
| C.4 | Py+LLM | citation density |
| C.5 | Py+LLM | \citet versus \citep |
| C.6 | Py | bib entry format |
| C.7 | Py | no duplicate references |
| C.8 | Py | space before citations |
| C.9 | Py | multiple citations in time order |
| C.10 | Py | soft citation color |
| AP.1 | LLM+PDF | appendix held to the same standard |
| AP.2 | PDF | no near-empty float pages |
| AP.3 | PDF | \newpage at appendix section boundaries |
| AP.4 | Py | every appendix reference resolves |
| AP.5 | Py | every appendix section has text |
| AP.6 | Py | appendix paragraphs not all 1-3 lines |
| AP.7 | Py | table of contents if the appendix exceeds 5 pages |
| AP.8 | Py | appendix starts with \section*{\Large Appendix} |
| P.2 | Py | single main.tex |
| P.3 | Py | method-name macro used |
| P.4 | Py | no outdated or unused files |
| SUB.1 | PDF | main text exactly fills the page limit |
| SUB.3 | Py | no comments in the source |
| LLM.2 | INFO | venue LLM policy |
| FG-General | LLM | key claims readable from figures and tables alone |
| FG-Font | Py+LLM | sans-serif figure fonts (fonts embedded in each figure PDF here) |
| FG-FontSize | LLM/PDF | figure text close to caption size |
| FG-Content | LLM | concrete examples, pseudocode |
| FG-Diagram | LLM | diagram style rules |
| FG-Plot | LLM | round ticks, landscape, colors, grids |
| FG-Table-Lines | Py | no vertical lines |
| FG-Table-Spacing | Py+PDF | row spacing |
| FG-Table-Width | LLM/PDF | equal numeric column widths, centered headers |
| FG-Table-Bold | Py+LLM | bold only the best per column |
| FG-Caption-Detail | Py+LLM | detailed captions for important floats |
| FG-Caption-Size | Py/PDF | captions smaller than body text |
| FG-Caption-Position | Py | captions below floats (venue may require otherwise) |
| FG-Layout-Ref | Py | every float referenced |
| FG-Layout-Distance | Py+PDF | float within half a page of first reference |
| FG-Variety | LLM/PDF | variety and rhythm of floats |
| FG-Export | Py | vector PDF figures |
| FG-Crop | LLM | white space cropped |

### Structure

- 🟡 WARN **[S.3]** Search: "\begin{abstract}" — abstract is 243 words, about 16 single-column lines (rule: under 18; shorter is better).
- 🟡 WARN **[S.9]** Search: "\paragraph{Inductive cold-start link prediction.}" — 350 words excluding citations (rule: 6-8 lines, about 100-130 words).
- 🟡 WARN **[S.11]** Search: "\subsection{Proof of Theorem~\ref{thm:coldstart} (Cold-Start Link Error" — 10-word title; consider a shorter, specific title.
- 🟡 WARN **[S.11]** Search: "\subsection{Proof of Theorem~\ref{thm:heterophily} (Learned Linear" — 10-word title; consider a shorter, specific title.
- 🔵 INFO **[S.11]** Section titles for review: "Introduction"; "Theoretical Analysis"; "Method"; "Empirical Studies"; "Related Work"; "Conclusion and Discussion"; "Complete Proofs of Theorems 1, 2, and 3"; "Implementation Details and Hyperparameters"; "Alignment-Regularizer Ablation". Subsection titles: "Latent-Position Graphons"; "Alignment and Nuisance"; "Heterophilic Linear Predictors"; "How Much to Trust Structure: Degree-Adaptive Fusion"; "Topology-Only Structural Encoders"; "Aligning Structure to Text"; "Experimental Setup"; "Main Results"; "The Gate across Structural Scores"; "Where Structure Helps: Degree Breakdown"; "Choosing a Text Encoder without Labels"; "Capacity Versus View Control"; "Few-Shot Anchor Scaling"; "Heterophilic Graphs"; "Cross-Graph Hub Transfer"; "Proof of Theorem~\ref{thm:align} (Graph Platonic Alignment)"; "Proof of Theorem~\ref{thm:coldstart} (Cold-Start Link Error"; "Proof of Theorem~\ref{thm:heterophily} (Learned Linear".
- 🟢 PASS **[S.8]** Related Work comes immediately before the conclusion.
- 🟢 PASS **[S.9]** Related work has 4 \paragraph topics (rule: 2-3, at most 4).
- 🟢 PASS **[S.7]** Limitations are discussed (search: "\paragraph{Limitations.}").
- 🟢 PASS **[S.10]** 3% of the conclusion's 5-word phrases (limitations excluded) also appear in the abstract; a high share suggests it restates the abstract. Reviewers judge whether it adds implications.
- 🟢 PASS **[S.12]** No \subsubsection.
- 🟢 PASS **[S.12]** No section has a lone subsection.

### Paragraph length

- 🟡 WARN **[S.2]** [main body] Search: "Experiments across 285 synthetic worlds and five" — 336 words, about 31 two-column lines (rule: at most about 14).
- 🟡 WARN **[S.2]** [main body] Search: "We use one of two structural encoders, trained on" — 16 words, under 3 lines; merge with a neighbor.
- 🟡 WARN **[S.2]** [main body] Search: "We then fuse the tower with text cosine in two ways: one" — 203 words, about 18 two-column lines (rule: at most about 14).
- 🟡 WARN **[S.2]** [main body] Search: "The two-tower comparison shows that the gate carries over" — 275 words, about 25 two-column lines (rule: at most about 14).
- 🟡 WARN **[S.2]** [main body] Search: "Table~\ref{tab:gate_candidates} asks which comparisons the" — 211 words, about 19 two-column lines (rule: at most about 14).
- 🟡 WARN **[S.2]** [main body] Search: "DEAL \citep{hao2020deal} is the closest prior method: it" — 262 words, about 24 two-column lines (rule: at most about 14).
- 🟡 WARN **[S.2]** [main body] Search: "Table~\ref{tab:cost} compares training cost over three" — 211 words, about 19 two-column lines (rule: at most about 14).
- 🟡 WARN **[S.2]** [main body] Search: "Of the two prior cold-start methods, DEAL is cheap: its" — 159 words, about 14 two-column lines (rule: at most about 14).
- 🟡 WARN **[S.2]** [main body] Search: "Table~\ref{tab:heterophilic} evaluates" — 244 words, about 22 two-column lines (rule: at most about 14).
- 🟡 WARN **[S.2]** [main body] Search: "Table~\ref{tab:cross_graph} fits one orthogonal map" — 196 words, about 18 two-column lines (rule: at most about 14).
- 🟡 WARN **[S.2]** [main body] Search: "GCN \citep{kipf2017gcn}, GraphSAGE" — 354 words, about 32 two-column lines (rule: at most about 14).
- 🟡 WARN **[S.2]** [main body] Search: "Cold-start link prediction does not have to choose between" — 254 words, about 23 two-column lines (rule: at most about 14).
- 🟡 WARN **[S.2]** [main body] Search: "Our evidence has six limits. First, our label-free" — 305 words, about 28 two-column lines (rule: at most about 14).
- 🟡 WARN **[AP.6]** [appendix] Search: "\textbf{Part (b).} On the product state space $\mathcal{Z}" — 178 words, about 16 two-column lines (rule: at most about 14).
- 🟡 WARN **[AP.6]** [appendix] Search: "For anonymous BadView-SSL, we construct 7 topological" — 176 words, about 16 two-column lines (rule: at most about 14).
- 🔵 INFO **[S.2]** [main body] 75 paragraphs: 12 over ~14 lines, 1 under ~3 lines (word-count estimate; confirm in the PDF).
- 🔵 INFO **[S.2]** [appendix] 16 paragraphs: 2 over ~14 lines, 0 under ~3 lines (word-count estimate; confirm in the PDF).

### Language

- 🟡 WARN **[L.4]** Search: "Platonic Graph Alignment ( PGJ ), our label-free structural" — 60-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "With the calibrated structure and text scores held fixed," — 60-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Second, the gate carries over to some other structural" — 67-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Second, the gate carries over to some other structural" — 0 "which", 4 "and" in one sentence.
- 🟡 WARN **[L.4]** Search: "Third, with the gate, PGJ beats text cosine on all 16" — 64-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Label-free structure is not the strongest input to the" — 0 "which", 4 "and" in one sentence.
- 🟡 WARN **[L.4]** Search: "Label-free Mutual-10NN alignment (the average fraction of" — 60-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "On heterophilic WebKB, GCV-Ridge-Polar alignment with" — 80-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Signed recovery via MATH : The predictor-equipped objective" — 48-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Across an 800-node 4-block cyclic stochastic block model" — 112-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Across an 800-node 4-block cyclic stochastic block model" — 0 "which", 5 "and" in one sentence.
- 🟡 WARN **[L.4]** Search: "Sections 1 and 1 describe how the structural embeddings and" — 57-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Sections 1 and 1 describe how the structural embeddings and" — 0 "which", 4 "and" in one sentence.
- 🟡 WARN **[L.4]** Search: "We combine calibrated structural and full-dimensional" — 52-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "For a batch MATH , SIGReg projects MATH onto MATH random" — 59-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "On MATH non-isolated observed anchor nodes MATH , let MATH" — 0 "which", 4 "and" in one sentence.
- 🟡 WARN **[L.4]** Search: "We solve anchor ridge regression MATH select MATH by grid" — 64-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "For an unseen zero-edge node MATH , we compute MATH and" — 74-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Baselines include raw text cosine, Sup-MLP-Link (a 2-layer" — 60-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Baselines include raw text cosine, Sup-MLP-Link (a 2-layer" — 0 "which", 4 "and" in one sentence.
- 🟡 WARN **[L.4]** Search: "In the extended 20-pair sweep, run with the earlier aligner" — 46-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Table 1 adds a stronger supervised baseline: one MLP tower" — 49-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Most of PGJ 's gain over text-only baselines therefore" — 47-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "When each new node ranks every observed node, the gate" — 59-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "The gate does not get there by filling the top of the list" — 58-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Within each degree bucket, the structure weight that best" — 53-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Within each degree bucket, the structure weight that best" — 0 "which", 4 "and" in one sentence.
- 🟡 WARN **[L.4]** Search: "With random negatives, PGJ beats DEAL on Cora and PubMed" — 57-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "With random negatives, PGJ beats DEAL on Cora and PubMed" — 0 "which", 5 "and" in one sentence.
- 🟡 WARN **[L.4]** Search: "The gain comes from the gate rather than from adding text:" — 62-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "On its own, LEAP scores below text cosine on Cora, CiteSeer" — 48-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Against LEAP plus a constant weight it wins in 2 of 10" — 49-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Against LEAP plus a constant weight it wins in 2 of 10" — 0 "which", 5 "and" in one sentence.
- 🟡 WARN **[L.4]** Search: "With the grid of Table 1 , validation chooses MATH , the" — 54-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "On PubMed and BookHis the tower takes 34\,s and 129\,s," — 1 "which", 5 "and" in one sentence.
- 🟡 WARN **[L.4]** Search: "LEAP is the most expensive method we run: its selected" — 49-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Standardizing the fused score within each degree bucket on" — 68-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Across all 60 combinations of dataset, text encoder, and" — 52-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Across all 60 combinations of dataset, text encoder, and" — 0 "which", 4 "and" in one sentence.
- 🟡 WARN **[L.4]** Search: "Combining closed-form GCV-Ridge-Polar alignment, symmetric" — 49-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Comparing structure-only scores, the current pipeline" — 81-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "On 24.5k-node Amazon-ratings, where raw FastText word" — 54-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "MATH scores within 0.003 MRR of the top 64 principal" — 49-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "We find a tuned two-tower text model to be a strong" — 62-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "On Roman-empire (22,662 nodes, homophily 0.047), nodes are" — 55-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "First, our fully matched control (Table 1 ) shows that" — 58-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "First, our label-free structure is not the strongest input" — 66-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "First, our label-free structure is not the strongest input" — 0 "which", 4 "and" in one sentence.
- 🟡 WARN **[L.4]** Search: "These boundaries point to three open directions:" — 91-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "Training runs for 120 epochs on Cora, CiteSeer, and WikiCS" — 68-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "For GCV-Ridge-Polar Stiefel alignment, we evaluate 49" — 64-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "In the matched control (Table 1 ), all six cells use one" — 68-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "For unpaired alignment ( MATH ), we cluster unlabeled" — 53-word sentence; consider splitting.
- 🟡 WARN **[L.4]** Search: "LEAP is z-scored on random validation pairs before fusion," — 49-word sentence; consider splitting.
- 🟡 WARN **[L.9]** 31 capitalized terms have no '(ABBR)' definition or citation near first use (many are names, not abbreviations; reviewers confirm): "DEAL" (first: "of different degrees against each other. On random node"); "LEAP" (first: "lits the gate also improves a supervised two-tower model"); "JEPA" (first: "121116361+peterphitran@users.noreply.github.com Machine"); "PageRank" (first: "n (GCV) and no manual whitening switches. The structural"); "MRR" (first: "all five graphs, for both of our encoders and also with"); "MLP" (first: "of 10 and loses in 4. Third, with the gate, PGJ beats text"); "SSL" (first: "n 4. Third, with the gate, PGJ beats text cosine on all 16"); "CiteSeer" (first: "structure is not the strongest input to the gate, however:"); "PubMed" (first: "cosine on every Cora and CiteSeer row, and with the same"); "WikiCS" (first: "n every Cora and CiteSeer row, and with the same gate the"); "BookHis" (first: "a and CiteSeer row, and with the same gate the two-tower"); "WebKB" (first: "from its anonymous input features, and that view design"); "GCV-Ridge-Polar" (first: "ts anonymous input features, and that view design alone has"); "BadView-SSL" (first: "of the product model: it treats the nuisance as independent"); "ROC-AUC" (first: "( MATH to MATH ): text cosine scores below random (0.393"); "SIGReg-JEPA" (first: "it a symmetric ridge structural link operator MATH strictly"); "SIGReg" (first: "score. (a) A topology-only structural encoder (a good-view"); "MSE" (first: "of the aligned score against the structural oracle"); "FastText" (first: "procrustes assumes isotropic text covariance and sufficient"); "RoBERTa" (first: "/ 0.564 \\ WikiCS & OpenAI emb-3 & 0.326 & 0.388 & 0.045 &"); "SBERT" (first: "ew-SSL) on every row, and each fused variant alone also"); "LLM2Vec" (first: "e & Sup-MLP & BadView-SSL & SIGReg (structure) & SIGReg"); "OpenAI" (first: "ture / fused) \\ WikiCS & LLM2Vec & 0.319 & 0.395 & 0.041 &"); "BERT" (first: "w-SSL) on every row, and each fused variant alone also"); "InfoNCE" (first: "ves; Hits@10 / ROC-AUC in parentheses). One MLP tower over"); "BCE" (first: "0 / ROC-AUC in parentheses). One MLP tower over frozen text"); "PPR-walk" (first: "g takes 125\,s on average because each epoch passes over"); "EmbTable" (first: "-node SIGReg for good views, and the post-training"); "GoodView" (first: "AnonGCN + BadView (original BadView-SSL) & 0.035 MATH 0.004"); "EmbGCN" (first: "04 & 0.674 & 0.056 MATH 0.005 & 0.778 \\ AnonGCN + GoodView"); "BadView" (first: "of the product model: it treats the nuisance as independent").
- 🔵 INFO **[L.3]** Words not in the system dictionary (most are technical; check for typos): autoencoder (1), automate (1), baseline (8), baselines (9), benchmarks (3), bilevel (5), checkpoint (2), checkpoints (1), clearest (1), closest (4), coordinate (1), coordinates (1), decoupled (1), decouples (1), densest (3), eigenspace (4), emb (6), endpoint (5), endpoint's (2), endpoints (4), equivariance (2), galilai-group (1), held (5), held-out (2), hyperlinks (1), initialization (3), keywords (2), largest (10), longest (1), mini-batch (1), multi-hop (1), multi-relational (1), multilayer (1), perceptron (1), platonic-jepa-wiki-bert-l (1), pre-polar (1), reimplement (1), row-orthonormal (2), row-orthonormality (1), smallest (1), standalone (1), strongest (3), subgraph (1), transductive (1), weakest (1).
- 🔵 INFO **[L.4]** 21 "which", 43 "that" in the text; 42 sentences over 45 words.
- 🔵 INFO **[L.7]** 4 uses of "was"/"were" in the text (some are fine, e.g., describing a past selection); reviewers check tense.
- 🟢 PASS **[L.1]** None of the common wordy phrases found.
- 🟢 PASS **[L.2]** No self-praising words from the list.
- 🟢 PASS **[L.6]** No AI-style words from the list.
- 🟢 PASS **[L.3]** No repeated words (text and captions).
- 🟢 PASS **[L.5]** No uncited 'commonly assumed'-type claims.
- 🟢 PASS **[L.7]** "We + past-tense verb" not found outside related work.
- 🟢 PASS **[L.8]** No contractions (text and captions).
- 🟢 PASS **[L.10]** 0 "e.g." and 0 "i.e."; 0 italicized (F.1 consistency: all or none).

### Formatting

- 🟡 WARN **[F.1]** "cold-start" (20x) and "cold start" (1x) both appear; e.g., search: "akes structure useful in cold start. A structural score for". (Hyphenated compound adjectives before a noun and open noun forms can both be correct.)
- 🟡 WARN **[F.1]** "message-passing" (1x) and "message passing" (2x) both appear; e.g., search: "e test of views: without message passing, two corruptions of the". (Hyphenated compound adjectives before a noun and open noun forms can both be correct.)
- 🟡 WARN **[F.1]** "closed-form" (8x) and "closed form" (2x) both appear; e.g., search: "criterion , evaluated in closed form at each candidate penalt". (Hyphenated compound adjectives before a noun and open noun forms can both be correct.)
- 🟡 WARN **[F.1]** "bad-view" (12x) and "bad view" (1x) both appear; e.g., search: "ge passing, so under the bad view only feature masking cor". (Hyphenated compound adjectives before a noun and open noun forms can both be correct.)
- 🟡 WARN **[F.3]** 14 \textbf in running text: "(a)"; "(b)"; "Identity-predictor collapse:"; "Signed recovery via $P_S$:"; "Rotational equivariance:"; "Stage 1 (topology-only encoder):"; "Stage 2 (GCV-Ridge-Polar map):"; "Stage 3 (calibration):"; "Cold-start inference ($v \in"; "Part (a)."; "Part (b)."; "Part 1."; "Part 2."; "Part 3.".
- 🟡 WARN **[F.4]** Search: "s Text-Attributed Graphs from : Cora (2,708 nodes, 5,278" — capital after a colon.
- 🟡 WARN **[F.4]** Table headers start with a capital on common words (rule: lowercase except proper nouns): tab10_gate_ablation.tex (8 cells), tab11_webkb_signed.tex (3 cells), tab12_deal.tex (6 cells), tab13_gate_candidates.tex (10 cells), tab14_leap.tex (6 cells), tab15_chrono_arxiv.tex (4 cells), tab1_main.tex (2 cells), tab2_heterophilic.tex (1 cells), tab3_cross_graph.tex (9 cells), tab4_badview_factorial.tex (3 cells), tab5_v2_ablation.tex (2 cells), tab6_two_tower.tex (7 cells), tab7_cost.tex (1 cells), tab8_degree_breakdown.tex (3 cells), tab9_degree_matched.tex (4 cells).
- 🟡 WARN **[F.6]** Numbers with 4+ decimals in running text: ['0.0005'].
- 🟡 WARN **[F.7]** Running text: 233 plain decimals, 6 unsigned numbers in math mode ($0$, $0.05$, $0.065$, $0.819$, $0.991$, $1$), 21 signed numbers in math mode (needed for the minus sign).
- 🔵 INFO **[F.2]** Search: "Theorems~\ref{thm:align}--\ref{thm:heterophily} on" — dash "--" in running text.
- 🔵 INFO **[F.2]** Search: "{obs}}$ plus the Kullback--Leibler (KL) term divided" — dash "--" in running text.
- 🔵 INFO **[F.5]** \paragraph uses the ICML style default; the guide suggests \renewcommand{\paragraph}[1]{\vspace{1.25mm}\noindent\textbf{#1}} if the venue allows.
- 🟢 PASS **[F.2]** 2 dashes in running text and captions (rule: no more than a couple); 32 more inside table cells (empty-cell marks and ranges).
- 🟢 PASS **[F.6]** No percentages with more than one decimal.

### Citations

- 🟡 WARN **[C.3]** 51 bib entries, 50 distinct keys cited (rule of thumb: 60+).
- 🟡 WARN **[P.4]** Bib entries never cited (they will not print, but clutter the source): ['yu2015daviskahan'].
- 🟡 WARN **[C.5]** Search: "t-Embedding Predictive Architectures (JEPAs)" — verb right after \citep; if the citation is the subject, use \citet (fine when the subject is an earlier noun).
- 🔵 INFO **[C.4]** "Introduction": 13 citation commands over ~1084 words (12.0 per 1,000).
- 🔵 INFO **[C.4]** "Theoretical Analysis": 1 citation commands over ~844 words (1.2 per 1,000).
- 🔵 INFO **[C.4]** "Method": 4 citation commands over ~971 words (4.1 per 1,000).
- 🔵 INFO **[C.4]** "Empirical Studies": 17 citation commands over ~4644 words (3.7 per 1,000).
- 🔵 INFO **[C.4]** "Related Work": 30 citation commands over ~626 words (47.9 per 1,000).
- 🔵 INFO **[C.4]** "Conclusion and Discussion": 0 citation commands over ~814 words (0.0 per 1,000).
- 🔵 INFO **[C.4]** "Complete Proofs of Theorems 1, 2, and 3": 1 citation commands over ~716 words (1.4 per 1,000).
- 🔵 INFO **[C.4]** "Implementation Details and": 2 citation commands over ~745 words (2.7 per 1,000).
- 🔵 INFO **[C.4]** "Alignment-Regularizer Ablation": 0 citation commands over ~239 words (0.0 per 1,000).
- 🟢 PASS **[C.7]** No duplicate keys or titles.
- 🟢 PASS **[C.9]** Multi-key citations are in time order.
- 🟢 PASS **[C.8]** Every citation is preceded by a space.

### Bibliography

- 🟡 WARN **[C.6]** Search: "balestriero2026prh" — eprint/archivePrefix fields; use journal = {arXiv preprint arXiv:XXXX}.
- 🟡 WARN **[C.6]** Search: "balestriero2026platonicreasoning" — eprint/archivePrefix fields; use journal = {arXiv preprint arXiv:XXXX}.
- 🟡 WARN **[C.6]** Search: "lecun2022path" — eprint/archivePrefix fields; use journal = {arXiv preprint arXiv:XXXX}.
- 🟡 WARN **[C.6]** Search: "liu2019roberta" — eprint/archivePrefix fields; use journal = {arXiv preprint arXiv:XXXX}.
- 🟡 WARN **[C.6]** Search: "mernyei2020wikics" — eprint/archivePrefix fields; use journal = {arXiv preprint arXiv:XXXX}.
- 🟡 WARN **[C.6]** Search: "li2023evaluating" — booktitle "NeurIPS Datasets and Benchmarks Track"; use the short venue name (e.g., ICML).
- 🟡 WARN **[C.6]** Search: "samy2025leap" — eprint/archivePrefix fields; use journal = {arXiv preprint arXiv:XXXX}.
- 🟡 WARN **[SUB.3]** 24 comment lines in references.bib (e.g., search: "%"); remove before arXiv.
- 🔵 INFO **[C.6]** 5 arXiv entries; Phase 5 checks each for a published version: ['balestriero2026prh', 'balestriero2026platonicreasoning', 'liu2019roberta', 'mernyei2020wikics', 'samy2025leap'].
- 🟢 PASS **[C.10]** Citation color #0071BC (soft).

### Appendix

- 🟡 WARN **[AP.8]** Search: "\appendix" — the guide recommends starting with \section*{\Large Appendix}.
- 🟢 PASS **[AP.4]** All 37 reference targets exist, including appendix targets ['app:ablation', 'app:details', 'app:leap', 'app:proofs'].
- 🟢 PASS **[AP.7]** Appendix is about 1.9 pages (~1700 words); no table of contents needed under 5 pages.

### Project

- 🟡 WARN **[P.2]** 15 tables live in tables/*.tex and are pulled in with \input; the guide prefers keeping even long tables in main.tex (they are generated by scripts, which is a reason to keep them separate).
- 🟡 WARN **[P.3]** \method macro defined; the literal "PGJ" still appears 3 times after \begin{document} (e.g., search: "e closed-form orthogonal map (PGJ). With the gate, PG").
- 🔵 INFO **[P.4]** 5 PNG previews sit next to the PDFs in figs/ and are not included: ['fig0_teaser.png', 'fig1_alignment_law.png', 'fig2_theory_verification.png', 'fig3_anchor_scaling.png', 'fig4_main_comparison.png']; leave them out of the Overleaf upload.
- 🔵 INFO **[LLM.2]** Check the ICML 2026 policy on LLM use in writing and whether it requires disclosure.
- 🟢 PASS **[P.2]** Root .tex files: ['main.tex'].
- 🟢 PASS **[SUB.3]** No comments in main.tex (a trailing % after \resizebox{...}{% is a line continuation, not a comment).

### Figures and tables

- 🟡 WARN **[FG-Layout-Distance]** tab:heterophilic: ~3864 words of text between the float and its first reference (half a two-column page is ~500); check placement in the PDF.
- 🟡 WARN **[FG-Layout-Distance]** tab:alignment_ablation: ~7781 words of text between the float and its first reference (half a two-column page is ~500); check placement in the PDF.
- 🔵 INFO **[FG-Font]** figs/fig4_main_comparison.pdf: text in ['Arial-ItalicMT', 'ArialMT']; math symbols in ['STIXGeneral-Regular'] (serif math glyphs are normal; check they match the text visually).
- 🔵 INFO **[FG-Table-Spacing]** tab10_gate_ablation.tex: default row spacing (\arraystretch not set); check in the PDF that rows are not squeezed.
- 🔵 INFO **[FG-Table-Bold]** tab10_gate_ablation.tex: 21 bold cells; columns with more than one bold: [5, 6, 11]; rows with several: 10. Reviewers check that bold marks the best per column or per comparison.
- 🔵 INFO **[FG-Table-Spacing]** tab11_webkb_signed.tex: default row spacing (\arraystretch not set); check in the PDF that rows are not squeezed.
- 🔵 INFO **[FG-Table-Bold]** tab11_webkb_signed.tex: no bold cells.
- 🔵 INFO **[FG-Table-Spacing]** tab12_deal.tex: default row spacing (\arraystretch not set); check in the PDF that rows are not squeezed.
- 🔵 INFO **[FG-Table-Bold]** tab12_deal.tex: 10 bold cells; columns with more than one bold: [4, 10]; rows with several: 5. Reviewers check that bold marks the best per column or per comparison.
- 🔵 INFO **[FG-Table-Spacing]** tab13_gate_candidates.tex: default row spacing (\arraystretch not set); check in the PDF that rows are not squeezed.
- 🔵 INFO **[FG-Table-Bold]** tab13_gate_candidates.tex: no bold cells.
- 🔵 INFO **[FG-Table-Spacing]** tab14_leap.tex: default row spacing (\arraystretch not set); check in the PDF that rows are not squeezed.
- 🔵 INFO **[FG-Table-Bold]** tab14_leap.tex: 10 bold cells; columns with more than one bold: [7, 13, 6, 14]; rows with several: 5. Reviewers check that bold marks the best per column or per comparison.
- 🔵 INFO **[FG-Table-Spacing]** tab15_chrono_arxiv.tex: default row spacing (\arraystretch not set); check in the PDF that rows are not squeezed.
- 🔵 INFO **[FG-Table-Bold]** tab15_chrono_arxiv.tex: 4 bold cells; columns with more than one bold: none; rows with several: 1. Reviewers check that bold marks the best per column or per comparison.
- 🔵 INFO **[FG-Table-Bold]** tab1_main.tex: 20 bold cells; columns with more than one bold: [7, 6]; rows with several: 2. Reviewers check that bold marks the best per column or per comparison.
- 🔵 INFO **[FG-Table-Bold]** tab2_heterophilic.tex: 8 bold cells; columns with more than one bold: [3, 2]; rows with several: 1. Reviewers check that bold marks the best per column or per comparison.
- 🔵 INFO **[FG-Table-Spacing]** tab3_cross_graph.tex: default row spacing (\arraystretch not set); check in the PDF that rows are not squeezed.
- 🔵 INFO **[FG-Table-Bold]** tab3_cross_graph.tex: 6 bold cells; columns with more than one bold: [2, 3]; rows with several: 0. Reviewers check that bold marks the best per column or per comparison.
- 🔵 INFO **[FG-Table-Spacing]** tab4_badview_factorial.tex: default row spacing (\arraystretch not set); check in the PDF that rows are not squeezed.
- 🔵 INFO **[FG-Table-Bold]** tab4_badview_factorial.tex: 4 bold cells; columns with more than one bold: none; rows with several: 1. Reviewers check that bold marks the best per column or per comparison.
- 🔵 INFO **[FG-Table-Bold]** tab5_v2_ablation.tex: 6 bold cells; columns with more than one bold: none; rows with several: 2. Reviewers check that bold marks the best per column or per comparison.
- 🔵 INFO **[FG-Table-Spacing]** tab6_two_tower.tex: default row spacing (\arraystretch not set); check in the PDF that rows are not squeezed.
- 🔵 INFO **[FG-Table-Bold]** tab6_two_tower.tex: 8 bold cells; columns with more than one bold: [8, 7, 5]; rows with several: 1. Reviewers check that bold marks the best per column or per comparison.
- 🔵 INFO **[FG-Table-Spacing]** tab7_cost.tex: default row spacing (\arraystretch not set); check in the PDF that rows are not squeezed.
- 🔵 INFO **[FG-Table-Bold]** tab7_cost.tex: no bold cells.
- 🔵 INFO **[FG-Table-Spacing]** tab8_degree_breakdown.tex: default row spacing (\arraystretch not set); check in the PDF that rows are not squeezed.
- 🔵 INFO **[FG-Table-Bold]** tab8_degree_breakdown.tex: 28 bold cells; columns with more than one bold: [2, 3, 4, 5, 6, 7, 8]; rows with several: 8. Reviewers check that bold marks the best per column or per comparison.
- 🔵 INFO **[FG-Table-Spacing]** tab9_degree_matched.tex: default row spacing (\arraystretch not set); check in the PDF that rows are not squeezed.
- 🔵 INFO **[FG-Table-Bold]** tab9_degree_matched.tex: 4 bold cells; columns with more than one bold: [4]; rows with several: 0. Reviewers check that bold marks the best per column or per comparison.
- 🔵 INFO **[FG-Caption-Position]** tab:main_results: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Position]** tab:two_tower: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Position]** tab:gate_ablation: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Position]** tab:gate_candidates: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Position]** tab:deal: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Position]** tab:leap: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Position]** tab:chrono: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Position]** tab:cost: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Position]** tab:degree_breakdown: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Position]** tab:degree_matched: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Position]** tab:badview_factorial: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Position]** tab:heterophilic: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Position]** tab:webkb_signed: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Position]** tab:cross_graph: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Position]** tab:alignment_ablation: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.
- 🔵 INFO **[FG-Caption-Size]** No \captionsetup; icml2026.sty sets caption size. Check in the PDF that captions look smaller than body text.
- 🟢 PASS **[FG-Font]** figs/fig0_teaser.pdf: fonts ['Arial-ItalicMT', 'ArialMT', 'Cmex10', 'Cmsy10'].
- 🟢 PASS **[FG-Export]** figs/fig0_teaser.pdf is a PDF.
- 🟢 PASS **[FG-Font]** figs/fig1_alignment_law.pdf: fonts ['ArialMT', 'DejaVuSans', 'DejaVuSans-Oblique'].
- 🟢 PASS **[FG-Export]** figs/fig1_alignment_law.pdf is a PDF.
- 🟢 PASS **[FG-Font]** figs/fig2_theory_verification.pdf: fonts ['Arial-Regular', 'DejaVuSans', 'DejaVuSans-Oblique'].
- 🟢 PASS **[FG-Export]** figs/fig2_theory_verification.pdf is a PDF.
- 🟢 PASS **[FG-Font]** figs/fig3_anchor_scaling.pdf: fonts ['Arial-Regular', 'DejaVuSans-Oblique'].
- 🟢 PASS **[FG-Export]** figs/fig3_anchor_scaling.pdf is a PDF.
- 🟢 PASS **[FG-Export]** figs/fig4_main_comparison.pdf is a PDF.
- 🟢 PASS **[FG-Caption-Detail]** fig:teaser: caption 148 words.
- 🟢 PASS **[FG-Caption-Detail]** fig:theory: caption 117 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:main_results: caption 117 words.
- 🟢 PASS **[FG-Caption-Detail]** fig:main_bars: caption 128 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:two_tower: caption 126 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:gate_ablation: caption 151 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:gate_candidates: caption 150 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:deal: caption 111 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:leap: caption 156 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:chrono: caption 148 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:cost: caption 157 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:degree_breakdown: caption 103 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:degree_matched: caption 64 words.
- 🟢 PASS **[FG-Caption-Detail]** fig:alignment_law: caption 75 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:badview_factorial: caption 68 words.
- 🟢 PASS **[FG-Caption-Detail]** fig:anchors: caption 61 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:heterophilic: caption 103 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:webkb_signed: caption 90 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:cross_graph: caption 89 words.
- 🟢 PASS **[FG-Caption-Detail]** tab:alignment_ablation: caption 75 words.
- 🟢 PASS **[FG-Layout-Ref]** 20 of 20 figures and tables are referenced in the text.

# Phase 3: LLM rule review

## B01 — General Principles (G.1–G.5)

Scope: the whole of `paper/main.tex` (abstract, every section, every caption, appendix) and every table in `paper/tables/*.tex`. All numbers below were checked again against the tables. Phase 2 (`phase2_results.md`) only marks G.1–G.5 as "LLM" rules and has no script findings for them, so there was nothing from it to double-check.

Severity counts: 🔴 5 · 🟡 31 · 🟢 8 · 🔵 6

---

### G.1 — Write for the reader; no new terminology unless absolutely necessary

#### Inventory of terms and names the paper coins

| Term (searchable) | What it is | Needed? |
| :-- | :-- | :-- |
| `PGJ` / `Platonic Graph Alignment (\method)` | name of the label-free structural score | One method name is fine, but the acronym is wrong (see 🔴 below) |
| `degree gate`, `the gate`, `degree-adaptive fusion`, `degree-adaptive rule`, `degree-adaptive weighting`, `fusion rule`, `mixing rule` | the main contribution, $w=d/(d+\tau_0)$ | Needed, but under **one** name. Right now it has 6+ names |
| `Spectral-PPR` | training-free encoder variant | Needed (one of the two encoders) |
| `SIGReg-JEPA`, `Uniform-marginal neural SIGReg-JEPA`, `uniform-node SIGReg`, `uniform-node Epps-Pulley regularization` | the neural encoder | One name is needed. The other three phrasings are not |
| `symmetric bilevel SIGReg + $P^\star(Z)$`, `Bilevel + $P^\star$`, `neural bilevel predictor JEPA` | heterophily variant | Used only in §2 and §4.8. One name would do |
| `GCV-Ridge-Polar` (16 uses) | the alignment estimator | Borderline. "the ridge-then-polar map" would read more easily, but the name is used consistently |
| `BadView-SSL`, `Sup-MLP-Link` / `Sup-MLP`, `GraphSAGE-ColdStart`, `Text-kNN-Struct` | baseline labels | Acceptable as table labels. `Sup-MLP` vs `Sup-MLP-Link` is inconsistent |
| `AnonGCN`, `EmbGCN`, `EmbTable`, `GoodView`, `BadView` | cells of Table 4 | Never defined in the text or the Table 4 caption |
| `AutoShrink (hard PCA cap)` | Table 5 row | Appears only in the table, never in the text. Drop it and keep "hard PCA cap" |
| `Mutual-10NN alignment` | diagnostic | Needed, and defined at first use (🟢) |
| `alignment-law sweep` | Fig. 1 caption | Not needed (the section is titled "Choosing a Text Encoder…") |
| `world-explained fraction $\rho$` | Fig. 2 metric | Never defined |
| `Cross-Graph Hub Transfer` | §4.9 title | "Hub" is never explained, and the experiment is about new-to-new links, not hubs |
| `cross-degree calibration` | interpretation of the gate | Acceptable as a descriptive phrase |
| `zero-toggle`, `whitening toggles`, `dataset-specific switch` | jargon for "no per-dataset whitening choice" | Not needed |
| `earlier, unregularized version of the pipeline`, `earlier aligner`, `Signed + $P_S$, earlier` | the author's own previous pipeline | Not needed (see 🟡 below) |
| `Platonic-Wiki-BERT`, `OpenAI emb-3` | short names for external encoders | Acceptable. The first is defined in App. B |

#### Findings

- 🔴 **G.1** `Platonic Graph Alignment (\method)` (line 78) and the algorithm caption `Platonic Graph Alignment (\method)` (line 223), where `\newcommand{\method}{PGJ\xspace}` (line 35). The acronym PGJ does not match its expansion: "Platonic Graph Alignment" gives PGA. Readers will try to decode the "J" (presumably JEPA, but Spectral-PPR is not a JEPA). **Fix:** either rename the method so the acronym matches (e.g. "Platonic Graph JEPA" if that is the intent), or change the macro to match "Platonic Graph Alignment".
- 🟡 **G.1** The main contribution has many names: `degree gate` (13×), `the gate` (43×), `degree-adaptive fusion` (14×), `fusion rule` (9×), `degree-adaptive rule`, `Degree-adaptive weighting helps the tower`, `the mixing rule, our main contribution`. The abstract introduces it only as `this degree gate`, and the introduction never names it ("Our answer is a degree-adaptive fusion rule…", then `First, the degree gate itself matters.`). **Fix:** define the name once in the introduction ("we call this rule the *degree gate*") and use only that name. Keep "degree-adaptive fusion" for the title only, or not at all.
- 🟡 **G.1** The author's development history is visible throughout: `an earlier, unregularized version of the pipeline` (abstract-level intro line 91, lines 257, 366, 511), `run with the earlier aligner` (lines 263, 330, 334), `Signed + $P_S$, earlier (structure)` (Table 2), `$^{\dagger}$Platonic-Wiki-BERT negative-control rows use the earlier, unregularized aligner` (Table 1). The reader has to keep two pipelines in mind, and one of them exists only in the authors' history. **Fix:** rerun these rows with the current pipeline, or present the old pipeline once as a named ablation baseline (e.g. "Procrustes-only"), defined in one place.
- 🟡 **G.1** `\paragraph{Regularized Spectral-PPR oracle.}` (line 190). Theorem 2 uses "structural oracle" for a scorer that sees the unseen node's edges. Spectral-PPR is not an oracle. **Fix:** retitle as "Regularized Spectral-PPR."
- 🟡 **G.1** `world-explained fraction $\rho$` (Fig. 2 caption, line 160; text line 164) is used but never defined. **Fix:** define it in one clause, or put the definition in the appendix and refer to it.
- 🟡 **G.1** `the EmbTable + GoodView cell reproduces` (line 342): `AnonGCN`, `EmbGCN` and `EmbTable` are not defined in the text or in the Table 4 caption. **Fix:** add to the Table 4 caption "AnonGCN: 2-layer GCN over 7 anonymous features; EmbGCN: the same GCN over learnable per-node embeddings; EmbTable: per-node embeddings without message passing."
- 🟡 **G.1** `\subsection{Cross-Graph Hub Transfer}` (line 370): "hub" does not appear in the section. **Fix:** "Cross-Graph Transfer."
- 🟡 **G.1** `alignment-law sweep` (Fig. 1 caption, line 330), `AutoShrink (hard PCA cap)` (Table 5), `zero-toggle GCV-Ridge-Polar` (line 368), `zero manual whitening toggles` (Table 5 caption, line 509): these are names readers never need. **Fix:** "the sweep of Section 4.5", "hard PCA cap", and "with no per-dataset whitening choice".
- 🟡 **G.1** `Sup-MLP-Link` (text, 6×) vs `Sup-MLP` (Table 1 header and caption, 3×). **Fix:** use one label.
- 🟢 **G.1** `Label-free Mutual-10NN alignment (the average fraction of shared top-10 nearest neighbors between topology and text spaces)` is defined at first use. Good/bad views are defined at first use (line 76).
- 🔵 **G.1** Counting only names a reader must remember to follow the main results, the paper has about 8: the gate, PGJ, Spectral-PPR, SIGReg-JEPA, GCV-Ridge-Polar, BadView-SSL, Mutual-10NN, and bilevel $P^\star$. The guide notes that most good papers have one. The gate and PGJ are the two essential ones. The others could be described rather than named, or confined to the section that uses them.

---

### G.2 — Most significant contributions stated explicitly and concisely, and repeated

- 🟢 **G.2** The main contribution is stated explicitly and repeated: in the introduction (`Our answer is a degree-adaptive fusion rule that gives the structural score the weight $w = d/(d+\tau_0)$`), the teaser caption (`The gate is the paper's main contribution`), the method overview (`Section~\ref{sec:fusion} describes the mixing rule, our main contribution`), and the conclusion (`Our controls locate the gain in the gate.`). The title agrees with it.
- 🟡 **G.2** The abstract never says which contribution is the main one. It moves from the gate (`We study a one-parameter rule…`) to PGJ (`As a label-free structural score, we map…`) to theory (`We also bound cold-start score error…`) without ranking them. **Fix:** add one sentence, e.g. "Our main contribution is this gate; we also give a label-free structural score for it (PGJ) and a bound on its error."
- 🟡 **G.2** The introduction's contribution statement cannot be read in 2–3 sentences. `Experiments across 285 synthetic worlds and five Text-Attributed Graphs (TAGs) support three main findings.` (line 87) opens a 333-word paragraph with about 25 numbers. Two more findings paragraphs follow (lines 89 and 91). The second lists five more results (Mutual-10NN, the view control, WebKB, anchors, and cross-graph transfer), one of which (transfer) the paper itself calls a negative result. **Fix:** put a 2–3-sentence summary at the end of the paragraph on line 74 (the gate; the conditions under which it helps; PGJ as one label-free input to it). Cut the numbers in line 87 down to the key ones. Move most of line 91 to the experiments section.
- 🟡 **G.2** The theory is presented as a contribution in the abstract and introduction (`Under a latent-position graphon model, we prove that cross-modal misalignment bounds cold-start link-score error…`, line 78), but it does not concern the main contribution. The Limitations section says it `does not derive the degree gate`. **Fix:** say in the introduction that the theory supports the PGJ structural score, not the gate.

---

### G.3 — A story with a real conflict, resolved by the work

- 🟢 **G.3** There is a conflict, and the gate resolves it: GNNs `vanish when a query node has degree zero`, and text-only scoring `ignores the multi-hop topology around the existing node on the other end of a candidate link`. The abstract makes the same point compactly (`Yet the existing node at the other end of a candidate link often has many edges.`).
- 🟡 **G.3** The tension the motivation sets up is not the one the evidence resolves. The introduction motivates the gate by reliability: `what its neighborhood says is more reliable the more edges it has`. §3.1 does the same (`low-degree nodes carry higher structural variance`). But §4.3 concludes `We therefore read $w(d_u)$ as a degree-dependent calibration of structure against text across candidates, not as an estimate of how reliable each node's structure is.` **Fix:** set the conflict up as the one the data support. A fixed weight is wrong somewhere because structure is useless at low degree and strongest at high degree (Table 8), so candidates of different degrees need different mixes. Drop the per-node reliability framing.
- 🟡 **G.3** The obvious way around the conflict, a constant mixing weight, is never raised in the motivation. It first appears as a baseline in the findings paragraph. The guide asks the motivation to make the reader feel "there is no easy way around it." **Fix:** in the paragraph on line 74, say that the natural fix is a single fusion weight, and why that cannot be right across degrees. Then the gate is the resolution.
- 🟡 **G.3** The introduction runs a second, competing story: paragraphs 3–4 (lines 76–78: the Platonic Representation Hypothesis, JEPAs, and good vs bad views) motivate PGJ, not the gate. After the line 74 "our answer", the reader meets a second motivation. **Fix:** shorten lines 76–78 to "one label-free source of the structural score is…", and move the JEPA and good-view background to the method or related work.

---

### G.4 — Most experiments support the core contributions

The core contributions are (i) the gate and (ii) PGJ as a label-free input to it.

| Subsection | Words | Class |
| :-- | --: | :-- |
| Fig. 2 / §2 theory verification | — | Side for the gate. Supports the theory and PGJ |
| 4.2 Main Results | 385 | Core (PGJ+gate vs text and baselines). Its Platonic-Wiki-BERT paragraph (line 263) is side |
| 4.3 The Gate across Structural Scores (two-tower, gate ablation, gain source, DEAL, LEAP, arXiv, cost) | 2,209 | Core |
| 4.4 Degree Breakdown | 538 | Core (the mechanism behind the gate) |
| 4.5 Choosing a Text Encoder without Labels | 325 | Side (earlier aligner) |
| 4.6 Capacity Versus View Control | 355 | Side (a null result about the theory) |
| 4.7 Few-Shot Anchor Scaling | 294 | Side (uses a different, simpler aligner) |
| 4.8 Heterophilic Graphs | 300 | Mixed: core for $P_S$, but the gate is not isolated |
| 4.9 Cross-Graph Hub Transfer | 197 | Side (negative result, `We do not use cross-graph transfer in \method's scores.`) |
| App. C Alignment ablation | — | Supports PGJ |

- 🟢 **G.4** By length, most of the experimental text is core: 4.2–4.4 make up about 3,130 of 4,600 words (≈68%). The gate is tested against the essential baselines (a constant weight, a constant weight with a popularity prior, a per-degree logistic fit), on two kinds of negatives plus exact-degree and full ranking, and across three other scorers (two-tower, DEAL, LEAP) and a chronological split.
- 🟡 **G.4** Every gate control uses one text encoder. Table 10 (`SBERT, 3 seeds`), Table 13 (`SBERT`), Table 12 (`SBERT`), Table 14 (`SBERT`), and Tables 8 and 9 (`SBERT, SIGReg-JEPA`). The gate-vs-constant claim therefore rests on SBERT only, although Table 1 has four other encoders. **Fix:** add a fixed-$w$ column to Table 1 (all 16 rows), or run Table 10 for LLM2Vec and OpenAI emb-3 on at least two graphs.
- 🟡 **G.4** Four of the eight experiment subsections (4.5, 4.6, 4.7, 4.9) are side analyses, and two of them (4.5 and part of 4.2) use the earlier aligner. **Fix:** move 4.6, 4.7 and 4.9 to the appendix, and keep one paragraph each in the main text if needed. That frees space for the encoder-generality evidence above.
- 🔵 **G.4** No experiment connects the theory to the gate. This is consistent with the Limitations statement but worth noting: the theory section takes up main-text space without supporting the main contribution.

---

### G.5 — No overclaiming; claims carry their conditions

#### 🔴 Must fix

- 🔴 **G.5** Introduction, line 91: `one orthogonal map transfers zero-shot across disjoint graphs with up to 98.7\% retention`. §4.9 calls this experiment `a negative result`: `Raw target text cosine beats $Q_{\mathrm{src}}$ on all six pairs`, and $Q_{\mathrm{src}}$ is about as good as source-text PCA, which uses no edges (Table 3: e.g. Cora→CiteSeer $Q_{\mathrm{src}}$ 0.409 vs source PCA 0.408 vs raw text 0.466). The introduction presents it as a success. **Fix:** delete it from the introduction, or state it as a negative result ("…keeps up to 99% of a target-fitted map's MRR but never beats raw text cosine or text PCA").
- 🔴 **G.5** Introduction, line 74: `The rule works with any structural score that can compare an existing node with a text-only new node, and we find that it, rather than the structural encoder, is what makes structure useful in cold start.` (1) The paper's own LEAP result contradicts "works with any": `So the gate is not a general-purpose fusion rule` (line 292). (2) Table 10 shows that most of the gain over text often comes from fusion at a **constant** weight, not from the gate. With random negatives on WikiCS SIGReg-JEPA, text 0.233 → fixed $w$ 0.443 → gate 0.456, so the gate adds 6% of the gain. On BookHis it adds 25% (0.314 → 0.424 → 0.461), and on PubMed 40% (0.382 → 0.436 → 0.472). Structure is useful without the gate on dense graphs. **Fix:** "The rule can be applied to any structural score that compares an existing node with a text-only new node; it improves three of the four we test over a constant weight."
- 🔴 **G.5** Teaser caption, line 83: `The gate is the paper's main contribution: it beats a constant mixing weight on every graph we test and also improves supervised structural scores`. This holds only on the five random-split graphs. On arXiv the gate loses to a constant weight with the standard grid (line 296: `$-0.003$ for SIGReg-JEPA, $-0.020$ for Spectral-PPR`), and Spectral-PPR ties it on exact-degree candidates even with the widened grid. Among supervised scores, the gate does not improve LEAP (2 wins, 4 losses in Table 14), and on arXiv it does not improve the two-tower model (`0.584 versus 0.586`). **Fix:** "…it beats a constant mixing weight on all five random-split graphs and improves two of three link-trained structural scores (two-tower and DEAL, not LEAP)."
- 🔴 **G.5** Introduction, line 87: `but popularity alone beats gated \method with random negatives`. The score that beats it is `Text + degree prior` (Table 15: 0.675 vs 0.658 and 0.603), not popularity alone. No degree-only arXiv score is reported. The abstract has the right wording (`a text-plus-popularity score`). **Fix:** "but text cosine plus a popularity prior beats gated \method with random negatives."

#### 🟡 Should fix

- 🟡 **G.5** Several claims attribute the gain to the gate or to how much structure is trusted, against the Table 10 numbers above. Conclusion: `The structural score matters less than how much it is trusted` and `Our controls locate the gain in the gate.` Related Work: `so we attribute most of our gain to the fusion rule rather than to the structural encoder`. Fig. 4 caption: `so the gain comes from the fusion rule`. On WikiCS and BookHis, fusing at a constant weight gives most of the gain over text. **Fix:** separate the two claims. Fusing structure with text gives most of the gain over text, and the gate adds 0.006–0.057 MRR over the best constant weight. Drop "matters less than how much it is trusted."
- 🟡 **G.5** Introduction, line 87: `with the same gate the two-tower model and DEAL score higher than \method on PubMed, WikiCS and BookHis`, and the abstract: `Link-supervised structure scores higher there`. On WikiCS LLM2Vec, fused Spectral-PPR beats the gated tower (Table 6: 0.564 vs 0.557; §4.3 itself says `Fused Spectral-PPR has the best MRR on three of the seven rows (… WikiCS LLM2Vec)`). With degree-matched negatives on WikiCS, DEAL+gate ties Spectral-PPR (0.598 vs 0.599). **Fix:** "…score higher than \method on PubMed and BookHis, and on WikiCS except for Spectral-PPR with LLM2Vec."
- 🟡 **G.5** Related Work, line 379: `it comes within 0.014 MRR of our fused structural scores on Cora and CiteSeer and beats them on PubMed, WikiCS and BookHis`. Against fused Spectral-PPR on Cora the gap is 0.018 (0.402 vs 0.384), and the tower does not beat Spectral-PPR on WikiCS LLM2Vec. **Fix:** "of fused SIGReg-JEPA", as the Limitations section and the Fig. 4 caption already say.
- 🟡 **G.5** Abstract: `its training-free spectral variant trains 4 to 20 times faster than a tuned two-tower model on the three larger graphs`, repeated in the introduction (line 87). The paper also runs arXiv, which is the largest graph (369k observed edges), and there Spectral-PPR is only 1.8× faster (Table 7: 38.9 s vs 69.9 s). "The three larger graphs" reads as including it. **Fix:** "on PubMed, WikiCS and BookHis (1.8× on arXiv)".
- 🟡 **G.5** Abstract: `this degree gate beats the best constant mixing weight on five text-attributed graphs, also with degree-matched negatives and when each new node ranks all observed nodes`. Every result behind this sentence uses SBERT (see G.4). **Fix:** add "(SBERT text)" or extend the evidence.
- 🟡 **G.5** Abstract: `the gate also improves a supervised two-tower model and DEAL over their best constant weight`. For DEAL it is 8 wins and 2 ties out of 10, and for the two-tower model no confidence intervals are reported (gains of 0.007–0.047 over 3 seeds). **Fix:** "…improves the two-tower model on all seven rows and DEAL in 8 of 10 cases (2 ties)".
- 🟡 **G.5** Abstract: `PGJ beats text cosine on all 16 configurations and LEAP on all five graphs`. LEAP is the author's own port, with a changed training procedure (`we train its connector`), and `On PubMed, WikiCS and BookHis LEAP's selected epoch is within 1{,}000 of the cap on most seeds` (Table 14 caption), so it may be undertrained. **Fix:** "…and our port of LEAP on all five graphs", and repeat the epoch-cap caveat in the LEAP paragraph.
- 🟡 **G.5** Conclusion: `The gate also improves a supervised two-tower model over its best constant weight, and does the same for DEAL on every graph with random negatives` comes before the arXiv sentence and does not mention that on arXiv the two-tower model loses (0.584 vs 0.586). Also `Under chronological arrival on ogbn-arxiv the gate still beats one constant weight` leaves out that this holds only after widening the $\tau_0$ grid, and that Spectral-PPR ties on exact-degree candidates. **Fix:** add "on random splits" to the first sentence, and "once $\tau_0$ may exceed 20" to the second, as the abstract does.
- 🟡 **G.5** Introduction, line 91: `view design alone has no consistent effect on real graphs`, and Related Work: `where we find no consistent effect on real graphs`. The control covers two graphs (Cora and WikiCS), one encoder (SBERT), and one training setting, and the effect flips with the initialization scale (line 346). **Fix:** "on Cora and WikiCS under one training setting".
- 🟡 **G.5** Introduction, line 91: `GCV-Ridge-Polar alignment with degree-adaptive fusion lifts MRR by 39\% to 69\% over the structure-only scores of an earlier, unregularized version of the pipeline`. This headline compares a fused score with a structure-only one, and the fused WebKB scores have std 0.083–0.110 over 5 seeds (Table 2). The like-for-like gain is 19–34%. **Fix:** lead with the like-for-like number, or drop the comparison to the earlier pipeline from the introduction.
- 🟡 **G.5** Introduction, line 91: `correlates with structure-only zero-edge MRR (Pearson $r = 0.926$ …) and, within every graph and good-view structural encoder, ranks the best text encoder first in sample`. It leaves out that the sweep used the earlier aligner, that the within-graph correlation is absent on PubMed (−0.175) and BookHis (0.065), and that PubMed and BookHis have only 3 and 2 candidate encoders. **Fix:** add "(with the earlier aligner)" and "with two to five candidate encoders per graph".
- 🟡 **G.5** §3.1, line 174: `observed structural vectors $s_u$ have low variance` and `low-degree nodes carry higher structural variance`. No measurement backs either statement, and §4.3 rejects the reliability reading. **Fix:** report the variance by degree bucket, or remove both clauses.
- 🟡 **G.5** Related Work, line 379: `a single global orthogonal map $Q$ backed by spectral error bounds`. The Limitations section says the theory `does not cover the rectangular ridge-then-polar estimator we deploy`. **Fix:** "motivated by spectral error bounds for whitened population encoders".
- 🟡 **G.5** Related Work, JEPAs paragraph, line 388: `on its own it trails text cosine on sparse citation graphs`. On PubMed, structure-only SIGReg-JEPA beats text cosine with LLM2Vec (0.402 vs 0.314) and RoBERTa (0.391 vs 0.377) (Table 1), and §3.1 groups PubMed with the sparse citation graphs. **Fix:** "on Cora and CiteSeer" (as in the introduction).
- 🟡 **G.5** §4.8, line 368: `raises structure-only MRR by 44.3\% over unwhitened Procrustes (0.167 to 0.241)`. Table 5 gives `Unwhitened Stiefel` on Amazon as 0.169, which is a 42.6% gain. **Fix:** make the text match the table, or say which run each number comes from.

#### 🟢 Checked and holds

- 🟢 **G.5** Recomputed from the tables, these counts all match. PGJ fused beats text cosine on 16/16 public rows (Table 1). The gate beats the tower's fixed $w$ on 7/7 rows (Table 6). For LEAP the gate has 2 wins, 4 ties and 4 losses (Table 14 $^{+/-}$ marks). With matched negatives, gate vs fixed $w$ + prior gives 6 wins and 4 ties (Table 10). DEAL+gate beats or ties both PGJ variants in 17+3 of 20 comparisons (Table 12). Spectral-PPR is 43–59× faster than LEAP on all six graphs (Table 7). SIGReg-JEPA ≥ Spectral-PPR on 14/16 structure-only rows and 8/16 fused rows (Table 1). The gate-vs-fixed gain range is 0.006–0.057 (Tables 10 and 13).
- 🟢 **G.5** The negative results are reported plainly: `We do not claim that the JEPA structural encoder outperforms supervised link learning.`, `So the gate is not a general-purpose fusion rule`, `label-free training as such is not cheaper than link-supervised training on the largest graph`, and the whole of §4.9.
- 🟢 **G.5** The theory claims carry their conditions: `It is not a ranking guarantee.` (line 129), `Theorem~\ref{thm:coldstart}(b) is likewise a property of the product model`, `This symmetrized batch ridge solution is a heuristic`, and `we do not prove a bound connecting the two` (App. A).
- 🟢 **G.5** The Limitations paragraph covers the main boundaries: label-free structure is not the strongest input, LEAP, mixed per-candidate weights, the data domains, the single chronological split, ranking all candidates only for PGJ, in-sample encoder selection, the theory scope, and unmatched hubs. It matches the results.
- 🟢 **G.5** The abstract already carries the main arXiv and baseline conditions: `once $\tau_0$ may exceed 20`, `On random node splits`, `on arXiv a text-plus-popularity score and LEAP and DEAL fused with text all beat PGJ`.

#### 🔵 Notes

- 🔵 **G.5** On arXiv, the $\tau_0$ grid is widened in the same sentence that reports the gate losing on test (line 296: `…does not beat a constant weight with degree-matched negatives … so here we widen the grid`). The stated reason (validation picks the grid edge) is legitimate, but it reads as a test-driven change. Say that the widening was decided from validation alone, or report both grids in Table 15.
- 🔵 **G.5** The abstract says `As a label-free structural score`, while §4.3 says `SIGReg-JEPA's settings were tuned earlier in development`. State what they were tuned on, so "label-free" is not questioned.
- 🔵 **G.5** The WebKB structure-only numbers in §4.8, `(0.263, 0.198, and 0.255; Table~\ref{tab:alignment_ablation})`, differ from Table 11's PGJ structure column (0.263, 0.195, 0.249). Both are "GCV-Ridge-Polar + signed $P_S$", so either they are different runs or one table is stale.
- 🔵 (Outside G.*, for the reviewer of App. C) `compares five alignment regularizers` (line 509) and `it is best on three of six benchmarks` refer to Table 5, which has four rows.


## B02 Structure (a): S.1, S.4, S.5, S.6, S.7

Checked from source only (no PDF): `paper/main.tex` (all 513 lines, main body and appendix) and the table captions in `paper/tables/*.tex`. Every paragraph was read for S.1. Line numbers refer to `main.tex` and only help you find things; the quoted strings are what to search for.

Phase 2 cross-check: Phase 2 passed S.7 because a `\paragraph{Limitations.}` exists. That holds, but the content check below finds weaknesses the paragraph leaves out (see S.7).

---

### S.1: one point per paragraph

#### Introduction
- 🟢 PASS S.1, "Link prediction on attributed homogeneous graphs supports citation discovery" (L72): the cold-start setting, why GNNs fail, and text as the fallback.
- 🟢 PASS S.1, "Text, however, ignores the multi-hop topology" (L74): the degree gate as the answer to "how much to trust topology".
- 🟡 WARN S.1, "A structural score for the gate can come from a model trained on the observed edges" (L76): makes two points. (1) The gate accepts supervised scores, and we build a label-free one. (2) PRH and JEPA theory with good and bad views. Fix: move the first two sentences to the end of L74 or the start of L78, so this paragraph covers only the theory motivation.
- 🟡 WARN S.1, "We treat topology and node text as two such modalities." (L78): describes the PGJ method and then lists the three theorem results. Fix: split at "Under a latent-position graphon model, we prove".
- 🔴 FAIL S.1, "Experiments across 285 synthetic worlds and five Text-Attributed Graphs (TAGs) support three main findings." (L87): one paragraph of about 330 words that holds three numbered findings, the chronological arXiv caveat and the "label-free structure is not the strongest input" caveat. Fix: give each finding its own paragraph: (i) "First, the degree gate itself matters" up to "per-node reliability estimate"; (ii) "Second, the gate carries over" (DEAL, two-tower, LEAP); (iii) "Third, with the gate, \method beats text cosine". Then add one scope paragraph from "These results hold on random node splits." to the end.
- 🟢 PASS S.1, "Further studies clarify when the structural signal is useful." (L89): one point, the degree breakdown.
- 🔴 FAIL S.1, "Label-free Mutual-10NN alignment (the average fraction of shared top-10 nearest neighbors" (L91): five unrelated results in one paragraph: the alignment law, the view-capacity control, WebKB heterophily, anchor scaling and cross-graph transfer. Fix: keep the Mutual-10NN sentence as its own paragraph. Put the view control and WebKB in a second paragraph, or cut them. Drop the anchor and transfer clauses or move them to a short list. Cross-graph transfer is also framed wrongly here (see S.7).

#### Theoretical Analysis
- 🟢 PASS S.1, "Let a finite latent world consist of $M$ relational states" (L98).
- 🟡 WARN S.1, "On real power-law graphs, random-walk visitation weights nodes by degree rather than uniformly" (L100): this sentence is a method motivation inside a paragraph that defines the text operator and whitened encoders. It sits next to a pointer to the proofs. Fix: move it to the uniform-marginal paragraph in Section 3.2 (L200), which makes the same point.
- 🟢 PASS S.1, "Theorem~\ref{thm:coldstart}(a) relates unlabeled representation geometry to cold-start scoring" (L129): one point, the scope of Theorem 2.
- 🟢 PASS S.1, "An identity predictor minimizes" (L133).
- 🟢 PASS S.1, "Figure~\ref{fig:theory} verifies all three theorems numerically" (L164).

#### Method
- 🟢 PASS S.1, "Given an observed graph $G_{\mathrm{obs}}" (L169): the overview.
- 🟢 PASS S.1, "On dense graphs such as WikiCS (mean observed degree 25.1)" (L174): why neither score alone is enough. (Its framing is a separate S.5 issue.)
- 🟢 PASS S.1, "We combine calibrated structural and full-dimensional textual scores" (L176–183).
- 🟢 PASS S.1, "On sparse real graphs, small disconnected components create trivial eigenvalue-1 modes" (L191). 🔵 INFO: the last sentence, "On heterophilic graphs, we select the top-$k$ modes by magnitude", is a variant and could join the bilevel paragraph.
- 🟢 PASS S.1, "To scale linearly in edges without eigendecomposition" (L194–198).
- 🟡 WARN S.1, "Because the integrand is even in $t$, quadrature over half-domain knots $t \ge 0$ halves compute" (L200): a compute trick appended to the paragraph on the marginal-mismatch fix. Fix: delete it here, since Appendix B ("half-domain symmetric Epps-Pulley quadrature") already says it.
- 🟢 PASS S.1, "On heterophilic graphs (Theorem~\ref{thm:heterophily}), alternating updates" (L203).
- 🟢 PASS S.1, "Unregularized Stiefel Procrustes \citep{schonemann1966procrustes} assumes isotropic text covariance" (L208).
- 🟢 PASS S.1, "On $m$ non-isolated observed anchor nodes" (L210–218).
- 🟡 WARN S.1, "Before the polar step, ridge shrinkage damps low-variance text directions smoothly" (L220): makes two points. (1) What ridge plus polar buys, and its cost. (2) How candidates and new nodes are scored at inference. Fix: split at "Every observed candidate $u$ is centered and normalized the same way".

#### Empirical Studies
- 🟢 PASS S.1, "We evaluate strict zero-edge cold-start link prediction across five homogeneous" (L242). PASS also for "For each random seed, nodes are split 70\%" (L244) and "We evaluate five frozen text encoders" (L246).
- 🟢 PASS S.1, "Table~\ref{tab:main_results} and Figure~\ref{fig:main_bars} report the three-seed comparison" (L257).
- 🟡 WARN S.1, "while GraphSAGE-ColdStart collapses to 0.110 MRR on SBERT (and Text-kNN-Struct lags on sparse Cora at 0.289)" (L259): this aside about weak baselines interrupts the dense-versus-sparse point. Fix: move it to L257, which already compares against baselines.
- 🟢 PASS S.1, "Between the two structural encoders, neural SIGReg-JEPA matches or exceeds" (L261).
- 🟢 PASS S.1, "Platonic-Wiki-BERT \citep{balestriero2026platonicreasoning} tests Theorem~\ref{thm:align}" (L263).
- 🟢 PASS S.1, "Sup-MLP-Link uses fixed settings, so it may understate" (L270).
- 🟢 PASS S.1, "We then fuse the tower with text cosine in two ways" (L272): one long point, that the tower with the same fusion matches or beats PGJ.
- 🔴 FAIL S.1, "The two-tower comparison shows that the gate carries over to another scorer" (L276, `\paragraph{Is the degree gate needed?}`): holds three points. (1) The gate beats the best fixed weight in 20 of 20 cases. (2) A long analysis of the popularity prior. (3) Degree matching is incomplete at the top. Fix: split at "Part of the gate's advantage is popularity." Also move the last sentence, "Degree matching is also incomplete at the top", to the degree-matched discussion (L318–320) or to Limitations.
- 🟢 PASS S.1, "Table~\ref{tab:gate_candidates} asks which comparisons the gate changes." (L280): one conclusion, "cross-degree ranking". The hub-share sentence supports it.
- 🟡 WARN S.1, "A fixed weight with the popularity prior ties the gate on BookHis and for Spectral-PPR on PubMed" (L282): a full-ranking result about the prior, inside a paragraph on per-bucket optimal weights. Fix: move it to L280 or to the prior discussion from L276.
- 🔴 FAIL S.1, "DEAL \citep{hao2020deal} is the closest prior method" (L286): about 300 words that cover four comparisons: DEAL's design, PGJ versus DEAL, DEAL plus gate versus DEAL plus constant weight, and DEAL plus gate versus PGJ. Fix: split at "Fusing DEAL's cross score with text cosine through \method's degree gate". The first part becomes "PGJ versus DEAL" and the second "the gate on DEAL", which then matches the LEAP pair of paragraphs at L290 and L292.
- 🟢 PASS S.1, "LEAP \citep{samy2025leap} is a recent GNN" (L290) and "For LEAP the degree gate does not carry over." (L292).
- 🟡 WARN S.1, "Random node splits do not test what happens when new nodes arrive later" (L296): mixes the split setup with the τ0-grid story and the gate results. Fix: end the setup paragraph after "text is SBERT on title and abstract." and start a new paragraph at "With the grid of Table~\ref{tab:gate_ablation}".
- 🟢 PASS S.1, "Popularity is a much stronger signal on this graph" (L298) and "The baselines change order as well." (L300).
- 🟡 WARN S.1, "Table~\ref{tab:cost} compares training cost over three splits." (L304): makes three points: wall-clock time, parameter count ("SIGReg-JEPA stores one vector per observed node") and the cost-accuracy trade-off ("Spectral-PPR's advantage is clearest on WikiCS"). Fix: split before "Spectral-PPR's advantage is clearest", and fold the parameter-count sentence into the L306 arXiv sentence that repeats it ("stores 11.6M parameters").
- 🟡 WARN S.1, "Of the two prior cold-start methods, DEAL is cheap" (L306): mixes the cost of DEAL and LEAP with the arXiv cost results. Fix: split at "On the chronological arXiv split, with 369{,}033 observed edges".
- 🟢 PASS S.1, "Table~\ref{tab:degree_breakdown} splits test edges" (L314); "Fusion does not help in every bucket." (L316); "Table~\ref{tab:degree_matched} tests this" (L318); "Matching also shows how much of the structural score's high-degree advantage was popularity." (L320); "We tried two ways to make fused scores comparable" (L322).
- 🟢 PASS S.1, "Figure~\ref{fig:alignment_law} asks whether the quality" (L334).
- 🔵 INFO S.1, "As an in-sample selection check" (L336): short, and moves from the selection check to requirements, the theory link and future work. Acceptable as it is.
- 🟢 PASS S.1, "Across the 16 public rows in Table~\ref{tab:main_results}, SIGReg-JEPA outperforms anonymous BadView-SSL" (L342) and "Anonymous 7-dimensional features fail to recover global coordinates" (L344).
- 🟡 WARN S.1, "EmbTable + BadView is not an informative test of views" (L346): makes three points. (1) The EmbTable plus BadView cell is uninformative. (2) Theorem 2(b) is not confirmed. (3) The result is sensitive to initialization. Fix: move "These results do not show the practical bad-view penalty" and the sensitivity sentence into their own short paragraph, or into the end of L344.
- 🟢 PASS S.1, "Figure~\ref{fig:anchors} measures how many paired anchor nodes" (L357) and "We also test completely unpaired alignment" (L359).
- 🔴 FAIL S.1, "Table~\ref{tab:heterophilic} evaluates Theorem~\ref{thm:heterophily} on four real heterophilic graphs." (L366): about 330 words with four points: the earlier pipeline's collapse, the combined lift, the structure-only comparison, and isolating the signed operator in Table 11. The split point is also visible as a comma splice: "Table~\ref{tab:alignment_ablation}), Table~\ref{tab:webkb_signed} isolates the signed operator". Fix: put a period after the parenthesis and start a new paragraph at "Table~\ref{tab:webkb_signed} isolates the signed operator".
- 🟢 PASS S.1, "On 24.5k-node Amazon-ratings" (L368).
- 🟢 PASS S.1, "Table~\ref{tab:cross_graph} fits one orthogonal map" (L374): one point, that transfer is a negative result.

#### Related Work
- 🔴 FAIL S.1, "\paragraph{Inductive cold-start link prediction.}" (L379): about 350 words that mix GNNs, Cold-Brew, DEAL and LEAP with recommender systems, two separate positioning statements, the two-tower baseline result and negative-sampling evaluation. The positioning is said twice: "\method instead decouples a label-free structural encoder" and "We replace local imputation with a single global orthogonal map $Q$". Fix: split into (a) cold-start GNNs and imputation, ending with one positioning sentence; (b) recommender cold start; (c) text-only and two-tower scorers plus negative sampling. Remove one of the two positioning sentences.
- 🟢 PASS S.1, "\paragraph{Structural embeddings and text-attributed graphs.}" (L382), "\paragraph{Graph self-supervised learning.}" (L385) and "\paragraph{JEPAs and Platonic alignment.}" (L388).

#### Conclusion and Discussion
- 🔴 FAIL S.1, "Cold-start link prediction does not have to choose between text and structure." (L392): about 280 words covering the gate's evidence, its interpretation, its carry-over to other scores, the chronological caveat, the strength of supervised structure, the cost of Spectral-PPR and Mutual-10NN. Fix: split into (i) what the gate is and why it works, up to "rather than a measure of each node's reliability."; (ii) where it does and does not carry over (DEAL, two-tower, LEAP, arXiv); (iii) what this implies for structural scores (supervised versus label-free, cost, encoder selection).
- 🟢 PASS S.1, "Two empirical negative controls delineate the theoretical boundary" (L394) and "Two architectural limits define practical scope." (L396): each announces its two items.
- 🟡 WARN S.1, "\paragraph{Limitations.} Our evidence has six limits." (L399): one paragraph of about 370 words. The "Third" item alone holds four limits: domain and English text, small WebKB, random splits plus the arXiv result, and full ranking only for PGJ. Fix: use an itemize list with one item per limit, and split "Third" into a scope item and a protocol item.
- 🟢 PASS S.1, "These boundaries point to three open directions" (L401).

#### Appendix
- 🟢 PASS S.1: all proof paragraphs (L419–481), "\paragraph{Splits and text encoders.}" (L487), "\paragraph{Structural JEPA training.}" (L490), "\paragraph{GCV-Ridge-Polar alignment and fusion calibration.}" (L493), both LEAP port paragraphs (L500, L502), and the ablation paragraphs (L509, L511).
- 🟡 WARN S.1, "\paragraph{View controls and unpaired alignment.}" (L496): two unrelated settings in one paragraph. Fix: split at "For unpaired alignment ($m = 0$)" and give it its own `\paragraph{Unpaired alignment.}`.

---

### S.4: no method-level details in the introduction

- 🔴 FAIL S.4, "fit by ridge regression with Generalized Cross-Validation (GCV) and no manual whitening switches" (L78): estimator and tuning details. "Whitening switches" has no meaning yet, because the problem they solve appears only in Section 3.3. Fix: "...with one closed-form orthogonal map $Q$ fit on observed nodes."
- 🔴 FAIL S.4, "a negative-free JEPA trained on personalized PageRank (PPR) node pairs with uniform-node Epps-Pulley regularization, or a training-free Spectral-PPR decomposition" (L78): training-objective detail. "Uniform-node Epps-Pulley regularization" cannot be understood before Section 3.2. Fix: "either a negative-free JEPA trained on random-walk node pairs or a training-free spectral decomposition."
- 🟡 WARN S.4, "(its encoder and map use no link labels or negative edges; the gate's $\tau_0$ is still chosen on validation links)" (L78): a protocol detail in a parenthesis. Fix: move it to Section 3.1, or shorten it to "label-free".
- 🟡 WARN S.4, "that same-node corruption incurs a nuisance floor in a constructed product-nuisance model, and that $P_S$ recovers signed link structure" (L78): theorem-level jargon ("nuisance floor", "product-nuisance model", $P_S$) given without context. Fix: state the main theorem in plain words and leave the other two to Section 2.
- 🟡 WARN S.4, "(0.006 to 0.057 Mean Reciprocal Rank, MRR), and with degree-matched negatives it never loses to a constant weight plus an explicit popularity prior (6 wins, 4 ties" (L87): win, tie and range counts belong in Section 4.3. Fix: keep one headline number.
- 🔴 FAIL S.4, "once its $\tau_0$ grid is widened" (L87): a hyperparameter-grid detail. Also repeated in the abstract as "once $\tau_0$ may exceed 20". Fix: drop it from the introduction and say that the gate still beats a constant weight on the chronological split.
- 🟡 WARN S.4, "(Pearson $r = 0.926$ across 60 configurations; $r = 0.812$ without the bad-view baseline)" (L91): sweep-level statistics. "The bad-view baseline" is not yet defined as a method. Fix: keep one coefficient, or none.
- 🔴 FAIL S.4, "comes from its anonymous input features" (L91): "anonymous input features" is explained only in Section 4.1 (L246). Fix: drop it from the introduction, or say "comes from its input features, not its views".
- 🔴 FAIL S.4, "On heterophilic WebKB, GCV-Ridge-Polar alignment with degree-adaptive fusion lifts MRR by 39\% to 69\% over the structure-only scores of an earlier, unregularized version of the pipeline (19\% to 34\% when both use structure only)" (L91): it names an undefined estimator ("GCV-Ridge-Polar"). It also compares against "an earlier, unregularized version of the pipeline", which readers never see and which is an internal development artifact. Fix: remove it from the introduction.
- 🟡 WARN S.4, "3.1\% paired anchors suffice to beat text cosine on WikiCS" (L91): the introduction never defines "anchors". Fix: remove, or say "a few hundred matched nodes".
- 🔵 INFO S.4, "Experiments across 285 synthetic worlds" (L87): needs Section 2 for context. Harmless, but it could go.
- 🟢 PASS S.4: L72 and L74 stay at the level of the problem and motivation. The gate formula $w = d/(d+\tau_0)$ is the contribution itself, so it belongs in the introduction.

---

### S.5: core-contribution sections long and detailed enough

The paper calls the gate its main contribution ("The gate is the paper's main contribution", Fig. 1 caption; "the mixing rule, our main contribution", L169).

- 🟡 WARN S.5, "\subsection{How Much to Trust Structure: Degree-Adaptive Fusion}" (L171): the core-contribution subsection is the shortest in Method, two paragraphs plus one equation (about 250 words). The encoder subsection (L185–203) and the alignment subsection (L205–220) are each about three times longer. Fix: add a paragraph that explains why the gate works, using the "cross-degree calibration" reading from L280–282. State the τ0 grid, and point to the fixed-weight and popularity-prior alternatives tested in Section 4.3.
- 🟡 WARN S.5, "low-degree nodes carry higher structural variance" (L174), and the introduction's "what its neighborhood says is more reliable the more edges it has" (L74): the method motivates the gate as a per-node reliability estimate. The experiments conclude the opposite: "not as an estimate of how reliable each node's structure is" (L282). Fix: reword the motivation in L74 and L174 to match the cross-degree calibration finding, or state the reliability idea as the starting intuition and say that Section 4.3 revises it.
- 🟡 WARN S.5, "The scalar calibration moments $(\mu_S, \sigma_S, \mu_T, \sigma_T)$ are estimated strictly on random non-isolated pairs inside $V_{\mathrm{obs}}$" (L183): it does not say which structural score is computed for an observed pair: $\langle P_S s_u, s_{u'}\rangle$, or $\langle P_S s_u, \hat{s}_{u'}\rangle$ with the second node's mapped text. The two have different moments, and the test-time score uses $\hat{s}_v$. Fix: say which one.
- 🟡 WARN S.5, "so here we widen the grid to 500" (L296) and "extending the grid to 500" (L292): the widened τ0 grid is never listed. Appendix B gives only "$\tau_0 \in \{0.1, 0.5, 1.5, 3.0, 8.0, 20.0\}$" (L493). Fix: list the widened grid in Appendix B.
- 🔵 INFO S.5: the experimental support for the core contribution is long and detailed: Section 4.3 with Tables 10, 12, 13, 14 and 15, plus Section 4.4. The thinness is only in the Method description, not the evidence.
- 🟢 PASS S.5: the PGJ components (encoders, alignment, Algorithm 1, Appendix B) are fully specified.

---

### S.6: failure cases shown

- 🟢 PASS S.6: the paper reports many failure regimes explicitly:
  - fusion trails text on low-degree buckets: "Fusion does not help in every bucket." (L316)
  - the gate fails for LEAP: "For LEAP the degree gate does not carry over." (L292)
  - chronological arXiv: "label-free structure is not competitive with link-trained baselines" (L300)
  - Roman-empire: "structure-only alignment stays near chance (0.527 ROC-AUC" (L394)
  - cross-graph transfer: "simpler baselines make this a negative result" (L374)
  - unpaired alignment: "remains sensitive to discrete sign and reflection flips on SBERT" (L359)
  - CiteSeer Platonic-Wiki-BERT: "the sole configuration where Sup-MLP-Link edges ahead" (L263)
  - views: "view design shows no consistent effect" (L344)
- 🟡 WARN S.6: every failure is an aggregate number. There is no concrete example of a single test edge or query, for instance on WikiCS, where a low-degree true endpoint (8 to 15 edges) is outranked by high-degree negatives under the gate. That is the mechanism L316 describes ("one ranking compares differently mixed scores"). Fix: add one appendix figure or table with 2–3 queries showing the true endpoint, the top-ranked negatives with their degrees and weights $w$, and the text and structure z-scores. A concrete case shows readers what the gate does when it breaks.
- 🔵 INFO S.6: the Roman-empire numbers appear only in the conclusion ("fused scoring reaches 0.057 MRR versus 0.054 text cosine", L394), with no table and no experimental subsection. Fix: give them a row in Table 2 or a sentence in Section 4.9, so that this failure case is reported in the results.

---

### S.7: limitations discussed, and matching the weaknesses the experiments reveal

- 🟢 PASS S.7, "\paragraph{Limitations.} Our evidence has six limits." (L399): explicit and specific. It covers supervised structure being stronger, the LEAP failure, the low-degree loss, domain and split scope, the arXiv result, full ranking only for PGJ, in-sample encoder selection, the theory gap ("does not derive the degree gate") and unmatched hubs on Cora and CiteSeer. The counts check out (six ordinal items).
- 🔴 FAIL S.7, "one orthogonal map transfers zero-shot across disjoint graphs with up to 98.7\% retention" (L91): the introduction presents cross-graph transfer as a positive result. Section 4.10 calls it a negative result ("simpler baselines make this a negative result... Raw target text cosine beats $Q_{\mathrm{src}}$ on all six pairs", L374), and Table 3's caption agrees. The limitations never mention it. Also, 98.7% does not appear in Table 3, whose maximum Ret. is "99\%". Fix: remove the clause from the introduction, or rewrite it as "and transfer to unseen graphs is not better than text cosine". Optionally add the point to the limitations.
- 🟡 WARN S.7, "Finally, on Cora and CiteSeer the highest-degree endpoints cannot be degree-matched" (L399): understates the result in Section 4.3, "the matched negatives' mean degree stays below that of the positives' existing endpoints on every graph (for example, 69.3 versus 93.3 on WikiCS)" (L276). Fix: say that degree matching is incomplete at the top on every graph, and worst on Cora and CiteSeer.
- 🟡 WARN S.7, "SIGReg-JEPA's settings were tuned earlier in development" (L304): this tuning asymmetry also affects the accuracy comparisons, not only cost. Every baseline is tuned per seed on validation, while SIGReg-JEPA's settings came from earlier development. The limitations do not mention it. Fix: add it to the limitations and say whether that tuning used the same splits.
- 🟡 WARN S.7, "run with the earlier aligner" (L263, L330, L334) and "This experiment uses a simpler low-anchor aligner instead of GCV-Ridge-Polar" (L357): the alignment-law, 20-pair-sweep and anchor-scaling results do not use the final pipeline. The limitations do not mention this. Fix: add one sentence to the limitations.
- 🟡 WARN S.7, "Second, Stage 1 is transductive over $G_{\mathrm{obs}}$" (L396) and "the empirical case for good views over bad views on real graphs remains open" (L396): real limitations that sit outside the Limitations paragraph, under the heading "Two architectural limits define practical scope", so readers who look for limitations find them split across L394–L399. Fix: merge L394–L396 into the Limitations list, or label them clearly as limitations.
- 🟡 WARN S.7, "SIGReg-JEPA takes 297\,s there, longer than the tower or DEAL, and stores 11.6M parameters" (L306): the label-free neural encoder grows with the graph (one vector per node) and is not cheaper at arXiv scale. This scaling weakness is missing from the limitations. Fix: add it, next to the point that the cost advantage belongs only to Spectral-PPR.
- 🟡 WARN S.7, "with validation choosing $\tau_0 = 20$, the top of the grid" (L296) and "Its selected $\tau_0$ is 20, the top of our grid, on every split" (L292): the default τ0 grid hits its upper edge on arXiv and for LEAP. The paper does not report whether it also hits the edge on the five random-split graphs, and the limitations do not discuss how sensitive the results are to the grid. Fix: report the selected τ0 per graph in Appendix B, and add a limitation if they sit at the edge.
- 🔵 INFO S.7, "which is within one to two seed standard deviations" (L272): several comparisons rest on 3 seeds with small margins. A short note on statistical power in the limitations would help. The bootstrap intervals cover test edges, not seeds.


## B03: Structure (S.8–S.12)

Source: `paper/main.tex` (513 lines), and `paper/tables/*.tex`, which hold no headings. Judged from the source, since there is no compiled PDF. I re-measured the Phase 2 script results and they agree, apart from the notes below.

Section outline: Introduction · Theoretical Analysis (3 subsections) · Method (3 subsections, plus `\paragraph`s) · Empirical Studies (9 subsections) · Related Work (4 `\paragraph`s) · Conclusion and Discussion (with `\paragraph{Limitations.}`) · Appendix A Proofs (3 subsections) · Appendix B Implementation Details (`\paragraph`s only) · Appendix C Alignment-Regularizer Ablation (no subsections).

### S.8: Related work placed before the conclusion

- 🟢 PASS **S.8**: `\section{Related Work}` (line 376) comes right after the last empirical subsection, `\subsection{Cross-Graph Hub Transfer}` (line 370), and right before `\section{Conclusion and Discussion}` (line 390). The introduction already gives the background the reader needs early: the GNN collapse at degree 0 (line 72), JEPA and the Platonic hypothesis, and good versus bad views (line 76). So the late placement does not hurt the reader.

### S.9: Related work short (2–3 paragraphs of 6–8 lines, at most 4, each started with `\paragraph{}`)

Word counts exclude citation commands and treat inline math as one word. At about 13 words per line in an ICML column, 6–8 lines is roughly 80–105 words.

| Paragraph | Words | ≈ Lines | Verdict |
|---|---|---|---|
| `\paragraph{Inductive cold-start link prediction.}` | ~343 | ~26 | 🔴 about 3× the limit |
| `\paragraph{Structural embeddings and text-attributed graphs.}` | ~71 | ~5.5 | 🟢 |
| `\paragraph{Graph self-supervised learning.}` | ~87 | ~6.5 | 🟢 |
| `\paragraph{JEPAs and Platonic alignment.}` | ~100 | ~7.5 | 🟢 (upper edge) |

- 🟢 PASS **S.9**: Every topic starts with `\paragraph{}`, and the section has no subsections. There are 4 topics, which is the allowed maximum.
- 🔴 FAIL **S.9**: Search: `\paragraph{Inductive cold-start link prediction.}`. The paragraph runs about 343 words, roughly 26 column lines. It reads as a second results section. Cut it to about 100–130 words as follows:
  - Cut the result sentences, which already appear in Section 4.3, the introduction and the limitations:
    - "Trained and tuned on our splits, DEAL beats \method on the two densest graphs, and our degree gate improves DEAL over its best constant weight on every graph with random negatives (Section~\ref{sec:two_tower})."
    - the second half of the LEAP sentence: "on our five random splits \method beats it on every graph, with or without text fusion, and the degree gate does not improve it over a constant weight"
    - all of "We find a tuned two-tower text model to be a strong baseline: given the same degree-adaptive fusion with text cosine, it comes within 0.014 MRR … so we attribute most of our gain to the fusion rule rather than to the structural encoder (Section~\ref{sec:two_tower})."
  - Cut the repeated contrast. "We replace local imputation with a single global orthogonal map $Q$ backed by spectral error bounds … and we decide per candidate pair how much to trust structure from the existing endpoint's observed degree." says again what "\method instead decouples a label-free structural encoder from a closed-form alignment and weights structure per candidate by the existing node's degree." already said. Keep one of the two.
  - Shorten or drop "GCN \citep{kipf2017gcn}, GraphSAGE \citep{hamilton2017graphsage}, SEAL \citep{zhang2018seal}, and BUDDY \citep{chamberlain2023buddy} generalize to unseen edges …". The introduction (line 72) already lists the same four models with the same point about degree-zero collapse.
  - Optionally move "Link-prediction scores also depend on how negatives are drawn … \citep{li2023evaluating}; we therefore also report degree-matched negatives" to Experimental Setup (Section 4.1), where the choice of negatives is made.
  - What should stay: one line on GNNs at degree 0 (with H2GCN), Cold-Brew, DEAL as the closest method plus one contrast sentence, LEAP's mechanism only, recommender cold start, and text-only and two-tower fallbacks.
- 🟡 WARN **S.9**: Search: `Empirically, the aligned structural score is most useful as a degree-weighted complement to text rather than as a standalone scorer`. This closing sentence of `\paragraph{JEPAs and Platonic alignment.}` restates results rather than related work, and it keeps the paragraph at the upper edge of the length limit. Delete it. The preceding sentence, "We extend this theory to attributed graphs, bound cold-start link error, prove signed spectral recovery …", repeats the contributions from the introduction. It could shrink to one clause.
- 🔵 INFO **S.9**: Search: `\paragraph{Structural embeddings and text-attributed graphs.}`. At about 71 words, this topic is short enough to merge into the cold-start paragraph or the graph SSL paragraph. That would leave the recommended 3 topics instead of the maximum of 4. This is optional.
- 🔵 INFO **S.9**: Phase 2 matches: it reports 350 words for the first paragraph and PASS for 4 topics. Phase 2 rated the first paragraph WARN. I rate it FAIL because it is about three times the 6–8 line target, not slightly over it.

### S.10: Conclusion goes beyond the abstract

Sentence-by-sentence comparison of `\section{Conclusion and Discussion}` with the abstract (line 67):

| Conclusion sentence (searchable start) | In the abstract? | Adds beyond the abstract? |
|---|---|---|
| "Cold-start link prediction does not have to choose between text and structure." | No | Yes: a framing takeaway |
| "A new node has no edges, but the node it may link to often does, and weighting …" | Yes (abstract sentences 1–4) | Restatement |
| "Our controls locate the gain in the gate." | Implied | Mild interpretation |
| "With the component scores fixed, the gate beats the best constant weight on every graph, and its gain survives …" | Yes (abstract sentence 4) | Adds "not explained solely by node popularity" |
| "It comes mostly from ranking existing nodes of different degrees against each other, which makes the gate a cross-degree calibration …" | First half yes (abstract sentence 5) | Yes: the reading as cross-degree calibration rather than per-node reliability |
| "The gate also improves a supervised two-tower model … but it does not improve LEAP, so it is not a fusion rule for every structural score." | Yes (abstract sentence 6) | Adds an implication |
| "Under chronological arrival on ogbn-arxiv … so the case for label-free structure rests on random node splits." | Yes (abstract sentences 4 and 9) | Adds an implication about scope |
| "The structural score matters less than how much it is trusted: …" | Partly (abstract sentences 8–9) | Yes: an interpretation |
| "Label-free Mutual-10NN alignment may help choose text encoders, but this still needs validation on held-out graphs." | No | Yes |
| Paragraph "Two empirical negative controls delineate the theoretical boundary of Theorem~\ref{thm:align}." (Roman-empire; unpaired $m=0$) | No | Yes: where the theory stops applying |
| Paragraph "Two architectural limits define practical scope." | No | Yes |
| `\paragraph{Limitations.}` (six limits) | No | Yes |
| "These boundaries point to three open directions: …" | No | Yes: forward-looking |

- 🟢 PASS **S.10**: The conclusion goes well beyond the abstract. It interprets the gate as a cross-degree calibration, states that the label-free case rests on random splits, sets boundary cases for Theorem 1, gives six explicit limitations, and proposes three future directions, none of which the abstract contains. The section title is "Conclusion and Discussion", as the guide suggests.
- 🔵 INFO **S.10**: Search: `A new node has no edges, but the node it may link to often does`. About 6 of the 9 sentences in the first paragraph follow the abstract's findings in the same order. Each adds an interpretive clause, so this is not filler. Still, the paragraph could be shortened by dropping the result restatements, for example "With the component scores fixed, the gate beats the best constant weight on every graph", and keeping only the "so …" implications.
- 🔵 INFO **S.10** (structure): The limitations appear in three places: the paragraph "Two architectural limits define practical scope.", the paragraph "Two empirical negative controls delineate the theoretical boundary", and `\paragraph{Limitations.}` ("Our evidence has six limits."). Consider folding the first two into the Limitations paragraph, or labeling them as discussion, so readers find all the limits in one place.

### S.11: Short, specific titles for method and analysis sections

Standard titles are fine as they are: "Introduction", "Related Work", "Conclusion and Discussion", "Experimental Setup", "Main Results", "Implementation Details and Hyperparameters".

- 🟡 WARN **S.11**: Search: `\section{Method}`. This is the generic label the guide advises against for method sections. The subsections already carry the idea, so a descriptive title is easy to write, for example "Trusting Structure by Degree" or "Degree-Gated Fusion of Structure and Text".
- 🔵 INFO **S.11**: Search: `\section{Theoretical Analysis}`. This title is generic but acceptable. A specific alternative would say what the theory shows, for example "When Do Topology and Text Align?"
- 🔵 INFO **S.11**: Search: `\section{Empirical Studies}`. This is a standard label (like "Experiments") and is fine.
- 🟢 PASS **S.11**: These titles are short and specific, several in the question or description style the guide recommends: "Latent-Position Graphons", "Alignment and Nuisance", "Heterophilic Linear Predictors", "Topology-Only Structural Encoders", "Aligning Structure to Text", "The Gate across Structural Scores", "Where Structure Helps: Degree Breakdown", "Choosing a Text Encoder without Labels", "Capacity Versus View Control", "Few-Shot Anchor Scaling", "Heterophilic Graphs", "Alignment-Regularizer Ablation".
- 🔵 INFO **S.11**: Search: `\subsection{How Much to Trust Structure: Degree-Adaptive Fusion}`. This is a good style, a question plus the name of the method. At 8 words it is the longest main-text title, and "Degree-Adaptive Fusion" alone would also work.
- 🔵 INFO **S.11**: Search: `\subsection{Cross-Graph Hub Transfer}`. The word "Hub" does not match what the subsection describes: one map $Q_{\mathrm{src}}$ applied zero-shot to a disjoint graph, which is a negative result. "Cross-Graph Transfer of $Q$" would be more specific.
- 🟡 WARN **S.11**: Search: `\subsection{Proof of Theorem~\ref{thm:coldstart} (Cold-Start Link Error and Nuisance Leakage)}` and `\subsection{Proof of Theorem~\ref{thm:heterophily} (Learned Linear Predictor \texorpdfstring{$P_S$}{P\_S})}`. These titles run 8–10 words and repeat the theorem names. Shorter options: "Proof of Theorem~2" and "Proof of Theorem~3", or "Proof of Theorem~2 (Cold-Start Error)". `\subsection{Proof of Theorem~\ref{thm:align} (Graph Platonic Alignment)}` is acceptable but could be shortened the same way for consistency.
- 🔵 INFO **S.11**: Search: `\section{Complete Proofs of Theorems 1, 2, and 3}`. The theorem numbers are typed by hand while the subsections use `\ref`. If the theorems are ever renumbered, this title will be wrong. Use "Proofs" or `\ref` instead.

### S.12: No subsubsections; no section with only one subsection

- 🟢 PASS **S.12**: There is no `\subsubsection` in `main.tex` or in `tables/*.tex`.
- 🟢 PASS **S.12**: Subsection counts per section: Theoretical Analysis 3, Method 3, Empirical Studies 9, Appendix A 3. Introduction, Related Work, Conclusion and Discussion, Appendix B and Appendix C have none. No section has exactly one subsection. Method has a short lead-in paragraph before its first subsection (line 169), which is fine.
- 🔵 INFO **S.12**: Search: `\subsection{Topology-Only Structural Encoders}` and `\subsection{The Gate across Structural Scores}`. These subsections use `\paragraph{}` for their sub-topics, 3 and 6 respectively, rather than a deeper heading level. That follows the guide's intent.

### Counts

🔴 1 · 🟡 3 · 🟢 7 · 🔵 11


## B04 Language (a): L.1, L.2, L.4, L.5, L.6

Scope: `paper/main.tex` (all sections, figure captions, algorithm, appendix) and every caption in `paper/tables/*.tex`. Judged from source; no PDF. Phase 2 script results were checked again by hand. Phase 2 reported PASS for L.1, L.5 and L.6. A manual read finds wordy phrases and a few AI-sounding words its lists missed (below).

Summary: 🔴 2 · 🟡 64 (L.1 23, L.4 36, L.5 1, L.6 4) · 🟢 3 · 🔵 4

---

### L.1: Cut or shorten words and phrases

- 🟡 **L.1** `In the strict cold-start inductive regime, a newly arriving node carries text attributes but zero observed edges.` (l.72) → "In strict inductive cold start, a new node has text but no observed edges."
- 🟡 **L.1** `This suggests a simple question: if we can express` (l.74) → "If we can express an existing node's topology in the same space as text, how much should a cold-start scorer trust it, and when?" (drop the lead-in).
- 🟡 **L.1** `and we find that it, rather than the structural encoder, is what makes structure useful in cold start` (l.74) → "and we find that the rule, not the structural encoder, makes structure useful in cold start" (this also removes the unclear "it").
- 🟡 **L.1** `support three main findings` (l.87) → "support three findings".
- 🟡 **L.1** `so its gain is not explained solely by popularity` (l.89) → "so popularity alone does not explain its gain". The same pattern appears in `so it is not explained solely by node popularity` (l.392).
- 🟡 **L.1** `which makes it a candidate criterion for choosing text encoders` (l.91) → ", a candidate criterion for choosing text encoders".
- 🟡 **L.1** `observed through two separate modalities` (l.98) → "observed through two modalities".
- 🟡 **L.1** `this gap between idealized $D$ and walk marginals directly motivates our uniform-node regularization` (l.100) → "...motivates..." (cut "directly"). Also `Appendix~\ref{app:proofs} contains full proofs of all three theorems.` → "Appendix A proves all three theorems."
- 🟡 **L.1** `To accommodate signed graphons where connected nodes play distinct roles` (l.133) → "For signed graphons, where connected nodes play distinct roles,".
- 🟡 **L.1** `When $d_u = 0$, $w(0) = 0$ falls back to calibrated text similarity` (l.183) → "At $d_u = 0$ the score reduces to calibrated text similarity". Also `relies primarily on` → "relies mostly on" (matches l.74 and the Fig. 1 caption).
- 🟡 **L.1** Intensifier "strict/strictly" used as filler where "only" or nothing would do (the uses in proofs, l.454, 458 and 467, are mathematical and correct, so keep those):
  - `are estimated strictly on random non-isolated pairs inside` (l.183) → "are estimated only on random non-isolated pairs in"
  - `operator $P_S$ strictly on $E_{\mathrm{obs}}$` (l.191) → "operator $P_S$ on $E_{\mathrm{obs}}$ only"
  - `strictly on observed anchors (zero validation or test leakage)` (l.214) → "only on observed anchors (no validation or test data)"
  - `500 strictly filtered non-neighbor candidates` (l.244) → "500 filtered non-neighbor candidates"
  - `minimizing $\mathrm{GCV}(\lambda)$ strictly on anchors` and `is selected strictly on validation cold-start MRR` (l.493) → "on anchors only" and "is selected on validation cold-start MRR"
  - `All experiments use strict zero-leakage 70\% / 15\% / 15\% node splits` (l.487) → "All experiments use leakage-free 70/15/15\% node splits"
  - `on identical strict splits and candidate sets` (tab12 and tab14 captions) → "on the same splits and candidate sets"
- 🟡 **L.1** `We resolve this marginal mismatch by evaluating` (l.200) → "We fix this by evaluating". Also `halves compute with exact numerical equivalence` → "halves compute and gives identical results".
- 🟡 **L.1** `is automatically symmetric for symmetric $K_S$` (l.203) → "is symmetric for symmetric $K_S$".
- 🟡 **L.1** `Real frozen embeddings span anisotropic FastText averages` (l.208): "span" is the wrong word, and it clashes with the linear-algebra sense. → "Real frozen embeddings include anisotropic FastText averages".
- 🟡 **L.1** `score calibration to guarantee zero leakage` (l.244) → "score calibration, so no validation or test edge leaks".
- 🟡 **L.1** `against visual photographs rather than citations or hyperlinks` (l.263) is redundant → "against photographs rather than citations or hyperlinks". Also `is the sole configuration where Sup-MLP-Link edges ahead` → "is the only configuration where Sup-MLP-Link leads".
- 🟡 **L.1** `which is within one to two seed standard deviations` (l.272) → "within one to two standard deviations across seeds".
- 🟡 **L.1** `rises only from between 0.21 and 0.46 at degree 1 to between 0.40 and 0.57 at degree 16 or more, while the gate's weight rises from between 0.05 and 0.11 to between 0.71 and 0.90` (l.282) → "rises only from 0.21–0.46 at degree 1 to 0.40–0.57 at degree 16 or more, while the gate's weight rises from 0.05–0.11 to 0.71–0.90".
- 🟡 **L.1** `with three changes, the main one being that we train its connector` (l.290) → "with three changes, chiefly that we train its connector".
- 🟡 **L.1** `exhibits a step drop in world-explained fraction` (l.164) → "drops sharply in world-explained fraction". `exhibits rotational symmetry ambiguity` (Fig. 4 caption, l.353) → "is ambiguous up to rotation".
- 🟡 **L.1** `We also test completely unpaired alignment` (l.359) → "We also test unpaired alignment". `breaks those symmetries immediately` → "breaks those symmetries". `Completely unpaired alignment ($m = 0$) similarly remains vulnerable` (l.394) → "Unpaired alignment ($m = 0$) is also vulnerable".
- 🟡 **L.1** `140 epochs on PubMed ($M = 128$ slices), and 100 epochs on 41.6k-node BookHis ($M = 128$ slices)` (l.490): "$M = 128$ slices" is repeated three times. → State it once: "Training runs for 120 epochs on Cora, CiteSeer and WikiCS, 140 on PubMed and 100 on 41.6k-node BookHis, all with $M = 128$ slices."
- 🟡 **L.1** `incremental spectral or stochastic updates for incorporating newly accumulated edges after a cold-start node arrives` (l.401) → "incremental spectral or stochastic updates that add a cold-start node's new edges".
- 🔵 **L.1** `its training-free spectral variant trains 4 to 20 times faster` (abstract, l.67) and `its training-free Spectral-PPR variant trains 4 to 20 times faster` (l.87): saying a "training-free" method "trains" reads as a contradiction. → "...variant runs 4 to 20 times faster than training a tuned two-tower model".

### L.2: No objectively-good words about the contribution

- 🟢 **L.2** Checked for novel, critical, crucial, significant, remarkable, powerful, principled, elegant, superior and similar words. None describe the contribution. "critical" occurs only in a citation key (`platonov2023critical`), and "significance" only in `rather than as significance tests`. "strong/stronger" (15 uses) always describes baselines, signals or homophily, never PGJ. The paper is restrained: `We do not claim that the JEPA structural encoder outperforms supervised link learning.`
- 🔵 **L.2** `a single global orthogonal map $Q$ backed by spectral error bounds` (l.379) and `zero-toggle GCV-Ridge-Polar` (l.368) lean promotional, though they are not banned words. Optional: "a single global orthogonal map $Q$ with a spectral error bound (Theorem 2)".
- 🔵 **L.2** (accuracy, for another reviewer) The Fig. 1 caption says `it beats a constant mixing weight on every graph we test and also improves supervised structural scores`. But the text says the gate does not help LEAP (l.292). On arXiv it beats a constant weight only after the $\tau_0$ grid is widened, and it no longer helps the two-tower model there (l.300). This is an over-broad claim rather than a word-choice problem. It is passed on to the claims/consistency reviewers.

### L.4: Sentence variety; which/that/and/-ing overuse

Measured by script (math stripped) and then read by hand. Sentences of 45 or more words, or with 4 or more "and", are listed where splitting helps. Long but clear list sentences in the appendix hyperparameter paragraphs are left alone, except where noted.

- 🔴 **L.4** (comma splice, also L.3) `and 0.255; Table~\ref{tab:alignment_ablation}), Table~\ref{tab:webkb_signed} isolates the signed operator:` (l.366). Two independent clauses are joined by a comma inside a 79-word sentence. → End the sentence after "(0.263, 0.198, and 0.255; Table 5)." and start a new one: "Table 11 isolates the signed operator: ..."
- 🔴 **L.4** (comma splice, also L.3) `The gate again does not help LEAP, it helps DEAL ($+0.055$ random` (l.300) → "The gate again does not help LEAP. It helps DEAL (+0.055 random, +0.014 matched over a constant weight), but for the two-tower model it no longer beats a constant weight (0.584 versus 0.586)."
- 🟡 **L.4** Abstract: `Link-supervised structure scores higher there, and on arXiv a text-plus-popularity score and LEAP and DEAL fused with text all beat PGJ.` The "and … and … and" chain makes the grouping unclear. → "Link-supervised structure scores higher there. On arXiv, a text-plus-popularity score beats PGJ, and so do LEAP and DEAL fused with text."
- 🟡 **L.4** Abstract: `this degree gate beats the best constant mixing weight on five text-attributed graphs, also with degree-matched negatives and when each new node ranks all observed nodes, and on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20.` The chained "also … and when … and on" is hard to parse. → "...this degree gate beats the best constant mixing weight on five text-attributed graphs. It still wins with degree-matched negatives and when each new node ranks all observed nodes, and on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20."
- 🟡 **L.4** `Platonic Graph Alignment (\method), our label-free structural score (its encoder and map use no link labels` (l.78, 57 words, with a parenthetical inside an appositive) → "Platonic Graph Alignment (PGJ) is our label-free structural score: its encoder and map use no link labels or negative edges, though the gate's $\tau_0$ is still chosen on validation links. PGJ maps a topology-only structural encoder to a frozen text encoder with one closed-form orthogonal map $Q$, fit by ridge regression with GCV and no manual whitening switches."
- 🟡 **L.4** `Under a latent-position graphon model, we prove that cross-modal misalignment bounds` (l.78) has three "that". → "Under a latent-position graphon model, we prove three results: cross-modal misalignment bounds cold-start link-score error against a structural oracle; same-node corruption incurs a nuisance floor in a constructed product-nuisance model; and $P_S$ recovers signed link structure (Section 2)."
- 🟡 **L.4** `With the calibrated structure and text scores held fixed, it beats the best constant mixing weight` (l.87, 59 words) → split before "and with degree-matched negatives it never loses…": "...(0.006 to 0.057 MRR). With degree-matched negatives it also never loses to a constant weight plus an explicit popularity prior (6 wins, 4 ties; Section 4.3)."
- 🟡 **L.4** `Second, the gate carries over to some other structural scores but not all:` (l.87, 68 words, 4 "and") → "Second, the gate carries over to some other structural scores but not all. It improves a tuned supervised two-tower text model over its best constant weight on all seven configurations we test. For DEAL it beats the best constant weight in 8 of 10 graph and negative-set combinations and ties in 2, but for LEAP it wins in only 2 of 10 and loses in 4."
- 🟡 **L.4** `Third, with the gate, \method beats text cosine on all 16 public TAG configurations` (l.87, 63 words) → split before "and its training-free Spectral-PPR variant": "...LEAP on every graph with or without text fusion. Its training-free Spectral-PPR variant is also 4 to 20 times faster than the tuned two-tower..."
- 🟡 **L.4** `Label-free Mutual-10NN alignment (the average fraction of shared top-10 nearest neighbors` (l.91, 59 words) → end after "(... $r = 0.812$ without the bad-view baseline)." Then: "Within every graph and good-view structural encoder, it also ranks the best text encoder first in sample, so it is a candidate criterion for choosing text encoders."
- 🟡 **L.4** `On heterophilic WebKB, GCV-Ridge-Polar alignment with degree-adaptive fusion lifts MRR by 39\%` (l.91, 58 words, three unrelated results in one sentence) → make three sentences: WebKB lift; "3.1% paired anchors suffice to beat text cosine on WikiCS."; "One orthogonal map transfers zero-shot across disjoint graphs with up to 98.7% retention."
- 🟡 **L.4** `Across an 800-node 4-block cyclic stochastic block model (SBM) from strong heterophily` (l.164, 53 words) → "...raw text cosine drops to 0.393 ROC-AUC and identity-predictor JEPA to 0.499. Signed spectral JEPA reaches 0.685, and our neural bilevel predictor JEPA (Section 3) reaches 0.711."
- 🟡 **L.4** `Given an observed graph $G_{\mathrm{obs}} = (V_{\mathrm{obs}}, E_{\mathrm{obs}})$ and frozen node text embeddings` (l.169, 49 words, -ing chain "Given … mixing … that compares … mapped") → "...\method scores a candidate link between a new node $v$ and an existing node $u$ by mixing two calibrated scores. One is text cosine. The other compares $u$'s topology-only embedding with $v$'s text mapped into the same space."
- 🟡 **L.4** `Scaling the integral by batch size $B$ maintains full effective rank against mean squared error (MSE) invariance, followed after training by one regularized degree-smoothed propagation step` (l.198): the "followed after training by" clause dangles. → "...against mean squared error (MSE) invariance. After training, we apply one regularized degree-smoothed propagation step on $G_{\mathrm{obs}}$."
- 🟡 **L.4** `Each positive cold-start test edge is ranked against 500 strictly filtered non-neighbor candidates (100 on WebKB), reporting Mean Reciprocal Rank (MRR)` (l.244): the participle "reporting" dangles, because the edge does not report. → "...candidates (100 on WebKB). We report MRR, Hits@10 and matched 1:1 ROC-AUC."
- 🟡 **L.4** `Baselines include raw text cosine, Sup-MLP-Link (a 2-layer multilayer perceptron` (l.246, 59 words, 4 "and", nested parentheses) → move the BadView-SSL definition to its own sentence: "...and BadView-SSL. BadView-SSL is a 2-layer GCN over anonymous log-degree and 6-step random-walk features, trained with the same SIGReg loss on two edge-drop and feature-mask corruptions of the same node."
- 🟡 **L.4** Fig. 3 caption `(b) The same fusion rule with different sources of structure (3 seeds, error bars show $\pm 1$ std` (l.253, 61 words) → "...a supervised two-tower text model given the same fusion comes within 0.014 MRR of fused SIGReg-JEPA on Cora and CiteSeer and beats it on PubMed, both WikiCS configurations and BookHis. The gain therefore comes from the fusion rule."
- 🟡 **L.4** `In the extended 20-pair sweep, run with the earlier aligner and also covering Platonic-Wiki-BERT on CiteSeer and PubMed,` (l.263, 46 words, front-loaded clauses) → "The extended 20-pair sweep, run with the earlier aligner, also covers Platonic-Wiki-BERT on CiteSeer and PubMed. There, CiteSeer Platonic-Wiki-BERT is the only configuration where Sup-MLP-Link leads (0.224 versus 0.218)."
- 🟡 **L.4** `Table~\ref{tab:two_tower} adds a stronger supervised baseline: one MLP tower maps each node's frozen text embedding` (l.270, 49 words, "chosen … stopping") → "...links are scored by dot product. Loss (InfoNCE, or BCE with 3:1 random negatives), width, learning rate and stopping epoch are chosen per seed on validation cold-start MRR."
- 🟡 **L.4** `Most of \method's gain over text-only baselines therefore comes from degree-adaptive fusion` (l.272, 46 words) → end after "with text." Then: "A supervised text tower trained on the observed edges supplies a comparable structural signal on Cora and CiteSeer and a stronger one on the three largest graphs."
- 🟡 **L.4** `When each new node ranks every observed node, the gate beats a fixed weight on all ten graph and encoder pairs` (l.280, 57 words) → split at the semicolon: "...excluding zero. In this setting a fixed weight barely moves MRR from text cosine on Cora, CiteSeer and BookHis ($-0.004$ to $+0.007$)."
- 🟡 **L.4** `The gate does not get there by filling the top of the list with hubs: among its top 100 candidates` (l.280, 58 words) → "The gate does not get there by filling the top of the list with hubs. Among its top 100 candidates, the share of existing nodes with 16 or more observed edges is at most 0.3 percentage points above their share among true neighbors (for example, ...)."
- 🟡 **L.4** `Within each degree bucket, the structure weight that best separates positives from negatives` (l.282, 53 words, 4 "and", the "between X and Y" pattern) → apply the L.1 range fix above. Then split: "Within each degree bucket, the structure weight that best separates positives from negatives on validation (a linear discriminant) rises only from 0.21–0.46 at degree 1 to 0.40–0.57 at degree 16 or more. The gate's weight rises from 0.05–0.11 to 0.71–0.90."
- 🟡 **L.4** `With random negatives, \method beats DEAL on Cora and PubMed with both encoders` (l.286, 56 words, 5 "and") → split at the semicolon: "...(by 0.016 to 0.046). With degree-matched negatives it also loses on PubMed, and only Spectral-PPR on WikiCS ties DEAL."
- 🟡 **L.4** `The gain comes from the gate rather than from adding text: mixing the same two scores at the best constant weight` (l.286, 61 words) → "The gain comes from the gate rather than from adding text. Mixing the same two scores at the best constant weight changes DEAL's MRR by only $-0.013$ to $+0.012$. The gate beats that constant weight in 8 of 10 cases (by up to 0.049) and ties in the other 2, both with degree-matched negatives on the dense WikiCS and BookHis."
- 🟡 **L.4** `Against LEAP plus a constant weight it wins in 2 of 10 graph and negative-set combinations` (l.292, 49 words, 5 "and"; the loss margin "by 0.015 to 0.047" is placed far from "loses") → "Against LEAP plus a constant weight, it wins in 2 of 10 graph and negative-set combinations (degree-matched negatives on Cora and CiteSeer), ties in 4 and loses in 4. The losses, by 0.015 to 0.047, are with random negatives on PubMed, WikiCS and BookHis and with degree-matched negatives on BookHis."
- 🟡 **L.4** `With the grid of Table~\ref{tab:gate_ablation}, validation chooses $\tau_0 = 20$, the top of the grid, on every seed` (l.296, 50 words) → split before "so here we widen": "...($-0.003$ for SIGReg-JEPA, $-0.020$ for Spectral-PPR). We therefore widen the grid to 500, and validation then chooses $\tau_0 = 50$ on every seed."
- 🟡 **L.4** `LEAP is the most expensive method we run: its selected setting trains for 3{,}925 to 10{,}000 epochs` (l.306, 49 words) → split before "and its validation search": "...on every graph. Its validation search covers 12 settings, which we do not time."
- 🟡 **L.4** `Standardizing the fused score within each degree bucket on random observed pairs recovers much of the low-degree loss` (l.322, 68 words) → "...(for example, 0.139 to 0.225 MRR for WikiCS edges with $d_u$ from 8 to 15). But it also removes the higher base rate of links to high-degree nodes, so overall MRR falls on all four graphs under random negatives (by 0.021 to 0.058) and does not rise under matched negatives."
- 🟡 **L.4** `Across all 60 combinations of dataset, text encoder, and structural encoder in the full 20-pair sweep` (l.334, 50 words) largely repeats the Fig. 5 caption. → Shorten to "Across the 60 combinations of Figure 5, label-free Mutual-10NN alignment correlates with structure-only zero-edge cold-start MRR (Pearson $r = 0.926$, Spearman $\rho = 0.846$)."
- 🟡 **L.4** `Combining closed-form GCV-Ridge-Polar alignment, symmetric signed operators, and degree-adaptive fusion lifts five-seed MRR` (l.366, 49 words, ending in a "while recovering" participle) → "...(reaching 0.304 on Wisconsin, 0.232 on Cornell, and 0.322 on Texas). It also recovers Cornell ROC-AUC to 0.819 (0.835 for symmetric neural bilevel)."
- 🟡 **L.4** `On 24.5k-node Amazon-ratings, where raw FastText word averages are heavily anisotropic, zero-toggle GCV-Ridge-Polar raises` (l.368, 54 words, three verbs in a chain) → split after "(0.167 to 0.241)": "It reaches the ROC-AUC of manual FastText whitening (...) and 0.275 fused MRR (versus 0.293 with manual whitening) with no dataset-specific switch."
- 🟡 **L.4** `$Q_{\mathrm{src}}$ scores within 0.003 MRR of the top 64 principal directions of the source text, which use no edges, on four pairs` (l.374, 49 words; the "which use no edges" aside separates the verb from "on four pairs") → "On four pairs, $Q_{\mathrm{src}}$ scores within 0.003 MRR of source-text PCA (the top 64 principal directions, which use no edges). It is 0.038 below PCA from WikiCS to Cora with SBERT and 0.016 above it with OpenAI emb-3. $Q_{\mathrm{tgt}}$ beats target-text PCA on only two pairs."
- 🟡 **L.4** `We replace local imputation with a single global orthogonal map $Q$ backed by spectral error bounds and requiring no supervised teacher GNN` (l.379; "backed … requiring … from" chain) → "We replace local imputation with one global orthogonal map $Q$ that has a spectral error bound and needs no supervised teacher GNN or negative sampling. We also decide per candidate pair how much to trust structure from the existing endpoint's degree."
- 🟡 **L.4** `We find a tuned two-tower text model to be a strong baseline: given the same degree-adaptive fusion` (l.379, 61 words) → "...it comes within 0.014 MRR of our fused structural scores on Cora and CiteSeer and beats them on PubMed, WikiCS and BookHis. We therefore attribute most of our gain to the fusion rule rather than to the structural encoder (Section 4.3)."
- 🟡 **L.4** `First, our label-free structure is not the strongest input to the gate:` (l.399, 65 words) → split before "and DEAL with the gate": "...and beats it on PubMed, WikiCS and BookHis. DEAL with the gate beats both PGJ variants or ties them on every graph. We therefore make no claim that self-supervised structure beats supervised link learning."
- 🟡 **L.4** `These boundaries point to three open directions: incremental spectral or stochastic updates for incorporating newly accumulated edges` (l.401, 52 words, four -ing forms: incorporating, accumulated, initializing, arriving, extending) → use a short list, one direction per clause: "These boundaries suggest three directions: updating the spectral or stochastic encoder as a cold-start node gains edges; initializing warm-start pairwise link predictors with $\hat{s}_v$ for nodes arriving with one to three edges; and extending Theorem 3 to multi-relational knowledge graphs with relation-specific operators $P_r$."
- 🟡 **L.4** Table captions with one over-long sentence:
  - tab14: `LEAP is trained only on $E_{\mathrm{obs}}$; anchor count, dropout, learning rate, training length` (76 words) → split at the semicolons into "LEAP is trained only on $E_{obs}$. Anchor count, ... are chosen on validation. '+ fixed $w$' and '+ gate' fuse ..."
  - tab15: `Candidates: 500 random negatives, 100 degree-matched, 100 of exactly the positive's degree` (63 words, because the sentence splitter runs it into the next one) → fine as a list, but put "'Prior' adds ..." in its own sentence (it already is; check that the period after "all observed papers" survives editing).
  - tab12: `DEAL is trained only on $E_{\mathrm{obs}}$; its learning rate, training length (100 to 800 epochs)` (56 words, "training … mixing … fuse") → split at the semicolon.
- 🟢 **L.4** "which" is not overused anywhere (at most one per sentence). Paragraphs mix short sentences with long ones, for example `This is the pattern the fusion rule assumes.`, `It is not a ranking guarantee.`, `The score distributions agree.` and `Our controls locate the gain in the gate.` The problem is the run of 45 to 80-word sentences listed above, which cluster in the Introduction and Section 4.3.

### L.5: No "commonly assumed / widely believed" claims without citation

- 🟢 **L.5** No "commonly assumed", "widely believed", "it is well known" or similar phrasing. Claims about prior practice are cited: `Standard graph neural networks (GNNs) such as GCN \citep{kipf2017gcn}` (l.72), `random negatives can make the task easy \citep{li2023evaluating}` (l.379) and `are the natural cold-start fallback` (cited to `huang2013dssm,yi2019sampling`, l.379).
- 🟡 **L.5** Abstract `so cold-start link prediction usually falls back on text similarity` (l.67) and the matching uncited intro claim `Text-only scorers avoid this collapse` (l.72) state a field-wide practice. The abstract cannot cite, but the intro should: add a citation where the claim first appears in the body (for example, `huang2013dssm` or `zheng2022coldbrew`, as in Related Work), or rephrase to "a common fallback is text similarity, which needs no edges".

### L.6: No clichéd or AI-sounding words

- 🟡 **L.6** `Two empirical negative controls delineate the theoretical boundary of Theorem~\ref{thm:align}.` (l.394) → "Two negative controls show where Theorem 1 stops applying."
- 🟡 **L.6** `Two architectural limits define practical scope.` (l.396) is a stock phrase that says little. → "Two architectural limits remain." (or merge it into the Limitations paragraph).
- 🟡 **L.6** `through the good-view versus bad-view nuisance lens of \citet{balestriero2026prh}` (l.385) → "using the good-view versus bad-view nuisance analysis of Balestriero et al."
- 🟡 **L.6** "exhibit(s)" (l.164 and the Fig. 4 caption l.353) and "accommodate" (l.133) are inflated verbs. See L.1 for plain replacements ("drops", "is ambiguous up to rotation", "For signed graphons").
- 🔵 **L.6** None of delve, underscore, leverage, harness, seamless, pivotal, landscape, realm, intricate, showcase, notably, crucially, furthermore or moreover appear. The phase 2 PASS stands for those lists, apart from the four items above.


## B05 — L.3 Grammar, spelling, typos (part 1: title through Method)

Range checked: `main.tex` lines 46–234 (title, abstract, Introduction, Figure 1 caption, Theoretical Analysis incl. Theorems 1–3 and Figure 2 caption, Method incl. Algorithm 1). Every sentence read. Phase 2 script results (no repeated words, no contractions) re-checked and confirmed.

Counts: 🔴 3 · 🟡 13 · 🔵 8 · 🟢 4

### 🔴 FAIL

- 🔴 FAIL **[L.3]** Sentence does not parse (dangling participle; "followed after training by" has no sensible subject), line 198: `Scaling the integral by batch size $B$ maintains full effective rank against mean squared error (MSE) invariance, followed after training by one regularized degree-smoothed propagation step on $G_{\mathrm{obs}}$.` → `Scaling the integral by batch size $B$ keeps full effective rank against the mean squared error (MSE) invariance term. After training, we apply one regularized degree-smoothed propagation step on $G_{\mathrm{obs}}$.`
- 🔴 FAIL **[L.3]** Dangling modifier in the abstract ("we" is not a structural score), line 67: `As a label-free structural score, we map topology-only embeddings into text space with one closed-form orthogonal map (PGJ).` → `For a label-free structural score, we map ... (PGJ).` or `Our label-free structural score, PGJ, maps ...`. Note also the direction: the Method (line 183, 220; Fig. 1 caption) maps the new node's **text into the structural space** (`$\hat{s}_v$ is the new node's text mapped into the structural space`), and the intro (line 78) says `maps a topology-only structural encoder to a frozen text encoder`. Make all three say the same direction (e.g., "we align topology-only embeddings and text with one closed-form orthogonal map").
- 🔴 FAIL **[L.3]** Faulty parallelism: the list of objects of "beats" ends with a full clause, line 87: `\method beats text cosine on all 16 public TAG configurations, a supervised MLP and bad-view SSL on every row, LEAP on every graph with or without text fusion, and its training-free Spectral-PPR variant trains 4 to 20 times faster than the tuned two-tower on the three larger graphs` → `\method beats text cosine on all 16 public TAG configurations, a supervised MLP and bad-view SSL on every row, and LEAP on every graph with or without text fusion; its training-free Spectral-PPR variant trains 4 to 20 times faster than the tuned two-tower model on the three larger graphs ...`

### 🟡 WARN

- 🟡 WARN **[L.3]** Acronym does not match its expansion, lines 78 and 223: `Platonic Graph Alignment (\method)` with `\newcommand{\method}{PGJ\xspace}` (line 35). "PGJ" reads as Platonic Graph JEPA. Either expand it as such or change the acronym (e.g., PGA).
- 🟡 WARN **[L.3]** Noun missing ("two-tower" used as a noun; the abstract says "tuned two-tower model"), line 87: `than the tuned two-tower on the three larger graphs` → `than the tuned two-tower model on the three larger graphs`.
- 🟡 WARN **[L.3]** Hard-to-parse "and ... and" chain in the abstract, line 67: `on arXiv a text-plus-popularity score and LEAP and DEAL fused with text all beat PGJ.` → `on arXiv, a text-plus-popularity score, LEAP fused with text, and DEAL fused with text all beat PGJ.` Also "arXiv" here vs `ogbn-arxiv` two sentences earlier; use one name.
- 🟡 WARN **[L.3]** Overloaded sentence with three attached qualifiers that read as a list, line 67: `beats the best constant mixing weight on five text-attributed graphs, also with degree-matched negatives and when each new node ranks all observed nodes, and on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20.` → e.g. `beats the best constant mixing weight on five text-attributed graphs, including with degree-matched negatives and when each new node ranks all observed nodes. It also wins on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20.`
- 🟡 WARN **[L.3]** Missing "of" and clause starting with a numeral, line 91: `3.1\% paired anchors suffice to beat text cosine on WikiCS` → `paired anchors for only 3.1\% of nodes suffice to beat text cosine on WikiCS`.
- 🟡 WARN **[L.3]** Wrong grammatical subject ("$w(0)=0$ falls back"), line 183: `When $d_u = 0$, $w(0) = 0$ falls back to calibrated text similarity;` → `When $d_u = 0$, $w(0) = 0$ and the score falls back to calibrated text similarity;`
- 🟡 WARN **[L.3]** Missing article/noun, line 203: `While population $P^\star(F) = F^\top K_S F$ is automatically symmetric` → `While the population optimum $P^\star(F) = F^\top K_S F$ is automatically symmetric`.
- 🟡 WARN **[L.3]** Missing article, line 210: `We solve anchor ridge regression` → `We solve the anchor ridge regression`.
- 🟡 WARN **[L.3]** "respectively" missing, so the two numbers do not map to the two theorems, line 164: `with median empirical-to-bound ratios of 0.042 and 0.835.` → `with median empirical-to-bound ratios of 0.042 and 0.835, respectively.`
- 🟡 WARN **[L.3]** Two-name eponyms need an en dash in LaTeX: `Davis-Kahan bound` (line 160, Fig. 2 caption) → `Davis--Kahan bound`; `Epps-Pulley regularization` (line 78) and `Epps-Pulley SIGReg anti-collapse loss` (line 194) → `Epps--Pulley`.
- 🟡 WARN **[L.3]** Math typo: inconsistent variables in Theorem 1, line 106: `$Q^\star f_T^\star(x) = f_S^\star(u)$ for every node rendering state $z$` mixes $x$, $u$ and $z$ with no stated link. → `$Q^\star f_T^\star(x_u) = f_S^\star(u)$ for every node $u$` (or state the identity on latent states $z$ for both sides).
- 🟡 WARN **[L.3]** Math typo: the subscript $k$ picks a single eigenvalue, but a per-coordinate vector of the top-$k$ eigenvalues is meant, line 191: `V_{u,k} \odot |\tilde{\lambda}_k|^{1/2}` → e.g. `(V_k)_{u} \odot |\tilde{\boldsymbol\lambda}_{1:k}|^{1/2}` (and define the row notation).
- 🟡 WARN **[L.3]** Symbol clashes in this range: $d$ is the existing node's degree (`$w = d/(d+\tau_0)$`, lines 67, 74) and also the text dimension (`$f_T(x_u) \in \mathbb{R}^d$`, line 169; `$d = 300$`, line 208); $M$ is the number of latent states (`$M$ relational states`, line 98) and the number of SIGReg directions (`onto $M$ random unit directions`, line 194); $\lambda$ is an eigenvalue, the ridge penalty (`$W_\lambda$`, line 212) and the SIGReg weight (`+ \lambda \, \mathcal{L}_{\mathrm{SIGReg}}`, line 203); $D$ is `$\mathrm{diag}(p)$` (line 98) and the degree matrix in `$(D + \tau I)^{-1/2}$` (line 191). Rename at least the degree $d$ vs. text dimension $d$ (the abstract/intro could use $d_u$ as the body does).

### 🔵 INFO

- 🔵 INFO **[L.3]** Inconsistent capitalization of a re-defined acronym: `personalized PageRank (PPR)` (line 78) vs `Personalized PageRank (PPR)` (line 98). Define once, one capitalization. Likewise `Generalized Cross-Validation (GCV)` is defined at line 78 and again at line 214.
- 🔵 INFO **[L.3]** `SIGReg` is first used undefined in the Fig. 1 caption (`trained with uniform-node SIGReg`, line 83); the intro text calls it `uniform-node Epps-Pulley regularization` and the Method `Uniform-marginal neural SIGReg-JEPA`. Consider one name ("uniform-node" vs "uniform-marginal").
- 🔵 INFO **[L.3]** `$H_m$` in `we define $F_m = D^{1/2} H_m$` (line 100) and `$r$` in `\sum_{i=1}^{r}` (line 216) are not defined (presumably the matrix stacking $h_m(z)$ and the rank of $T_{\mathcal{A}}$).
- 🔵 INFO **[L.3]** Missing articles (minor): `this gap between idealized $D$ and walk marginals` (line 100) → `between the idealized $D$ and the walk marginals`; `bad-view SSL drops world-explained fraction $\rho$` (line 160) → `drops the world-explained fraction $\rho$`; `alternating updates of encoder and predictor` (line 203) → `of the encoder and the predictor`; `solve $W_{\lambda^\star}$` (line 229) → `solve for $W_{\lambda^\star}$`.
- 🔵 INFO **[L.3]** Odd verb choices: `Real frozen embeddings span anisotropic FastText averages ($d = 300$) and sparse bag-of-words vectors` (line 208) → `range from anisotropic FastText averages ... to sparse bag-of-words vectors`; `halves compute with exact numerical equivalence` (line 200) → `halves the computation without changing the result`; `discards fine-grained lexical detail on 4096-dimensional text encoders` (line 174) → `from 4096-dimensional text encoders`; `the uniform non-isolated node marginal $D_T$ aligned in Section~\ref{sec:alignment}` (line 200) → `used for alignment in Section~...`.
- 🔵 INFO **[L.3]** `via its polar Singular Value Decomposition (SVD) factor $Q = U_W V_W^\top$` (line 218) reads awkwardly → `via its polar factor $Q = U_W V_W^\top$ from the Singular Value Decomposition (SVD)`.
- 🔵 INFO **[L.3]** Display math without closing punctuation: the `\[ \min_{F^\top F = I_k} ... \]` in Theorem 3(1) (lines 140–142) is fine since the sentence continues, but equation (3) in Theorem 3(2) (line 146) is followed by `admits` (also fine). No change needed; noted as checked.
- 🔵 INFO **[L.3]** Intro line 87 says `43 to 59 times faster than LEAP on all six graphs` while the same paragraph speaks of `five Text-Attributed Graphs` (six presumably includes ogbn-arxiv). Not a grammar error, but readers may read it as a typo; consider "all six graphs, including ogbn-arxiv".

### 🟢 PASS

- 🟢 PASS **[L.3]** No repeated words, no contractions in range (Phase 2 result re-checked by reading).
- 🟢 PASS **[L.3]** Every `\ref`/`\cite` in range is preceded by `~` or a space-before-`\citep` as appropriate (`Section~\ref`, `Figure~\ref`, `Table~\ref`, `Appendix~\ref`, `Sections~\ref{sec:encoders} and~\ref{sec:alignment}`); no stray spaces before punctuation found.
- 🟢 PASS **[L.3]** `\method` is defined with `\xspace` (line 35), so `\method scores`, `\method beats` and `\method's` render correctly.
- 🟢 PASS **[L.3]** Braces and math delimiters balanced in all equations in range (`\left[ ... \right]`, `\Big( ... \Big)^2`, `\bigl( ... \bigr)^{-1}`, `\big( ... \big)`); spelling of words flagged by the Phase 2 dictionary pass (e.g., `eigenspace`, `equivariance`, `row-orthonormal`, `pre-polar`, `bilevel`) is correct.


## B06 — L.3 grammar, spelling, typos (part 2)

Scope: `paper/main.tex` lines 235–513 (`\section{Empirical Studies}` to `\end{document}`), running text only; float captions skipped (another reviewer covers them). Tables pulled in by `\input` were not checked (they are floats). I read every sentence from the source; there is no PDF.

Mechanical checks over the range: braces balanced (0 net), `$` balanced, every `\ref` has `~` before it (`Table~`, `Section~`, `Appendix~`, `Theorem~`), no stray space before `,.;:)`, and `\method` is `PGJ\xspace`, so `\method uses` etc. render with a space. Phase 2 found no repeated words, and I confirm that for this range.

### 🔴 FAIL

- 🔴 FAIL **[L.3]** Comma splice (line 366): `(0.263, 0.198, and 0.255; Table~\ref{tab:alignment_ablation}), Table~\ref{tab:webkb_signed} isolates the signed operator:`. These are two independent clauses joined by a comma. The opening clause is also a dangling participle (`Comparing structure-only scores, the current pipeline improves`: the pipeline does not do the comparing). Fix: `Comparing structure-only scores alone, the current pipeline is 19\% to 34\% better than the earlier one (0.263, 0.198, and 0.255; Table~\ref{tab:alignment_ablation}). Table~\ref{tab:webkb_signed} isolates the signed operator: ...`

### 🟡 WARN

- 🟡 WARN **[L.3]** Dangling modifier (line 263): `Trained to match short Wikipedia sentences against visual photographs rather than citations or hyperlinks, its Mutual-10NN alignment drops to 0.074 to 0.168.` The alignment was not trained; the encoder was. `visual photographs` is redundant, and `drops to 0.074 to 0.168` is awkward. Fix: `Because it was trained to match short Wikipedia sentences against photographs rather than citations or hyperlinks, its Mutual-10NN alignment is only 0.074 to 0.168.`
- 🟡 WARN **[L.3]** Dangling participle (line 244): `Each positive cold-start test edge is ranked against 500 strictly filtered non-neighbor candidates (100 on WebKB), reporting Mean Reciprocal Rank (MRR), Hits@10, and matched 1:1 ROC-AUC.` The edge does not report anything. Fix: `... (100 on WebKB), and we report Mean Reciprocal Rank (MRR), Hits@10, and matched 1:1 ROC-AUC.` MRR was already defined in the abstract (line 87), so `MRR` alone also works.
- 🟡 WARN **[L.3]** Compound adjective missing a hyphen (line 246): `Cold-Brew style structural imputation`. Fix: `Cold-Brew-style structural imputation`.
- 🟡 WARN **[L.3]** The parse is ambiguous: "excluding zero" reads as if it modifies "new nodes" (line 280): `with 95\% bootstrap intervals that resample whole new nodes excluding zero`. Fix: `with 95\% bootstrap intervals (resampling whole new nodes) that exclude zero`.
- 🟡 WARN **[L.3]** The sentence does not parse cleanly, because the loss margins and loss cases come after the tie count (line 292): `it wins in 2 of 10 graph and negative-set combinations, both with degree-matched negatives on Cora and CiteSeer, ties in 4 and loses in 4, by 0.015 to 0.047: with random negatives on PubMed, WikiCS and BookHis, and with degree-matched negatives on BookHis.` Fix: `it wins in 2 of 10 graph and negative-set combinations (both with degree-matched negatives, on Cora and CiteSeer), ties in 4 and loses in 4. The losses, by 0.015 to 0.047, are with random negatives on PubMed, WikiCS and BookHis and with degree-matched negatives on BookHis.`
- 🟡 WARN **[L.3]** Comma splice in a three-part list of clauses (line 300): `The gate again does not help LEAP, it helps DEAL ($+0.055$ random, $+0.014$ matched over a constant weight), and for the two-tower model it no longer beats`. Fix: `The gate again does not help LEAP; it helps DEAL (...); and for the two-tower model it no longer beats ...`
- 🟡 WARN **[L.3]** A compound adjective is used as a noun (line 304): `the two-tower's selected setting takes 125\,s`. Fix: `the two-tower model's selected setting takes 125\,s`.
- 🟡 WARN **[L.3]** An article is used with proper nouns (line 286): `both with degree-matched negatives on the dense WikiCS and BookHis`. Fix: `both with degree-matched negatives on the dense graphs WikiCS and BookHis`.
- 🟡 WARN **[L.3]** A comma is missing after the introductory phrase, so "CiteSeer too few" runs together (line 320): `On Cora and CiteSeer too few observed nodes have degree close to the largest hubs`. Fix: `On Cora and CiteSeer, too few observed nodes have a degree close to that of the largest hubs`.
- 🟡 WARN **[L.3]** "respectively" is missing (line 334): `which contribute only three and two text encoders.` Fix: `which contribute only three and two text encoders, respectively.`
- 🟡 WARN **[L.3]** The comparison object has no head (line 374): `$Q_{\mathrm{src}}$ scores within 0.003 MRR of the top 64 principal directions of the source text, which use no edges, on four pairs`. Directions do not score. Fix: `$Q_{\mathrm{src}}$ scores within 0.003 MRR of a projection onto the top 64 principal directions of the source text (which uses no edges) on four pairs`.
- 🟡 WARN **[L.3]** "for" is missing (line 394): `fused scoring reaches 0.057 MRR versus 0.054 text cosine`. Fix: `fused scoring reaches 0.057 MRR versus 0.054 for text cosine`.
- 🟡 WARN **[L.3]** Awkward commas (line 399): `On the one chronological split, of ogbn-arxiv, gated \method trails`. Fix: `On the one chronological split (ogbn-arxiv), gated \method trails`.
- 🟡 WARN **[L.3]** The list is not parallel: a noun phrase is followed by two gerunds (line 401): `three open directions: incremental spectral or stochastic updates for incorporating newly accumulated edges ..., initializing warm-start pairwise link predictors ..., and extending Theorem~\ref{thm:heterophily}`. Fix: `three open directions: updating the encoder incrementally (spectrally or stochastically) as a cold-start node accumulates edges, initializing warm-start pairwise link predictors ..., and extending Theorem~\ref{thm:heterophily} ...`
- 🟡 WARN **[L.3]** Missing article (line 441): `drawn independently from marginal $p$`. Fix: `drawn independently from the marginal $p$`. The same problem appears on line 454: `with independent nuisance marginal $\pi_\nu$` → `with an independent nuisance marginal $\pi_\nu$`, and `has normalized operator $K_\nu = ...` → `has the normalized operator $K_\nu = ...`.
- 🟡 WARN **[L.3]** Missing article (line 467): `is strictly convex quadratic in $P$`. Fix: `is a strictly convex quadratic in $P$`.
- 🟡 WARN **[L.3]** Dangling "Together" and a missing comma (line 475): `Together, every maximizer spans a $K_S$-invariant subspace attaining the $k$ largest magnitudes $|\lambda_i|$, for example $\mathrm{span}(V_{|k|})$.` Fix: `Together, these conditions imply that every maximizer spans a $K_S$-invariant subspace attaining the $k$ largest magnitudes $|\lambda_i|$, for example, $\mathrm{span}(V_{|k|})$.`
- 🟡 WARN **[L.3]** The verb is not parallel: "we sample ... batch size 2048, and Adam" (line 490): `we sample geometric PPR random-walk positive pairs with continuation probability $\alpha = 0.85$ (maximum length 8), batch size 2048, and Adam with cosine learning-rate decay`. Fix: `we sample geometric PPR random-walk positive pairs with continuation probability $\alpha = 0.85$ (maximum length 8) and train with batch size 2048 and Adam with cosine learning-rate decay ...`. The same sentence repeats `($M = 128$ slices)` three times; fix: `Training runs for 120 epochs on Cora, CiteSeer, and WikiCS, 140 on PubMed, and 100 on 41.6k-node BookHis, all with $M = 128$ slices, ...`
- 🟡 WARN **[L.3]** `$T_{\mathcal{A}}$` is used before it is introduced, and the modifier "each in closed form" is misplaced (line 493): `where $\bar{\sigma}^2$ is the mean nonzero squared singular value of $T_{\mathcal{A}}$, each in closed form via exact primal ($d \times d$) or dual ($m \times m$) Gram eigendecomposition of centered $\ell_2$-normalized anchor text $T_{\mathcal{A}}$`. Fix: introduce the anchor text first: `Let $T_{\mathcal{A}}$ be the centered, $\ell_2$-normalized anchor text. We evaluate 49 log-spaced ridge penalties $\lambda \in [...]$, where $\bar{\sigma}^2$ is the mean nonzero squared singular value of $T_{\mathcal{A}}$, each solved in closed form via exact primal ($d \times d$) or dual ($m \times m$) Gram eigendecomposition, ...`
- 🟡 WARN **[L.3]** Two math groups sit next to each other and read as `L = 100 k-means++` (line 496): `into $L = 100$ $k$-means++ landmarks`. Fix: `into $L = 100$ landmarks found by $k$-means++`.
- 🟡 WARN **[L.3]** The subject is the method, not its score (line 502): `LEAP is z-scored on random validation pairs before fusion, like \method's scores.` Fix: `LEAP's scores are z-scored on random validation pairs before fusion, like \method's.` (Content note, for the soundness reviewer rather than L.3: line 493 says \method's calibration moments come from pairs inside $V_{\mathrm{obs}}$, not validation pairs, so "like" may be inaccurate.)
- 🟡 WARN **[L.3]** Spelling of a proper noun (line 487): `the HuggingFace \texttt{Graph-COM/Text-Attributed-Graphs} release`. The official spelling is `Hugging Face`. Line 487 also has a missing article: `(maximum 64 tokens, without pooling layer)` → `(maximum 64 tokens, without the pooling layer)`.
- 🟡 WARN **[L.3]** Dashes for two-person names are inconsistent: line 500 has `Kullback--Leibler` (en dash), but other names joining two people use a hyphen: `Entropic Gromov-Wasserstein` (lines 359, 496), `Eckart-Young theorem` (line 458), `Epps-Pulley` (lines 490, and 388 in related work). Fix: use the en dash throughout: `Gromov--Wasserstein`, `Eckart--Young`, `Epps--Pulley` (and `Davis--Kahan` in the line 160 caption, which another reviewer covers). `Sinkhorn-Procrustes` joins a person's name and a method, so either form is fine; just be consistent.

### 🔵 INFO

- 🔵 INFO **[L.3]** The number formats in the source are mixed: `3{,}000`, `10{,}000`, `369{,}033`, `1{,}684` versus `2,708 nodes, 5,278 undirected edges` (line 242), `up to 5,000 random non-isolated pairs` (line 493) and `$d = 1703 \gg m \approx 130$` (line 366). Comma placement in text mode renders fine either way. Only `1703` breaks the thousands-separator style (`1{,}703`).
- 🔵 INFO **[L.3]** Hard-coded theorem numbers in a heading (line 414): `\section{Complete Proofs of Theorems 1, 2, and 3}`. Use `Theorems~\ref{thm:align}, \ref{thm:coldstart}, and \ref{thm:heterophily}` so the numbers stay correct if the theorems are renumbered.
- 🔵 INFO **[L.3]** Symbol overloading in this range: `$M$` is both the number of latent states (line 423, `\mathbb{R}^{M \times k}`) and the number of SIGReg slices (line 490, `$M = 128$ slices`). `$m$` is both the modality index (line 419, `$m \in \{S, T\}$`) and the anchor count (lines 357, 493, 509). `$\lambda$` is the eigenvalues, the SIGReg weight (line 203) and the ridge penalty (line 493). `$\sigma$` is both the singular values (line 493, `$\bar{\sigma}^2$`) and the sigmoid (line 500, `$1/\sigma(\text{shortest-path length})$`). `$K$` is both the LEAP anchor count (line 500) and the kernels `$K_S, K_T$`. Each is clear in context, but renaming the slice count and the LEAP anchor count would remove the worst clashes.
- 🔵 INFO **[L.3]** The residual changes sign within one sentence (line 433): `applied to the residual $(K_T - K_S) V_S$, then gives ... \| (K_S - K_T) V_S \|_F`. The norms are equal; using one order would read cleaner.
- 🔵 INFO **[L.3]** `Kullback--Leibler (KL) term` (line 500) defines the abbreviation KL, which is never used again. It can be dropped.
- 🔵 INFO **[L.3]** `For symmetric Bilevel SIGReg + $P^\star(Z)$` (line 490) capitalizes "Bilevel", but line 366 has `symmetric neural bilevel`. Lowercase it.
- 🔵 INFO **[L.3]** `Hard PCA subspace truncation ... degrades WebKB MRR below unwhitened Stiefel` (line 509) is missing a noun. Suggest `below unwhitened Stiefel alignment`.
- 🔵 INFO (consistency, not grammar): line 394 says unpaired alignment `requires a small anchor set ($m \approx r$)`, but line 357 sets `$r = \max(8, \lfloor m/2 \rfloor)$`, which gives $m = 2r$ at $m = 16$. Consider `$m = O(r)$`. Line 487 says `All experiments use strict zero-leakage 70\% / 15\% / 15\% node splits`, but the ogbn-arxiv run (line 296) uses a chronological split. Consider `All random-split experiments`.

### 🟢 PASS

- 🟢 PASS **[L.3]** No misspelled words in the range. Phase 2's dictionary misses (e.g. `bilevel`, `eigenspace`, `perceptron`, `transductive`, `reimplement`, `row-orthonormal`) are all correct technical terms.
- 🟢 PASS **[L.3]** No repeated words, no unbalanced braces or `$`, no missing `~` before `\ref`/`\citet`, and no stray spaces before punctuation in lines 235–513.
- 🟢 PASS **[L.3]** `\method` (`PGJ\xspace`) spaces correctly in every use in the range (`\method uses`, `\method beats`, `\method's`, etc.).
- 🟢 PASS **[L.3]** The subsection and paragraph headings in the range are grammatical and consistently title-cased.


## B07: Captions (L.3), contractions (L.8), e.g./i.e. (L.10, F.1)

Scope: all 5 figure captions and the algorithm caption in `paper/main.tex`, all 15 table captions in `paper/tables/*.tex`, and the full text for L.8 and L.10. I read every caption word by word and checked its claims against the table cells, or against the figure PNGs in `paper/figs/`, since there is no compiled PDF. Line numbers are for main.tex unless a table file is named.

### L.3: Captions

#### Figure 1 (`fig:teaser`, line 83)
- 🟡 WARN L.3: "The gate is the paper's main contribution: it beats a constant mixing weight on every graph we test and also improves supervised structural scores". The paper itself contradicts this. The gate does not beat a constant weight for LEAP (line 292: "For LEAP the degree gate does not carry over"). On ogbn-arxiv it beats a constant weight only after the τ0 grid is widened, and the two-tower model on arXiv is 0.584 versus 0.586. Fix: "it beats a constant mixing weight for both of our encoders on all five random-split graphs and also improves two supervised structural scores (the two-tower model and DEAL), though not LEAP".
- 🟢 PASS L.3: Grammar is fine, and the panel content matches the figure: the encoder box says "JEPA or Spectral-PPR", the structure score is ⟨P_S s_u, Q t_v⟩, and (b) plots weight against degree.
- 🔵 INFO L.3: Panel (b) draws curves for τ0 = 1.5, 3 and 8, and the caption never says what the thin and thick curves are. You could add "curves for τ0 ∈ {1.5, 3, 8}".

#### Figure 2 (`fig:theory`, line 160)
- 🟡 WARN L.3: "bad-view SSL drops world-explained fraction $\rho$ once retention $\beta > \lambda_k = 0.135$". There are two problems.
  - Grammar: an article is missing. Fix: "bad-view SSL's world-explained fraction $\rho$ drops once …".
  - Figure: in panel (b) the orange step is drawn at β ≈ 0.10, to the left of the dotted threshold line at 0.135. This is probably a step-plot drawstyle artifact, but the picture contradicts the caption. Redraw it with the drop at the threshold, or mark the sampled β values.
- 🔵 INFO L.3: Panel (b) also shows a second drop near β ≈ 0.75, from 0.75 to 0.25. Neither the caption nor the text mentions it.
- 🟢 PASS L.3: (a) and (c) match the figure: 0/285 violations, text cosine 0.393, identity 0.499, signed 0.685, bilevel 0.711 at h = 0.05.

#### Figure 3 (`fig:main_bars`, line 253)
- 🔴 FAIL L.3: "structure alone trails text cosine on the sparse citation graphs". PubMed is a citation graph, and panel (a) uses PubMed (RoBERTa), where the structure bar (0.391) is above text cosine (0.377), as in Table 1. Fix: "structure alone trails text cosine on Cora and CiteSeer".
- 🟡 WARN L.3: "so the gain comes from the fusion rule". The text only claims "Most of \method's gain … therefore comes from degree-adaptive fusion" (line 272). Fix: "so most of the gain comes from the fusion rule".
- 🟡 WARN L.3: "(c) … signed structure with fusion against text cosine and the earlier, unregularized pipeline". Panel (c) also shows "Bilevel P*, fused" bars, which the caption leaves out. Add "and the bilevel $P^\star$ variant".
- 🔵 INFO L.3: The figure labels say "OpenAI-3", but the text and tables say "OpenAI emb-3" (F.1).

#### Figure 4 (`fig:alignment_law`, line 330)
- 🟡 WARN L.3: "20 dataset-encoder pairs across five text-attributed graphs including Platonic-Wiki-BERT". As written, the graphs include Platonic-Wiki-BERT, which is a text encoder. Fix: "20 dataset-encoder pairs (including Platonic-Wiki-BERT) across five text-attributed graphs".
- 🟢 PASS L.3: The counts add up: 60 = 20 pairs × 3 structural encoders, and n = 40 without BadView. Triangles are BadView-SSL in the legend.
- 🔵 INFO F.1: "three seeds" here, but "3 seeds" in every other caption.

#### Figure 5 (`fig:anchors`, line 353)
- 🟡 WARN L.3: "Unpaired alignment ($m = 0$) exhibits rotational symmetry ambiguity". The text says the failure is "discrete sign and reflection flips" (line 359). Use the same wording, for example "remains ambiguous up to sign and reflection flips".
- 🟡 WARN L.3: "raise ROC-AUC from chance (0.50) to 0.70 to 0.75". The two "to"s read badly. Fix: "to between 0.70 and 0.75". Also, at m = 0 the plotted ROC-AUC is about 0.53 to 0.56, not 0.50. The caption also never says what the error bars show or over how many seeds.
- 🔵 INFO L.3: The caption does not say which graphs and encoders panel (b) uses (WikiCS LLM2Vec, Cora OpenAI emb-3 and Cora SBERT); only the legend does.

#### Algorithm 1 (line 223)
- 🟡 WARN L.3: "Platonic Graph Alignment (\method)", and the macro expands to "PGJ". The acronym does not match the name, which would give "PGA". Either rename the method or change the acronym. The same expansion is at line 78.

#### Table 1 (`tab1_main.tex`)
- 🟡 WARN L.3: "structure-only scores trail text cosine on every public Cora and CiteSeer row and on PubMed SBERT". This list is incomplete: on PubMed RoBERTa, Spectral-PPR structure-only is 0.338, below text cosine at 0.377. Fix: "… on PubMed SBERT, and for Spectral-PPR on PubMed RoBERTa". The caption also never says what "public" means (that the Platonic-Wiki-BERT rows are excluded).
- 🟢 PASS L.3: The other claims check out against the cells. The better fused score beats text cosine, Sup-MLP and BadView on every row. The smallest margin for either fused variant is 0.045, Spectral-PPR on CiteSeer SBERT (0.483 − 0.438).
- 🔵 INFO F.1: The caption says "the supervised MLP", the column says "Sup-MLP", and the text says "Sup-MLP-Link".

#### Table 2 (`tab2_heterophilic.tex`)
- 🟡 WARN L.3: The caption never says what the "±" values are (std over seeds), and the column header "Dataset (hom.)" does not explain that "hom." means homophily. Add "mean ± std; hom. = edge homophily".
- 🟢 PASS L.3: Every number matches the cells: 39% to 69% (0.304/0.217, 0.232/0.167, 0.322/0.191), 19% to 34% (against Table 5), and 0.615 → 0.819 / 0.835.
- 🔵 INFO F.1: "New-to-Existing" is capitalized here but written "new-to-existing" in Table 1. The table says "Amazon" and the caption says "Amazon-ratings".

#### Table 3 (`tab3_cross_graph.tex`)
- 🟡 WARN L.3: "Text cosine, raw or centered, beats both structure-fitted maps on every pair". On Cora to WikiCS, raw cosine (0.224) is below $Q_{\mathrm{tgt}}$ (0.226); only centered cosine beats it. Fix: "The better of raw and centered text cosine beats …".
- 🟢 PASS L.3: The Ret. column equals $Q_{\mathrm{src}}/Q_{\mathrm{tgt}}$ on all six rows.

#### Table 4 (`tab4_badview_factorial.tex`)
- 🟡 WARN L.3: "Under the bad view, EmbTable has no message passing, so it never observes edges during training." EmbTable has no message passing under either view; it is only under the bad view that it never sees edges. Fix: "EmbTable has no message passing, so under the bad view it never observes edges during training."
- 🔵 INFO L.3: The caption says "mean $\pm$ std", but the AUC columns show means only. The columns say "AUC" where the other tables say "ROC-AUC".

#### Table 5 (`tab5_v2_ablation.tex`)
- 🟡 WARN L.3: The caption does not name the structural encoder. The Cora (0.255) and WikiCS (0.412) values match Spectral-PPR in Table 1, not SIGReg-JEPA. Add "Spectral-PPR structure".
- 🟡 WARN F.1: "(0.181 vs.\ 0.241)" is the only "vs." in the paper; everywhere else it is "versus".
- 🟢 PASS L.3: The claims "best on three of six" and "within 0.011 of the best on the other three" both check out.

#### Table 6 (`tab6_two_tower.tex`)
- 🟡 WARN L.3: "with $\tau_0$ chosen on validation from the same grid". "The same grid" has no antecedent in the caption. Fix: "from \method's grid {0.1, …, 20}".
- 🟢 PASS L.3: The values marked ∗ match Table 1, and "within 0.014" holds (largest gap 0.013).

#### Table 7 (`tab7_cost.tex`)
- 🟡 WARN L.3: "SIGReg-JEPA trains longer on PubMed and BookHis, as in Table~\ref{tab:main_results}." Table 1 shows no training lengths; the epochs are in Appendix B. Fix: "… with the settings of Appendix~\ref{app:details}".
- 🟢 PASS L.3: The rest of the caption matches the table. LEAP's "1{,}000 epochs" equals 40 checkpoints × 25 epochs, the search sizes (8 and 12) are right, and Spectral-PPR has no parameter row.

#### Table 8 (`tab8_degree_breakdown.tex`)
- 🟡 WARN L.3: "Table~\ref{tab:degree_matched} traces this to mixing differently weighted candidates". Table 9 has no degree buckets; the per-bucket matched results appear only in the text (line 318). Fix: "Section~\ref{sec:degree} traces this …".
- 🟡 WARN L.3: "Table~\ref{tab:main_results} splits". The overall values differ from Table 1 without explanation: PubMed fused is 0.455 here and 0.472 there, and structure is 0.352 versus 0.362. Say this is a separate run.
- 🟢 PASS L.3: The share rows add up to about 100%, and the crossover degrees (4, 4, 8, 16) match the cells.

#### Table 9 (`tab9_degree_matched.tex`)
- 🟡 WARN L.3: "drawn from the at least 300 observed nodes whose observed degree is closest to $u$'s" is ungrammatical. Fix: "drawn from the 300 or more observed nodes whose degree is closest to $d_u$".
- 🟡 WARN L.3: Only the matched Fused value is bold, although the random Fused value is also the best in every row, and the caption does not say what bold means.

#### Table 10 (`tab10_gate_ablation.tex`)
- 🟡 WARN L.3: The caption never gives the τ0 grid, yet line 296 says "With the grid of Table~\ref{tab:gate_ablation}". Add "τ0 ∈ {0.1, 0.5, 1.5, 3, 8, 20}".
- 🟡 WARN L.3: "A fixed weight with a popularity prior beats the gate in 2 of 20". In three more cells it is numerically higher than the gate (WikiCS Spectral-PPR matched 0.601 > 0.599, BookHis SIGReg-JEPA 0.496 > 0.493, BookHis Spectral-PPR 0.521 > 0.518). Say that "beats" means the bootstrap interval excludes zero.
- 🟡 WARN L.3: "adding the same prior to the gate beats it in 18 of 20 and ties in 2". "It" is ambiguous. Read as "the gate", the claim is false, because CiteSeer SIGReg-JEPA random drops from 0.483 to 0.481. Fix: "the gate with the same prior beats the fixed weight with the prior in 18 of 20 and ties in 2".
- 🔵 INFO L.3: The two "+ prior" headers are told apart only by their position. Consider "Fixed $w$ + prior" and "Gate + prior".

#### Table 11 (`tab11_webkb_signed.tex`)
- 🟡 WARN L.3: "on all three graphs, in 11 of 15 seed-level comparisons" joins two facts with a bare comma. Fix: "on all three graphs and in 11 of 15 seed-level comparisons".
- 🟡 WARN L.3: The signed (\method) row does not match Tables 2 and 5. Fused MRR is 0.306 / 0.226 here and 0.304 / 0.232 in Table 2; structure-only is 0.195 / 0.249 here and 0.198 / 0.255 in Table 5. The text at line 366 uses both sets of numbers. Say in the caption that this is a separate run.
- 🔵 INFO L.3: "every row uses GCV-Ridge-Polar alignment" also covers the Text cosine row, which uses neither alignment nor fusion. The caption's ROC-AUC claim cannot be checked from the table.

#### Table 12 (`tab12_deal.tex`)
- 🟡 WARN L.3: "The last two columns are \method's fused scores." There are two column groups, so SIGReg and Spectral appear twice. Fix: "The SIGReg and Spectral columns are …" (the same fix applies to Table 14).
- 🟡 WARN L.3: The Spectral-PPR values on CiteSeer (0.478 random, 0.665 matched) differ from Tables 1, 10 and 13 (0.483, 0.667) and from Table 14 (0.482, 0.667). Make the values agree or explain why they differ.

#### Table 13 (`tab13_gate_candidates.tex`)
- 🟡 WARN L.3: The column group header "Gate $-$ (full ranking)" reads as the gate minus the full ranking. Fix: "Gate $-$ other rule (full ranking)".
- 🟢 PASS L.3: "all 30 random, matched and full-ranking cases" and "ties in 7 of 10" both match the ∗ marks.

#### Table 14 (`tab14_leap.tex`)
- 🟡 WARN L.3: "The last two columns are \method's fused scores" has the same two-group problem as Table 12.
- 🟢 PASS L.3: The +/− marks match the win, tie and loss counts in the text (2/4/4 with the usual grid, 4/2/4 with the wide grid).

#### Table 15 (`tab15_chrono_arxiv.tex`)
- 🔴 FAIL L.3: "We run the baselines with random and degree-matched candidates only." The Two-tower rows have only Random values; Matched is "--". Fix: "We run DEAL and LEAP with random and degree-matched candidates and the two-tower model with random candidates only."
- 🟡 WARN L.3: The table has a "LEAP + gate$_{\text{wide}}$" row, but the caption gives grids only for \method, DEAL and the two-tower model. State LEAP's grid.
- 🟡 WARN L.3: "100 of exactly the positive's degree". A positive is an edge, not a node. Fix: "… of exactly the degree of the positive's existing endpoint", as Table 13 puts it.
- 🔵 INFO L.3: "$\tau_0 \in [0.1, 500]$" reads as a continuous interval, but it is a grid. The caption writes "Prior" capitalized, while the rows use "+ prior".

#### All tables and captions
- 🟡 WARN L.3: Bold is used in Tables 1–6, 8–10 and 12–15, and no caption says what it marks. From the cells it is the best value per row or column group. Add "Bold: best per row (per negative set)" or similar to each.
- 🟡 WARN F.1: Names of two people are joined with a hyphen ("Davis-Kahan" in the Figure 2 caption, "Epps-Pulley", "Gromov-Wasserstein", "Sinkhorn-Procrustes", "Eckart-Young"), but with an en dash in "Kullback--Leibler" (line 500). Pick one style; the en dash is standard.
- 🔵 INFO F.1: Serial-comma use varies. The Figure 4 caption has "datasets, encoders, and splits", but the Table 6 caption has "loss, width, learning rate and stopping epoch" and "PubMed, WikiCS and BookHis".
- 🔵 INFO: Some numbers differ slightly between tables. Matched popularity on CiteSeer is 0.064 in Table 9 and 0.065 in Table 10, matched text 0.618 versus 0.617, and WikiCS matched fused 0.560 versus 0.563.

#### Outside L.3 captions, found while checking tables
- 🔴 FAIL (text and table mismatch): "compares five alignment regularizers" (line 509). Table 5 has four rows: Unwhitened Stiefel, AutoShrink, GCV-Ridge and GCV-Ridge-Polar. Change it to "four", or add the missing row.

### L.8: No contractions
- 🟢 PASS L.8: I searched main.tex and all table files for n't, 're, 'll, 've, 'd, 'm, it's, let's, that's, there's and what's. There are no matches. Every apostrophe is a possessive. This confirms the Phase 2 result.

### L.10 and F.1: e.g. and i.e.
- 🟢 PASS L.10: There is no "e.g.", "i.e.", "eg.", "ie.", "etc." or "cf." anywhere in the text, captions or appendix. The paper writes "for example" throughout (for example lines 259, 272 and 276), always correctly in the sense of "for example".
- 🟢 PASS F.1: With no abbreviations, italic consistency does not arise. This confirms Phase 2.

### Counts
🔴 3 · 🟡 33 · 🟢 15 · 🔵 13


## B08 Language (b): L.7, L.9, F.1, F.2, F.3

Source checked: `paper/main.tex` (all 513 lines) and every caption in `paper/tables/*.tex`. No PDF, so this is judged from the source. Line numbers are only there to help; each quote can be searched with Ctrl+F.

### L.7 Consistent simple present tense

Every section except Related Work is checked. Related Work (lines 376 to 388) uses past tense ("conjectured", "proved", "introduced", "aligned") for prior work, which the rule allows.

- 🟡 WARN L.7: "Matching also shows how much of the structural score's high-degree advantage was popularity" (Sec. 4.4, l.320). The sentence starts in the present and then switches to the past. Fix: "...high-degree advantage is popularity".
- 🟡 WARN L.7: "We tried two ways to make fused scores comparable across candidates" (l.322). The results in the same paragraph are reported in the present ("recovers", "falls", "changes"). Fix: "We test two ways...".
- 🟡 WARN L.7: "in repeated runs these cells varied by about 0.01 MRR" (l.344). Fix: "these cells vary by about 0.01 MRR across repeated runs".
- 🟡 WARN L.7: "the view effect was sensitive to the initialization scale (with std 0.5, EmbGCN + BadView led EmbGCN + GoodView on WikiCS" (l.346). Fix: "the view effect is sensitive to the initialization scale (with std 0.5, EmbGCN + BadView leads EmbGCN + GoodView...".
- 🟡 WARN L.7: "two per-degree recalibrations we tried did not raise overall MRR consistently" (Limitations, l.399). Fix: "two per-degree recalibrations (Section~\ref{sec:degree}) do not raise overall MRR consistently".
- 🟡 WARN L.7 (caption, tab12_deal.tex): "DEAL's selected training length was the longest in the grid on most splits". Fix: "is the longest".
- 🔵 INFO L.7: "SIGReg-JEPA's settings were tuned earlier in development" (l.304). This past tense is justified because it describes a past tuning choice. Keep it.
- 🔵 INFO L.7: "which the baselines were not given" (l.300). This describes an experimental choice, so it is acceptable. Optional present form: "which the baselines do not use".
- 🔵 INFO L.7: "an earlier, unregularized version of the pipeline, which used degree-weighted SIGReg and unregularized alignment" (App. C, l.511). Justified: it describes an earlier version.
- 🔵 INFO L.7: "we have not established what separates them" (l.292). The present perfect is fine.
- 🟢 PASS L.7: Abstract, Introduction, Theoretical Analysis, Method, the rest of Empirical Studies, Conclusion and Appendices A and B are in the simple present. I also confirm the script's PASS: no "We + past verb" outside the sentences above.

### L.9 Abbreviations spelled out at first use

#### Script candidates from phase2_results.md, confirmed or rejected

- 🔴 FAIL L.9 (confirmed) **MLP**: first use is "a supervised MLP and bad-view SSL on every row" (Intro, l.87). It is never written as "multilayer perceptron (MLP)". Line 246 has "a 2-layer multilayer perceptron trained with binary cross-entropy" but does not link it to "MLP", and "Sup-MLP baseline" (l.174) comes before that. Fix: at l.87 write "a supervised multilayer perceptron (MLP)".
- 🔴 FAIL L.9 (confirmed) **SSL**: first use is the same sentence, "a supervised MLP and bad-view SSL on every row" (l.87). "Self-supervised learning (SSL)" appears nowhere. Line 76 says "graph self-supervised methods" but never introduces the abbreviation. Fix: at l.76 write "graph self-supervised learning (SSL) methods such as DGI".
- 🟡 WARN L.9 (confirmed) **SIGReg**: first use is "trained with uniform-node SIGReg" (Fig. 1 caption, l.83), with no citation and no expansion. The full name never appears in the paper. The cited first use comes later: "LeJEPA's Epps-Pulley SIGReg anti-collapse loss \citep{epps1983normality,balestriero2026prh}" (l.194). Fix: spell it out at l.78 or l.83, e.g., "Sketched Isotropic Gaussian Regularization (SIGReg)", with a citation.
- 🟡 WARN L.9 (confirmed) **BCE**: "loss (InfoNCE, or BCE with 3:1 random negatives)" (l.270). The term "binary cross-entropy" appears at l.246, but "(BCE)" is never attached to it. Fix: at l.246 write "binary cross-entropy (BCE)".
- 🟡 WARN L.9 (confirmed) **InfoNCE**: "loss (InfoNCE, or BCE" (l.270), with no citation and no explanation. Fix: cite the paper that introduced it (van den Oord et al., 2018), or write "the InfoNCE contrastive loss \citep{...}".
- 🟡 WARN L.9 (confirmed) **EmbTable / EmbGCN / GoodView / BadView / AnonGCN**: "Under these settings the EmbTable + GoodView cell reproduces the full SIGReg-JEPA trainer" (l.342). The text uses these cell names without defining them. "AnonGCN" appears only in Table 4. Appendix B gives a partial explanation ("(EmbGCN and EmbTable)", l.496). Fix: in the sentence "crosses three architectures with both view types", name them: "AnonGCN (a GCN on the 7 anonymous features), EmbGCN (the same GCN on learnable per-node embeddings) and EmbTable (embeddings only), each with BadView or GoodView pairs".
- 🔵 INFO L.9 (rejected as an abbreviation) **GCV-Ridge-Polar**: GCV is defined at l.78, but the full name is used in the Introduction ("On heterophilic WebKB, GCV-Ridge-Polar alignment with degree-adaptive fusion", l.91) before Sec. 3.3 explains it. Optional: write "our ridge-then-polar alignment" in the Introduction.
- 🔵 INFO L.9 (rejected; it is the paper's baseline name, explained at l.246) **BadView-SSL**: its SSL part depends on the SSL fix above. It is first used in "the BadView-SSL baseline of Section~\ref{sec:experiments}" (l.129), before l.246 defines it. That forward reference is acceptable.
- 🟢 Rejected **DEAL, LEAP**: both are method names cited at first body use ("DEAL \citep{hao2020deal}", l.76; "LEAP \citep{samy2025leap}", l.87). In the abstract they appear without citations, which is normal for an abstract (🔵 INFO).
- 🟢 Rejected **JEPA**: defined at l.76, "Joint-Embedding Predictive Architectures (JEPAs)". The earlier hit is from `\icmlkeywords`, which is metadata and is not printed.
- 🟢 Rejected **PageRank, OpenAI, CiteSeer, PubMed, WikiCS, BookHis, WebKB**: proper names and dataset names. The datasets are cited at l.242. One gap: WebKB has no citation of its own (🔵 INFO, outside this rule).
- 🟢 Rejected **MRR**: defined at its first use, "(0.006 to 0.057 Mean Reciprocal Rank, MRR)" (l.87).
- 🟢 Rejected **ROC-AUC**: defined at its first use in the Fig. 2 caption ("receiver operating characteristic area under the curve, ROC-AUC", l.160) and again at l.164.
- 🟢 Rejected **MSE**: defined at l.198, "mean squared error (MSE)".
- 🟢 Rejected **RoBERTa, SBERT, LLM2Vec, BERT** (inside Platonic-Wiki-BERT): all cited at l.246.
- 🟢 Rejected **SIGReg-JEPA, PPR-walk**: names built from defined parts.
- 🔵 INFO (rejected as an abbreviation) **FastText**: "anisotropic FastText averages ($d = 300$)" (l.208). It is a tool name, but references.bib has no citation for it. Add Bojanowski et al. (2017) at first use.

#### Missed by the script

- 🟡 WARN L.9 / F.1 **PGJ does not match its expansion**: "Platonic Graph Alignment (\method)" (l.78, and the algorithm caption "Platonic Graph Alignment (\method)", l.223). The letters of PGJ do not match P-G-A. The abstract introduces it only as "one closed-form orthogonal map (PGJ)", so the abstract's first use has no full name either. Fix: make the name and the letters agree (e.g., "Platonic Graph JEPA (PGJ)", or rename the abbreviation to PGA), and give the full name in the abstract.
- 🟡 WARN L.9 **std**: "error bars show $\pm 1$ std" (Fig. 4 caption, l.253) and "with std 0.5" (running text, l.346). It is never spelled out, and the text elsewhere writes "seed standard deviations" (l.272) and "standard deviation 1.0" (l.496). Fix: write "standard deviation" in running text. In captions, "std" is acceptable once defined.
- 🟡 WARN L.9 **LeJEPA**: "using LeJEPA's Epps-Pulley SIGReg anti-collapse loss" (l.194). This names a prior work that has no entry of its own in references.bib. The cited balestriero2026prh is "Proving and Improving the Platonic Representation Hypothesis with JEPAs". Fix: cite the LeJEPA paper, or drop the name.
- 🟡 WARN L.9 **Sup-MLP**: "outperforms text cosine and the Sup-MLP baseline" (l.174). It is used before l.246 defines the baseline, and under a different name (see F.1).
- 🔵 INFO L.9 **kNN / $k$-NN**: "Text-kNN-Struct (Cold-Brew style structural imputation" (l.246) and "feature-space $k$-NN imputation" (l.379). Both are common, but "$k$-nearest-neighbor" is never written out.
- 🔵 INFO L.9 **RMSE**: "the population root-mean-square error of the aligned score" (l.116), followed by $\mathrm{RMSE}_{\mathrm{cold}}$. The term is spelled out right before the symbol, which is acceptable. Adding "(RMSE)" would make the link explicit.
- 🔵 INFO L.9 **GPU**: "one NVIDIA L4 GPU" (tab7 caption). Common enough to leave.
- 🔵 INFO L.9 **repeated definitions**: GCV is defined twice ("Generalized Cross-Validation (GCV)", l.78 and l.214). So are PPR ("personalized PageRank (PPR)", l.78; "Personalized PageRank (PPR)", l.98), ROC-AUC and SBM (l.160 and l.164), and MRR (l.87, l.244, and the tab2 caption "Mean Reciprocal Rank (MRR)"). Define each once in the text. A caption may repeat a definition.
- 🟢 PASS L.9: GNNs (l.72), TAGs (l.87), PCA (l.208), SVD (l.218), GW (l.359) and KL (l.500) are spelled out at first use. GCN, GraphSAGE, SEAL, BUDDY, DGI, BGRL, GraphMAE, MaskGAE, H2GCN and Cold-Brew are cited at first use.

### F.1 Consistency

#### Method, encoder and baseline names

- 🟡 WARN F.1 **"degree gate" versus "degree-adaptive fusion"**: the title says "Degree-Adaptive Fusion", the abstract "this degree gate", and the Introduction "a degree-adaptive fusion rule" (l.74). The next paragraph then says "A structural score for the gate" (l.76) before the word "gate" has been introduced. Sec. 3.1 ("How Much to Trust Structure: Degree-Adaptive Fusion") never says "gate", while Sec. 4.3 is titled "The Gate across Structural Scores". Other variants: "Degree-adaptive weighting helps the tower" (l.272), "the degree-fused tower" (l.304), "so we keep the global rule" (l.322), "the mixing rule" (l.169). Fix: at l.74 and in Sec. 3.1, say once "degree-adaptive fusion, which we call the degree gate", then use "the gate" throughout.
- 🟡 WARN F.1 **SIGReg-JEPA versus SIGReg**: the text says "SIGReg-JEPA" (40 times). The tables use "SIGReg": tab1 header "SIGReg (structure) & SIGReg", tab12 and tab14 headers "& SIGReg & Spectral", and tab15 rows "SIGReg + gate". "SIGReg" also names the loss ("SIGReg weight", "the same SIGReg loss"), so the short form is ambiguous. The Introduction calls the encoder "a negative-free JEPA trained on personalized PageRank (PPR) node pairs" (l.78). The Fig. 1 caption calls it "a good-view JEPA over distinct PPR node pairs". Related Work calls it "Our PPR-pair encoder" (l.382), and l.272 says "the JEPA structural encoder". Fix: name it "SIGReg-JEPA" in the Introduction and use that name in every table header (or define a short form once).
- 🟡 WARN F.1 **Spectral-PPR versus Spectral**: tab12, tab14 and tab15 write "Spectral" ("Spectral + gate", "& SIGReg & Spectral \\"). The text writes "Spectral-PPR" (43 times), and the abstract writes "its training-free spectral variant". The tab15 caption admits the shorthand ("SIGReg and Spectral are \method's two structural encoders"). Fix: use the full names, or define the short forms in each table that uses them.
- 🟡 WARN F.1 **"Platonic Graph Alignment" versus "Graph Platonic Alignment"**: the method is "Platonic Graph Alignment (\method)" (l.78), while Theorem 1 is "[Graph Platonic Alignment and Kernel-Mismatch Bound]" (l.104), and its proof heading is "(Graph Platonic Alignment)" (l.417). The word order is swapped. If the theorem's name is meant to be distinct, choose a clearly different name. Otherwise use one word order. See also the L.9 note on the letters of PGJ.
- 🔵 INFO F.1 **What "PGJ" names**: the abstract attaches PGJ to the map ("one closed-form orthogonal map (PGJ)"), the Introduction to the whole label-free score, and tab5 to the aligner ("GCV-Ridge-Polar (PGJ)"). Use it for one thing.
- 🟡 WARN F.1 **Sup-MLP-Link versus Sup-MLP**: "Sup-MLP-Link" appears 6 times in the text. "Sup-MLP" appears at "the Sup-MLP baseline" (l.174), in the tab1 caption "Sup-MLP and BadView-SSL come from an earlier run" and in the tab1 header "& Sup-MLP &". The Introduction calls it "a supervised MLP" (l.87). Fix: use one name.
- 🟡 WARN F.1 **BadView-SSL versus bad-view SSL**: when the text means the baseline, it switches between "BadView-SSL" and other forms: "a supervised MLP and bad-view SSL on every row" (l.87), "the original bad-view baseline" (l.91), "anonymous-GCN bad-view SSL" (l.396), "Bad-view node-corruption SSL (triangles)" (Fig. 3 caption) and "same-node augmentation SSL (BadView-SSL)" (tab1 caption). Fix: write "BadView-SSL" for the baseline and keep "bad-view SSL" for the general class in the theory.
- 🔵 INFO F.1 **Two-tower naming**: the forms are "two-tower model", "two-tower text model", "the tower", "text tower", "supervised tower", "the fused tower", and "two-tower" used as a noun ("than the tuned two-tower on the three larger graphs", l.87; "the two-tower's selected setting", l.304). The hyphenation is consistent everywhere (🟢). Optional: use "two-tower model" on first mention in each section and "the tower" afterwards.
- 🔵 INFO F.1 **Bilevel encoder name**: "neural bilevel SIGReg + $P^\star(Z)$ JEPA" (Fig. 2 caption), "symmetric bilevel SIGReg + $P^\star(Z)$" (l.228), "symmetric neural bilevel" (l.366) and "bilevel $P^\star$" (tab2 caption).

#### Capitalization

- 🟡 WARN F.1: "symmetric Bilevel SIGReg + $P^\star(Z)$" (l.490) versus "symmetric bilevel SIGReg + $P^\star(Z)$" (l.228). Fix: lowercase "bilevel".
- 🟡 WARN F.1: "geometric-length Personalized PageRank (PPR) random walks" (l.98) versus "personalized PageRank (PPR) node pairs" (l.78) and "personalized PageRank propagation" (l.382). Fix: lowercase, and drop the second definition.
- 🟡 WARN F.1: "five homogeneous Text-Attributed Graphs from \citet{wang2025generalization}" (l.242, mid-sentence, with no abbreviation) versus "five text-attributed graphs" (abstract, l.244, l.253, l.330, l.392). Capitals are defensible only at the definition "Text-Attributed Graphs (TAGs)" (l.87). Fix: lowercase at l.242, or write "TAGs".
- 🟡 WARN F.1: "Cold-start New-to-Existing Mean Reciprocal Rank" (tab2 caption), "zero-shot to New-to-New links" (l.374) and "on New-to-New links of the target graph" (tab3 caption), versus "new-to-existing links" (l.220, l.244, l.379, tab1 caption) and "new-to-new links" (l.220). Fix: lowercase everywhere.
- 🔵 INFO F.1: "on Source Graph A and applies it zero-shot ... on a disjoint Target Graph B" (l.374) versus "the target graph" (tab3 caption). Lowercase is enough.
- 🟡 WARN F.1: heading case is mixed. "Capacity Versus View Control" (l.338) capitalizes the preposition, while "The Gate across Structural Scores" (l.265) and "Choosing a Text Encoder without Labels" (l.324) lowercase theirs. Fix: "Capacity versus View Control".

#### Word and symbol variants

- 🟡 WARN F.1: "vs." appears 2 times, in "Good-View vs.\ Bad-View Nuisance" (Theorem 2 title, l.112) and "(0.181 vs.\ 0.241)" (tab5 caption). "versus" appears 37 times. Fix: use "versus" in both places.
- 🟡 WARN F.1: "$\times$" and "times" are mixed for ratios. One set reads "by 2.9 to 13.1$\times$" (l.342), "by 1.2$\times$ on Cora" (l.344, l.396) and "up to 4$\times$ higher Hits@10" (l.359). The other reads "4 to 20 times faster" (abstract, l.87), "about 20 times less training time" (l.304) and "1.4 to 6.1 times as long" (l.306). Fix: pick one form.
- 🟡 WARN F.1: "Cora AUC & ... & WikiCS AUC" (tab4 header) versus "ROC-AUC" everywhere else. Fix: write "ROC-AUC" in the header.
- 🔵 INFO F.1: "std" (captions, l.346) versus "standard deviation" (l.272, l.496). See L.9.
- 🔵 INFO F.1: "on arXiv" (abstract), "the chronological arXiv split" (l.306) and "arXiv uses the chronological split" (tab7 caption) versus "ogbn-arxiv" (7 times). Fine if "arXiv" is meant as a short form, but say so once.
- 🔵 INFO F.1: "the mean nonzero squared singular value" (l.493) is the only unhyphenated "non-" word. Everywhere else is hyphenated ("non-isolated", "non-trivial", "non-negative", "non-neighbor"). Fix: "non-zero".
- 🔵 INFO F.1: the theorem and proof headings do not match. Theorem 2 is "Cold-Start Link Error and Good-View vs.\ Bad-View Nuisance", but its proof is "(Cold-Start Link Error and Nuisance Leakage)". Theorem 3 is "Learned Linear Predictor Recovers the Signed Spectrum", but its proof is "(Learned Linear Predictor $P_S$)". Theorem 2 labels its parts "(a)/(b)", while Theorem 3 uses "1/2/3" (proofs: "Part (a)." versus "Part 1."). The proofs follow their theorems, so this is minor.
- 🔵 INFO F.1: MRR is defined three times with different punctuation: "(0.006 to 0.057 Mean Reciprocal Rank, MRR)" (l.87), "Mean Reciprocal Rank (MRR)" (l.244) and the tab2 caption. Define it once, with parentheses.

#### Dash types

- 🟡 WARN F.1: "plus the Kullback--Leibler (KL) term" (l.500) uses an en dash. Every other two-name term uses a hyphen: "Davis-Kahan bound" (Fig. 2 caption), "Epps-Pulley", "Entropic Gromov-Wasserstein", "Eckart-Young theorem" (l.458) and "Sinkhorn-Procrustes". Fix: "Kullback-Leibler". This also removes one of the two dashes counted under F.2.
- 🟢 PASS F.1: there are no em dashes (---, —) or Unicode en dashes anywhere. Numeric ranges in running text use "to", consistently. The "--" ranges and empty-cell marks appear only inside tables.

#### Number formatting

- 🔵 INFO F.1: thousands separators are written two ways in the source: "Cora (2,708 nodes, 5,278 undirected edges)" (l.242), "(22,662 nodes" (l.394) and "up to 5,000 random non-isolated pairs" (l.493), versus "at most 3{,}000 new-to-existing test edges" (l.244), "369{,}033 observed edges" and "1{,}684\,s" (l.306), and "up to 10{,}000 epochs" (l.502). In text mode both print the same, so the PDF is unaffected. Make the source uniform anyway.
- 🔵 INFO F.1: node counts appear in two styles. Amazon-ratings is "On 24.5k-node Amazon-ratings" (l.368) and "(24,492 nodes, 0.380)" (l.242). BookHis is "on 41.6k-node BookHis" (l.490) and "BookHis (41,551 nodes" (l.242). Optional: use one style.
- 🔵 INFO F.1: four-digit technical constants have no comma ("4096-dimensional", "$d = 1703$", "batch size 2048"), while counts do ("5,000", "3{,}000", "1{,}000"). This is acceptable for dimensions and batch sizes.

#### Checked and consistent

- 🟢 PASS F.1 "e.g." styling: there are 0 "e.g." and 0 "i.e."; the paper writes "for example" throughout.
- 🟢 PASS F.1 "two-tower": always hyphenated (21 "two-tower" plus 7 "Two-tower" at row starts and table headers). There is no "two tower".
- 🟢 PASS F.1 "cold-start": hyphenated as an adjective ("cold-start link prediction") and open as a noun ("what makes structure useful in cold start", l.74; "Chronological cold start on ogbn-arxiv", tab15 caption). That is a consistent rule, so I reject the script's WARN. The same holds for "closed-form"/"in closed form", "bad-view SSL"/"under the bad view" and "message-passing encoder"/"without message passing": the script's four F.1 WARNs are all correct adjective/noun pairs.
- 🟢 PASS F.1: these names are spelled the same everywhere: "Mutual-10NN", "Hits@10", "OpenAI emb-3", "Platonic-Wiki-BERT", "GCV-Ridge-Polar", "Epps-Pulley", "Amazon-ratings", "Roman-empire", "WikiCS", "CiteSeer", "PubMed" and "BookHis". The labels "Section~", "Table~", "Figure~", "Appendix~" and "Theorem~" are always written out, with no abbreviated forms.

### F.2 No more than a couple of dashes

- 🟢 PASS F.2: running text and captions contain exactly 2 dashes. One is "Numerical verification of Theorems~\ref{thm:align}--\ref{thm:heterophily}" (Fig. 2 caption, a correct range dash). The other is "the Kullback--Leibler (KL) term" (l.500). There are no em dashes ("---" or "—") anywhere. I confirm the script's count.
- 🔵 INFO F.2: "Kullback--Leibler" can become "Kullback-Leibler" (see F.1). That leaves one dash, and "Theorems 1 to 3" would remove it too. The "--" marks inside tables (empty cells, "2--3", "5{,}675--7{,}600") are left to the tables reviewer.

### F.3 Bold only where necessary (running text)

- 🟢 PASS F.3: `main.tex` has 14 `\textbf` outside tables, and all are structural labels, not emphasis:
  - Theorem 2's part labels "\item[\textbf{(a)}]" and "\item[\textbf{(b)}]".
  - Theorem 3's item titles "\textbf{Identity-predictor collapse:}", "\textbf{Signed recovery via $P_S$:}" and "\textbf{Rotational equivariance:}".
  - The algorithm's step labels "\textbf{Stage 1 (topology-only encoder):}", "Stage 2", "Stage 3" and "\textbf{Cold-start inference ($v \in V_{\mathrm{test}}$):}".
  - The proof part labels "\textbf{Part (a).}", "Part (b).", "Part 1.", "Part 2." and "Part 3.".

  No sentence or phrase in running text is bolded for emphasis, and the only `\emph` uses are the two defined terms "\emph{good views}" and "\emph{bad views}" (l.76). I downgrade the script's WARN to PASS.
- 🔵 INFO F.3: Theorem 2 uses bold letters "(a)/(b)" while Theorem 3 uses plain enumerate numbers with bold titles. Optional: match the two styles.

### Counts

- 🔴 FAIL: 2 (MLP and SSL never spelled out)
- 🟡 WARN: 29 (L.7: 6, L.9: 8, F.1: 15)
- 🔵 INFO: about 25
- 🟢 PASS: 14 (including 6 script candidates rejected under L.9)


## B09 — Formatting and citation density (F.4, F.5, F.6, F.7, C.4)

Checked from source: `paper/main.tex` (all 513 lines), all 15 `paper/tables/*.tex` (every caption, header cell and row label), `paper/references.bib` (51 entries). No PDF, so figure-internal labels (text inside `figs/*.pdf`) were not checked.

Phase 2 cross-check: the F.4 "capital after a colon" hit (`from \citet{wang2025generalization}: Cora`) is a false positive (proper noun). The F.6 hit `0.0005` is a loss weight, not a result (false positive). The F.4 table-header count is reinterpreted below. The F.7 counts are right in substance, and the specific cases are listed below.

---

### F.4 Capitalize only where needed

#### Running text

- 🟡 WARN F.4 — Common-noun expansions of abbreviations are capitalized inconsistently. Capitalized: `Text-Attributed Graphs (TAGs)` (l.87, l.242 `homogeneous Text-Attributed Graphs`), `Mean Reciprocal Rank, MRR` (l.87), `Mean Reciprocal Rank (MRR)` (l.244), `Generalized Cross-Validation (GCV)` (l.78, l.214), `Personalized PageRank (PPR)` (l.98), `Hard Principal Component Analysis (PCA)` (l.208), `polar Singular Value Decomposition (SVD)` (l.218), `Graph Convolutional Network` (l.246). Lowercase: `graph neural networks (GNNs)` (l.72), `personalized PageRank (PPR)` (l.78, l.382), `stochastic block model (SBM)` (l.160, l.164), `receiver operating characteristic area under the curve` (l.160, l.164), `mean squared error (MSE)` (l.198), `multilayer perceptron` (l.246). Fix: lowercase all of them (`text-attributed graphs`, `mean reciprocal rank`, `generalized cross-validation`, `personalized PageRank`, `principal component analysis`, `singular value decomposition`, `graph convolutional network`). Keep capitals only on PageRank and the names of people.
- 🟡 WARN F.4 — `Personalized PageRank (PPR)` (l.98) vs `personalized PageRank (PPR)` (l.78): the same term is spelled two ways and defined twice. Fix: lowercase it, and define it once (l.78).
- 🟡 WARN F.4 — `Entropic Gromov-Wasserstein` (l.353 caption, l.359, l.496): "entropic" is an adjective, not part of the name. Fix: `entropic Gromov-Wasserstein`.
- 🟡 WARN F.4 — `fits one orthogonal map $Q_{\mathrm{src}}$ on Source Graph A and applies it zero-shot to New-to-New links on a disjoint Target Graph B` (l.374). Fix: `source graph A`, `new-to-new links`, `target graph B`. Elsewhere the paper writes `new-to-new links` (l.220) and `new-to-existing links` (l.220, l.244, tab1 caption).
- 🟡 WARN F.4 — Table captions: `Cold-start New-to-Existing Mean Reciprocal Rank (MRR)` (tab2_heterophilic.tex) and `Zero-shot cross-graph transfer on New-to-New links` (tab3_cross_graph.tex). Fix: `new-to-existing MRR` and `new-to-new links`. MRR is already defined in the text, so the tab2 caption can drop the expansion.
- 🟡 WARN F.4 — `For symmetric Bilevel SIGReg + $P^\star(Z)$` (l.490) vs `symmetric bilevel SIGReg + $P^\star(Z)$` (l.228) and `symmetric neural bilevel` (l.366). Fix: lowercase `bilevel` at l.490. The table row label `Bilevel + $P^\star$ (fused)` is cell-initial and fine.
- 🟡 WARN F.4 — Section title `\subsection{Capacity Versus View Control}` capitalizes the preposition, while the other titles lowercase theirs: `The Gate across Structural Scores`, `Choosing a Text Encoder without Labels`, and the theorem title `Good-View vs.\ Bad-View Nuisance`. Fix: `Capacity versus View Control`.
- 🟡 WARN F.4 — A capital after a colon following a bold run-in label: `\textbf{Identity-predictor collapse:} Solving`, `\textbf{Signed recovery via $P_S$:} The predictor-equipped objective`, `\textbf{Rotational equivariance:} Under` (Theorem 3, l.139–153). The algorithm does the same: `\textbf{Stage 1 (topology-only encoder):} Compute`, `\textbf{Stage 2 (GCV-Ridge-Polar map):} Compute`, `\textbf{Stage 3 (calibration):} Estimate`, `\textbf{Cold-start inference ($v \in V_{\mathrm{test}}$):} Compute` (l.228–231). Fix: end each label with a period (`Identity-predictor collapse.`), as the `\paragraph` titles and `\textbf{Part (a).}` do, so the capital that follows is a sentence start. Otherwise lowercase the next word.
- 🔵 INFO F.4 — A capital after the panel or list labels `(a)`, `(b)`, `(c)` in all four figure captions (e.g., `(a) A topology-only structural encoder`, `(b) The weight as a function of degree`, `(a) Zero violations`, `(a) Cold-start MRR`, `(a) On WikiCS`) and in Theorem 2 (`\textbf{(a)} Under`, `\textbf{(b)} Consider`). Each label starts a full sentence and the usage is consistent. Read strictly, the guide asks for lowercase after a list label. Optional.
- 🟢 PASS F.4 — Every `: ` followed by a capital in the running text is a proper noun or a title: `: Cora (2,708 nodes`, `: Wisconsin (homophily 0.196)`, `: RoBERTa \citep`, `Topology: Degree-Adaptive`, `Structure: Degree-Adaptive`, `Helps: Degree Breakdown`. Lowercase after colons is respected elsewhere (e.g., `Left: MRR when`, `Right: gate minus`, `$^{*}$: the 95\%`, `Candidates: 500 random`). The paper has no em dashes.
- 🟢 PASS F.4 — Named concepts and methods keep their capitals correctly: Platonic Representation Hypothesis, Joint-Embedding Predictive Architectures, Epps-Pulley, Davis-Kahan, Ky Fan, Eckart-Young, Kullback--Leibler, Stiefel, Procrustes, and the method and baseline names (Sup-MLP-Link, BadView-SSL, EmbGCN, GoodView).

#### Table headers and row labels (every cell checked)

- 🔵 INFO F.4 — All 15 tables put header and row-label cells in sentence case: the first word is capitalized and the rest are lowercase. Examples: `Dataset`, `Structure`, `Text encoder`, `Text cosine`, `Fixed $w$`, `Gate`, `Degree only`, `Full-ranking MRR`, `Per-degree logistic`, `Exact-degree` / `coverage`, `Modes, link score`, `Architecture and view`, `Alignment method (structure only)`, `Fused (fixed $w$)`, `Dataset (hom.)`, `Score`, `Popularity`, `Method`, `Random`, `Matched`, `Exact`, `Full`, `Alone`, `Raw`, `Centered`, `Nodes / observed edges`, `Params, SIGReg-JEPA`, `Two-tower (best setting)`. The phase 2 script counted these first-word capitals as violations. This review reads the guide as banning Title Case inside headers, which none of these cells use, so this is not a FAIL. If the author reads the guide literally (no capital at all in headers), every one of these cells would need lowercasing, consistently across all tables.
- 🟡 WARN F.4 — A capital in the middle of a header cell: `Source to Target` (tab3_cross_graph.tex). Fix: `Source to target`, matching the row labels `Cora to CiteSeer`.
- 🟡 WARN F.4 — One row label is lowercase where every other row label is capitalized: `\textit{share of edges}` (tab8_degree_breakdown.tex, four rows), next to `Text`, `Structure`, `Fused`. Fix: `\textit{Share of edges}`, or lowercase all row labels in that table.
- 🟢 PASS F.4 — Sub-column labels that start with an operator are consistently lowercase: `+ prior`, `+ fixed $w$`, `+ gate`, `+ gate$_{\text{wide}}$`, `Gate $-$ fixed $w$`, `Gate $-$ (full ranking)`.

---

### F.5 Paragraph titles

All 19 `\paragraph{}` titles were checked: `Regularized Spectral-PPR oracle.`, `Uniform-marginal neural SIGReg-JEPA.`, `Symmetric bilevel predictor for heterophily.`, `Is the degree gate needed?`, `Where the gate's gain comes from.`, `Comparison with DEAL.`, `Comparison with LEAP.`, `Chronological arrival on ogbn-arxiv.`, `Training cost.`, `Inductive cold-start link prediction.`, `Structural embeddings and text-attributed graphs.`, `Graph self-supervised learning.`, `JEPAs and Platonic alignment.`, `Limitations.`, `Splits and text encoders.`, `Structural JEPA training.`, `GCV-Ridge-Polar alignment and fusion calibration.`, `View controls and unpaired alignment.`, `LEAP port.`

- 🟢 PASS F.5 — All 19 titles use sentence case: only the first word is capitalized, plus proper nouns and acronyms (SIGReg-JEPA, DEAL, LEAP, JEPAs, Platonic, GCV-Ridge-Polar). All end with a period, except `Is the degree gate needed?`, where the question mark is appropriate. All use the same `\paragraph` command.
- 🟢 PASS F.5 — The bold run-in labels in the proofs are consistent with each other and with their theorems: `\textbf{Part (a).}` and `\textbf{Part (b).}` follow Theorem 2's (a)/(b); `\textbf{Part 1.}`, `\textbf{Part 2.}` and `\textbf{Part 3.}` follow Theorem 3's numbered items.
- 🟡 WARN F.5 — Theorem 3's item labels use a different style from the rest of the paper: a colon instead of a period (`\textbf{Identity-predictor collapse:}`, `\textbf{Signed recovery via $P_S$:}`, `\textbf{Rotational equivariance:}`). The algorithm's `\textbf{Stage 1 (topology-only encoder):}` labels do the same. Fix: use periods, as noted under F.4. The labels are already in sentence case.
- 🔵 INFO F.5 — `\paragraph` uses the ICML default. The guide suggests `\renewcommand{\paragraph}[1]{\vspace{1.25mm}\noindent\textbf{#1}}` if the venue style allows it (the same as phase 2).
- 🔵 INFO F.5 — Some subsections mix untitled and titled paragraphs. §"The Gate across Structural Scores" opens with two untitled paragraphs and then has titled ones. "Conclusion and Discussion" has two untitled paragraphs, then `Limitations.`, then an untitled one. This is acceptable, but consider titling the opening paragraphs (e.g., `Two-tower baseline.`) or moving `Limitations.` to the end.

---

### F.6 Precision of results

- 🟢 PASS F.6 — MRR, Hits@10, ROC-AUC and correlations use three decimals throughout the text and tables. Percentages of edges, retention and coverage are integers, except where noted below. The value `0.0005` (l.500) is a loss weight, not a result.
- 🟡 WARN F.6 — The same retention figure is given at two precisions: `one orthogonal map transfers zero-shot across disjoint graphs with up to 98.7\% retention` (l.91), while Table 3 reports `99\%` for that pair and l.374 says `keeps 76\% to 99\% of the MRR`. Fix: `up to 99\%` in l.91.
- 🟡 WARN F.6 — Relative gains are quoted to more precision than their three-decimal inputs support:
  - `raises structure-only MRR by 44.3\% over unwhitened Procrustes (0.167 to 0.241)` (l.368). Inputs of 0.167 and 0.241 allow anything from 43.6% to 45.0%. Fix: `44\%`. See also the value mismatch below.
  - `(0.261 to 0.402 on LLM2Vec, 54.0\% relative)` (l.511). The inputs allow 53.5% to 54.5%. Fix: `54\%`.
  - `SIGReg-JEPA outperforms anonymous BadView-SSL by 2.9 to 13.1$\times$` (l.342). The upper end is 0.353/0.027, and a two-digit denominator allows 12.8 to 13.3. Fix: `about 3 to 13$\times$`.
- 🟡 WARN F.6 — Many MRR differences quoted in the text are 0.001 away from the difference of the rounded table entries. They were probably computed before rounding, but a reader checking against the tables will see a mismatch:
  - `Fused SIGReg-JEPA stays ahead on Cora and CiteSeer by 0.005 to 0.014 MRR` (l.272). Table 6 gives Cora 0.397 − 0.384 = 0.013 as the largest. The same `0.014` appears in the Fig. 4 caption (`comes within 0.014 MRR`), the Table 6 caption, Related Work (`it comes within 0.014 MRR`) and Limitations (`comes within 0.014 MRR of fused SIGReg-JEPA`).
  - `on CiteSeer with SIGReg-JEPA (by 0.013 to 0.031 MRR` (l.286): Table 12 gives 0.483 − 0.471 = 0.012.
  - `loses on the two densest graphs, WikiCS and BookHis (by 0.016 to 0.046)` (l.286): Table 12 gives 0.495 − 0.450 = 0.045.
  - `ties in 4 and loses in 4, by 0.015 to 0.047` (l.292): Table 14 gives BookHis matched 0.462 − 0.476 = −0.014.
  - `$+0.058$ random` (l.296): Table 15 gives 0.658 − 0.601 = 0.057.
  - `Raw target text cosine beats $Q_{\mathrm{src}}$ on all six pairs (by 0.049 to 0.107 MRR)` (l.374): Table 3 gives 0.470 − 0.364 = 0.106. In the same paragraph, `(by 0.031 to 0.053` gives 0.470 − 0.440 = 0.030, and `below them by 0.038 from WikiCS to Cora` gives 0.298 − 0.337 = −0.039.
  - `by 0.006 to 0.057 MRR` (l.87, l.276): the minimum computed from Table 10 is 0.007 (e.g., 0.518 − 0.511). Table 13 shows +0.006, so this one is supported by Table 13.

  Fix: quote differences computed from the rounded table values, or state once (e.g., in Appendix B) that differences are computed before rounding.
- 🟡 WARN F.6 — A value in the text does not match the table: `(0.167 to 0.241)` (l.368) vs Table 5 `Unwhitened Stiefel & 0.240 & 0.184 & 0.242 & 0.169`. If the baseline is the same, the text should read 0.169, and the relative gain becomes about 43%, not 44.3%. Check whether "unwhitened Procrustes" at l.368 is a different run from Table 5's "Unwhitened Stiefel".
- 🟡 WARN F.6 — A value in the text does not match the table: `(for example, 0.139 to 0.225 MRR for WikiCS edges with $d_u$ from 8 to 15)` (l.322), while l.316 says `0.133 versus 0.245` and Table 8 shows `0.133` for that bucket. Fix: use 0.133, or say that this was a separate run.
- 🟡 WARN F.6 — The same entry differs across tables that claim identical splits and candidates: fused Spectral-PPR on CiteSeer SBERT with random negatives is `0.478` in Table 12 (`CiteSeer & 0.438 & 0.471 & 0.458 & \textbf{0.504} & 0.483 & 0.478`), `0.482` in Table 14, and `0.483` in Tables 1, 6 and 10. With matched negatives it is `0.665` in Table 12 and `0.667` in Tables 10 and 14. Fix: reconcile the values or note the run difference. This also affects `Spectral-PPR ties it on CiteSeer` (l.286).
- 🟡 WARN F.6 — Table 7 (tab7_cost.tex) reports one decimal of a second on timings in the hundreds and thousands of seconds with large stds: `1684.0 $\pm$ 441.7`, `986.9 $\pm$ 19.7`, `494.4 $\pm$ 77.5`, `125.4 $\pm$ 37.8`. Fix: use integers for values of 100 s or more (e.g., `1{,}684 $\pm$ 442`), as the text already does (`125\,s`, `1{,}684\,s`).
- 🟡 WARN F.6 — Mixed precision for differences in adjacent sentences: `(by 0.10 to 0.33 MRR, 95\% query bootstrap intervals)` and `(by 0.04 to 0.28)` (l.290) use two decimals, while the next clause `(by 0.011 to 0.086)` and the rest of the paper use three. `by up to 0.11 MRR on WikiCS` (l.316) and `by up to 0.004` are similar. Fix: use three decimals for MRR differences throughout, or reserve two decimals deliberately for coarse ranges.
- 🔵 INFO F.6 — Training times in the text keep one decimal below about 15 s (`13.0\,s`, `6.1\,s`, `8.4\,s and 12.0\,s`) and integers above (`26\,s and 91\,s`, `125\,s`, `297\,s`). Within one sentence this reads as mixed: `On PubMed and BookHis the tower takes 34\,s and 129\,s, against 8.4\,s and 12.0\,s for Spectral-PPR and 26\,s and 91\,s for SIGReg-JEPA`. Acceptable as two significant figures, but `12\,s` and `13\,s` would be more uniform.
- 🔵 INFO F.6 — `trains 4 to 20 times faster` (abstract, l.87). For WikiCS, 125.4 / 6.1 = 20.6, which rounds to 21. This is fine as an approximate range, and "about 20 times" at l.304 is consistent.
- 🔵 INFO F.6 — In Table 8, the share row for WikiCS mixes `0.3\%`, `0.8\%` with `2\%`, `4\%`, `7\%`, `86\%`. Acceptable, because the decimals are only used below 1%.
- 🔵 INFO F.6 — Homophily appears as `homophily 0.196`, `Cornell (0.131)`, `Texas (0.108)`, `Amazon-ratings (24,492 nodes, 0.380)` in the text (l.242) and as `Wisconsin (0.20)`, `Amazon (0.38)` in Table 2. This is a different precision for table and text, which is acceptable.
- 🔵 INFO F.6 — Parameter counts mix significant figures: `11.64M` and `1.77M` beside `243K` in Table 7, and the text uses `11.6M`. Consider `11.6M` in the table.
- 🔵 INFO F.6 — The τ0 grid `\{0.1, 0.5, 1.5, 3.0, 8.0, 20.0\}` (l.493) gives trailing zeros to some values only. This is a hyperparameter list, so it is cosmetic: `\{0.1, 0.5, 1.5, 3, 8, 20\}`.
- 🔵 INFO F.6 (outside the rule, passed to the numbers reviewer) — `reproduces the full SIGReg-JEPA trainer (0.254 versus 0.255 MRR on Cora, 0.291 versus 0.299 on WikiCS)` (l.342). Tables 1, 6 and 8 give the full trainer's Cora and WikiCS SBERT structure-only MRR as 0.284–0.287 and 0.428–0.432. State which configuration the 0.255 and 0.299 come from.

---

### F.7 Numbers in math mode or not

- 🟢 PASS F.7 — Tables: every numeric cell is plain text. In Table 13, signs are written as plain `+0.040` and a math minus `$-$0.003`, which is consistent within the table. Captions use plain numbers.
- 🟢 PASS F.7 — Running text: results are almost all plain (about 230 plain decimals, per phase 2). Signed differences are consistently in math mode (`$-0.004$ to $+0.007$`, `$+0.058$ random`, `$-0.013$ to $+0.012$`, `$-0.019$ to $+0.014$`, `$+0.078$ to $+0.141$`), which is justified for the minus sign. Values inside equations (`$r = 0.926$`, `$k = 128$`, `$\alpha = 0.85$`, `$\rho = 1.0$`, `$\beta = \lambda_k = 0.135$`) are math by nature.
- 🟡 WARN F.7 — Bare unsigned results in math mode, while every other result in the text is plain: `CiteSeer ($0.991$), and WikiCS ($0.819$)` and `BookHis ($0.065$)` (l.334). Fix: `CiteSeer (0.991), and WikiCS (0.819)` and `BookHis (0.065)`. Keep `$r = 0.985$` as an equation, or write `r = 0.985` consistently. `PubMed ($-0.175$)` may stay in math for the minus sign.
- 🟡 WARN F.7 — The same hyperparameter is written both ways: `with SIGReg weight $0.05$ and half-domain` (l.490) vs `SIGReg weight 0.05 with 128 slices` (l.496) and `SIGReg weight (0.05)` (tab4 caption). Fix: `SIGReg weight 0.05` at l.490.
- 🔵 INFO F.7 — `(eigenvalue $1$ on $\sqrt{\pi_\nu}$` and `and $0$ on every nuisance-bearing direction` (l.454, proof). Math mode is acceptable inside a proof next to symbols. Optional.
- 🔵 INFO F.7 — Spacing inside math is inconsistent: `$k=128$`, `$k=256$`, `$k=64$` in captions (tab1, tab2, tab3) vs `$k = 128$` in the text. Cosmetic.

---

### C.4 Citation density

Citation commands per section (my count agrees with phase 2): Introduction 13 (~12 per 1k words), Theoretical Analysis 1 (~1 per 1k), Method 4, Empirical Studies 17 (~4 per 1k over 4.6k words), Related Work 30 (~48 per 1k), Conclusion 0, Appendix A 1, B 2, C 0. Heavy citation in Related Work is normal. The imbalances and gaps below are the real issues.

- 🟡 WARN C.4 — Duplicate citation lists. `GCN \citep{kipf2017gcn}, GraphSAGE \citep{hamilton2017graphsage}, SEAL \citep{zhang2018seal}, and BUDDY \citep{chamberlain2023buddy}` appears word for word in the Introduction (l.72) and in Related Work (l.379). `DGI \citep{velickovic2019dgi}, BGRL \citep{thakoor2022bgrl}, GraphMAE \citep{hou2022graphmae}, and MaskGAE \citep{li2023maskgae}` likewise appears in l.76 and l.385. Together these make the introduction cite-heavy in two spots. Fix: keep the full lists in Related Work and cite only one or two representatives in the Introduction, or the reverse.
- 🟡 WARN C.4 — "Theoretical Analysis" has one citation in about 840 words (`\citep{schonemann1966procrustes,davis1970rotation}`). The latent-position graphon model (`Let a finite latent world consist of $M$ relational states`) has no citation for graphons or latent-position models. The Davis-Kahan sin Θ result is cited, but the `stochastic block model (SBM)` (l.160, l.164) and `Personalized PageRank (PPR) random walks` (l.98) are not. Fix: add standard references (e.g., latent-space and graphon models, Holland et al. for the SBM, Page et al. or the already-included `gasteiger2019appnp` for PPR).
- 🟡 WARN C.4 — `Mutual-10NN alignment` (first use l.91, again at l.263, the Fig. 1 caption, l.334 and l.336) is never cited. The mutual k-nearest-neighbor alignment metric comes from the Platonic Representation Hypothesis paper. Fix: add `\citep{huh2024platonic}` at first use.
- 🟡 WARN C.4 — WebKB: `Wisconsin (homophily 0.196), Cornell (0.131), Texas (0.108), and Amazon-ratings ... plus Roman-empire ... \citep{platonov2023critical}` (l.242). The only citation is Platonov et al., who introduced Amazon-ratings and Roman-empire, not the WebKB graphs. Fix: cite the usual WebKB source (Pei et al., Geom-GCN, 2020) for Wisconsin, Cornell and Texas. The bib has no such entry.
- 🟡 WARN C.4 — `LeJEPA's Epps-Pulley SIGReg anti-collapse loss \citep{epps1983normality,balestriero2026prh}` (l.194) names LeJEPA, but no LeJEPA paper is in the bib. The cited `balestriero2026prh` is "Proving and Improving the Platonic Representation Hypothesis with JEPAs". Related Work (l.388) credits that paper with introducing SIGReg. Fix: cite the LeJEPA paper (Balestriero & LeCun, 2025) where SIGReg is introduced, or drop "LeJEPA's". The citation reviewer should check which is correct.
- 🟡 WARN C.4 — Standard methods named in Method, Experiments and Appendix B without a citation (none of these are in references.bib):
  - `FastText` (l.208 `anisotropic FastText averages`, l.368, l.394): Bojanowski et al., 2017.
  - `InfoNCE` (l.270 `loss (InfoNCE, or BCE with 3:1 random negatives)`): van den Oord et al., 2018.
  - `Sinkhorn-Procrustes` / Sinkhorn (l.359 `refining via unpaired Sinkhorn-Procrustes`): Cuturi, 2013 (and a Procrustes-Wasserstein source if one is used).
  - `variational graph autoencoder reconstruction loss` (l.500): Kipf & Welling, 2016.
  - `Adam with cosine learning-rate decay` (l.490, l.496): Kingma & Ba, 2015 (and Loshchilov & Hutter for cosine decay, optional).
  - `$k$-means++ landmarks` (l.496): Arthur & Vassilvitskii, 2007.
  - `Ky Fan variational principle` (l.429, l.471) and `By the Eckart-Young theorem` (l.458): classic results. A citation is optional but customary in proofs.
- 🔵 INFO C.4 — Optional citations for other uncited named items: `PageRank` (l.288, l.500), `batch normalization` (l.500), `PyTorch Geometric` (l.500), `OpenAI emb-3 (text-embedding-3-large)` (l.246, could take a footnote with a URL), and the original Cora, CiteSeer and PubMed sources (currently cited only through `wang2025generalization`).
- 🔵 INFO C.4 — The Introduction cites LEAP at l.87 but does not cite `ogbn-arxiv` there (it is cited later at l.296 with `hu2020ogb`). Optional: cite at first mention.
- 🟢 PASS C.4 — Cold-start baselines and closest prior work are cited at first use: DEAL (l.76), LEAP (l.87), Cold-Brew (l.246), WikiCS (l.242), ogbn-arxiv (l.296), Gromov-Wasserstein (l.359), GCV (l.214), regularized spectral clustering (l.191), Procrustes (l.106, l.208), and Platonic-Wiki-BERT (l.263). The Conclusion and Appendix C have no citations, which is appropriate for their content. BUDDY at l.396 was cited earlier.


## B10: Citations (C.1, C.5, C.6, C.7, C.8)

Scope: every `\cite*` command in `paper/main.tex` and `paper/tables/*.tex` (24 source lines; the table captions tab12_deal.tex and tab14_leap.tex included) and all 51 entries of `paper/references.bib`. The judgment is from the source; no PDF. The bibliography style is `icml2026.bst`, whose `format.title` applies `"t" change.case$`, so titles are printed in sentence case. That matters for C.6 below.

Counts: 🔴 FAIL 1 · 🟡 WARN 8 · 🟢 PASS 7 · 🔵 INFO 11

### C.1: Citations relevant and the most relevant

- 🔴 FAIL **[C.1]** Search: "using LeJEPA's Epps-Pulley SIGReg anti-collapse loss \citep{epps1983normality,balestriero2026prh}" (main.tex l.194). The sentence names LeJEPA but cites `balestriero2026prh` ("Proving and Improving the Platonic Representation Hypothesis with JEPAs"), a different paper. SIGReg was introduced in LeJEPA (Balestriero & LeCun, "LeJEPA: Provable and Scalable Self-Supervised Learning Without the Heuristics", arXiv:2511.08544, 2025), and LeJEPA is not in references.bib. **Fix:** add a LeJEPA entry and cite it here, e.g., `\citep{epps1983normality,balestriero2025lejepa}`. Keep `balestriero2026prh` only if that paper's own use of SIGReg is what you mean.
- 🟡 WARN **[C.1]** Search: "proved this for whitened good-view JEPAs, introduced Epps-Pulley SIGReg" (main.tex l.388). This credits `balestriero2026prh` with introducing SIGReg, but the primary source is LeJEPA (see the FAIL above). **Fix:** "...proved this for whitened good-view JEPAs using the SIGReg loss of LeJEPA \citep{balestriero2025lejepa}...", or check the PRH paper and keep the claim only if it really introduced the Epps-Pulley variant.
- 🟡 WARN **[C.1]** Search: "Recent theory for Joint-Embedding Predictive Architectures (JEPAs) \citep{lecun2022path,assran2023ijepa,balestriero2026prh} shows that whitened JEPAs" (main.tex l.76). One citation group supports "recent theory ... shows that whitened JEPAs ... converge", but `lecun2022path` (position paper) and `assran2023ijepa` (I-JEPA) introduce JEPAs and contain no such theory. **Fix:** "Joint-Embedding Predictive Architectures (JEPAs) \citep{lecun2022path,assran2023ijepa}. Recent theory \citep{balestriero2026prh} shows that..." (or `\citet{balestriero2026prh} show that`).
- 🟡 WARN **[C.1]** Search: "and knowledge organization \citep{wang2025generalization}" (main.tex l.72). `wang2025generalization` is about LLM inference over text-attributed graphs. It is not a source for the uses of link prediction (citation discovery, recommendation, knowledge organization). **Fix:** cite a primary or survey source for the uses of link prediction, e.g., Liben-Nowell & Kleinberg 2007, "The Link-Prediction Problem for Social Networks", plus a recommender example such as `ying2018pinsage`, which is already in the bib. Alternatively, drop the citation.
- 🟡 WARN **[C.1]** Search: "generate positive views by corrupting the same node or subgraph twice" (main.tex l.385). The same "bad views (two corruptions of one observation), as in graph self-supervised methods such as DGI" appears at l.76. The description fits BGRL, but DGI contrasts a node patch with a graph summary and uses corruption only for negatives, and GraphMAE reconstructs one masked input rather than pairing two corruptions. The most relevant primary sources for two-augmentation graph contrast are missing: GRACE (Zhu et al., 2020, "Deep Graph Contrastive Representation Learning") and GraphCL (You et al., NeurIPS 2020). **Fix:** add GRACE/GraphCL and reword so that the statement covers each cited method, e.g., "...corrupt or mask a single node or subgraph to form views (DGI, BGRL, GRACE, GraphCL, GraphMAE, MaskGAE)".
- 🟡 WARN **[C.1]** Search: "plus Roman-empire (22,662 nodes, 0.047) as a negative control \citep{platonov2023critical}" (main.tex l.242). Placed at the end, `platonov2023critical` reads as the source of all five heterophilic datasets, but it introduced only Amazon-ratings and Roman-empire. Wisconsin/Cornell/Texas (WebKB) are usually cited to Pei et al., ICLR 2020 (Geom-GCN). In the same paragraph WikiCS gets its primary source, while Cora, CiteSeer, PubMed and BookHis get only the release of `wang2025generalization`, which is inconsistent. **Fix:** cite Pei et al. 2020 after "Texas (0.108)", move `\citep{platonov2023critical}` to after "Roman-empire", and consider primary sources for Cora/CiteSeer/PubMed (e.g., Sen et al., 2008) and BookHis (Yan et al., NeurIPS 2023, CS-TAG).
- 🔵 INFO **[C.1]** Search: "and refining via unpaired Sinkhorn-Procrustes" (main.tex l.359). Sinkhorn is used without Cuturi (NeurIPS 2013). It is optional, but it is the standard primary source.
- 🔵 INFO **[C.1]** Search: "OpenAI emb-3 (text-embedding-3-large)" (main.tex l.246). This is the only encoder with no source. There is no paper, so consider a footnote with the model documentation URL.
- 🔵 INFO **[C.1]** `yu2015daviskahan` is in references.bib but never cited. BibTeX drops it from the reference list, so there is no harm, but delete it or cite it if the bound at l.106 or l.433 uses the Yu–Wang–Samworth variant. (The two-sided gap $\lambda_k^{(S)}-\lambda_{k+1}^{(T)}$ used there matches the original Davis–Kahan form, so `davis1970rotation` is the right citation as written.)
- 🔵 INFO **[C.1]** Claims attributed to the 2026 Balestriero & LeCun preprints can only be checked against those papers: "This is consistent with the $O(r)$ anchor requirement in \citet{balestriero2026prh}" (l.359) and "Trained to match short Wikipedia sentences against visual photographs" (l.263, `balestriero2026platonicreasoning`). Phase 5 should confirm them.
- 🟢 PASS **[C.1]** All other citations support the sentence they sit in and are the primary sources: GCN/GraphSAGE/SEAL/BUDDY (l.72, l.379), DEAL (l.76, l.286, l.379, tab12), Platonic Representation Hypothesis `huh2024platonic` (l.76, l.388), LEAP (l.87, l.290, l.379, l.500, tab14), Procrustes + Davis–Kahan (l.106, l.208, l.433), regularized spectral clustering `qin2013regularized` (l.191, the exact $(D+\tau I)^{-1/2}A(D+\tau I)^{-1/2}$ form), Epps–Pulley (l.194), GCV `golub1979gcv` (l.214), WikiCS (l.242), RoBERTa/SBERT/LLM2Vec/Platonic-Wiki-BERT (l.246), GraphSAGE-ColdStart and Cold-Brew (l.246, l.379), ogbn-arxiv `hu2020ogb` (l.296), entropic GW `peyre2016gromov` (l.359), H2GCN, DropoutNet, PinSage, DSSM/sampling-bias two-tower and the negative-sampling pitfall `li2023evaluating` (l.379), DeepWalk/LINE/node2vec, Laplacian eigenmaps, APPNP, GIANT, GLEM, TAPE, OFA (l.382), Graph-JEPA (hyperbola target), SimCLR, BYOL/Barlow Twins/VICReg, spectral contrastive loss (l.385), and the TAG release `wang2025generalization` (l.242, l.487).

### C.5: \citet vs \citep

- 🟢 PASS **[C.5]** I applied the removal test to every citation command. Each `\citet` is a sentence component: "from \citet{wang2025generalization}" (l.242), "release of \citet{wang2025generalization}" (l.487), "requirement in \citet{balestriero2026prh}" (l.359), "nuisance lens of \citet{balestriero2026prh}" (l.385), "\citet{huh2024platonic} conjectured" and "\citet{balestriero2026prh} proved" (l.388), "The $\sin\Theta$ theorem of \citet{davis1970rotation}" (l.433). Every `\citep` follows a method or dataset name or ends a clause, and the sentence stays grammatical without it.
- 🔵 INFO **[C.5]** Phase 2's WARN on "t-Embedding Predictive Architectures (JEPAs)" is a false positive. The subject of "shows" is "Recent theory", so `\citep` is correct there (the issue at that spot is C.1, above).
- 🔵 INFO **[C.5]** Search: "(Cold-Brew style structural imputation, \citealp{zheng2022coldbrew})" (l.246). `\citealp` inside the author's own parentheses is the correct natbib form, and it avoids nested parentheses.

### C.6: Bib format

- 🟢 PASS **[C.6]** None of the 51 entries has pages, volume, number, publisher, editor, address, month, doi, url, eprint or archivePrefix fields. Every entry has only title/author/booktitle-or-journal/year.
- 🟢 PASS **[C.6]** Conference names are short abbreviations in every @inproceedings except one (below): ICML, CVPR, ICLR, NeurIPS, KDD, EMNLP, COLM, WWW, CIKM, RecSys, IJCAI. All conference papers use @inproceedings.
- 🟢 PASS **[C.6]** All five arXiv entries are @article with `journal = {arXiv preprint arXiv:XXXX.XXXXX}`: `balestriero2026prh`, `balestriero2026platonicreasoning`, `liu2019roberta`, `mernyei2020wikics`, `samy2025leap`.
- 🟡 WARN **[C.6]** Search: "booktitle = {NeurIPS Datasets and Benchmarks Track}" (`li2023evaluating`). This is the only long venue name. **Fix:** `booktitle = {NeurIPS}`.
- 🟡 WARN **[C.6]** Search: "journal = {arXiv preprint arXiv:2503.03331}" (`samy2025leap`). Check whether LEAP has a published version (the arXiv listing may name a venue, e.g., a 2024/2025 conference proceedings). If it does, switch to @inproceedings with that venue. Phase 5 should confirm.
- 🟡 WARN **[C.6]** icml2026.bst sentence-cases titles, so unbraced proper nouns will print in lowercase. Search: "Proving and Improving the Platonic Representation" (prints "platonic"), "Position: The Platonic Representation Hypothesis" (prints "The platonic representation hypothesis"), "Orthogonal Procrustes Problem" (prints "procrustes"), "Gromov-Wasserstein Averaging" (prints "Gromov-wasserstein"), "Cold Brew: Distilling" (prints "Cold brew"), "using Siamese {BERT}-Networks" (prints "siamese"), "Barlow Twins:" (prints "Barlow twins"), "Open Graph Benchmark:" (prints "Open graph benchmark"). **Fix:** brace them: `{Platonic}`, `{Procrustes}`, `{Gromov-Wasserstein}`, `{Cold Brew}`, `{Siamese}`, `{Barlow Twins}`, `{Open Graph Benchmark}`.
- 🔵 INFO **[C.6]** `mernyei2020wikics` (arXiv:2007.02901) appeared only at an ICML 2020 workshop (GRL+), and `liu2019roberta` has no peer-reviewed version, so keeping arXiv is correct for both.
- 🔵 INFO **[C.6]** Search: "journal = {OpenReview Preprint}" (`lecun2022path`). The position paper has no arXiv or published version, so this is acceptable. Use `@misc` with `howpublished = {OpenReview}` if you prefer.
- 🔵 INFO **[C.6]** Key names do not match the entries: `skenderi2024graphjepa` has `year = {2025}` (TMLR), and `gasteiger2019appnp` lists "Klicpera" (the correct name at publication). Neither affects the output.
- 🔵 INFO **[C.6]** Phase 2's six "eprint/archivePrefix fields" WARNs (`balestriero2026prh`, `balestriero2026platonicreasoning`, `lecun2022path`, `liu2019roberta`, `mernyei2020wikics`, `samy2025leap`) are false positives. No entry has those fields, and all already use `journal = {arXiv preprint ...}` (or OpenReview).
- 🔵 INFO **[C.6]** The 20 entries under the "D9: entries below were written from memory by an AI assistant" banner (`% D9 VERIFY`) need online verification (C.2, Phase 5). Their format already follows C.6, apart from `li2023evaluating` above.

### C.7: No duplicate references

- 🟢 PASS **[C.7]** There are 51 distinct keys and 51 distinct titles. No paper appears under two keys. Close pairs are different papers: `davis1970rotation` vs `yu2015daviskahan`, `balestriero2026prh` vs `balestriero2026platonicreasoning`, `zhang2018seal` vs `chamberlain2023buddy`, `li2023maskgae` vs `li2023evaluating`. Every cited key exists in the bib.

### C.8: Space between citation and text

- 🟢 PASS **[C.8]** All citation commands in main.tex and the tables are preceded by a space (or "(" for `\citealp`). None is attached to the previous word, none uses `~\cite`, and none is directly followed by a letter or digit.


## B11: Citation order and color, appendix references, appendix text, project files

Reviewer scope: C.9, C.10, AP.4, AP.5, P.4. Source read: `paper/main.tex` (all 513 lines), all 15 `paper/tables/*.tex`, `paper/references.bib`, `paper/icml2026.sty` (hyperref block), the file listing of `paper/`, `paper/figs/` and `paper/tables/`. There is no PDF, so everything below is judged from source.

Totals: 🔴 2 · 🟡 7 · 🟢 7 · 🔵 6

---

### C.9 Multiple citations in one command are in time order

All 68 `\cite*` commands were extracted from `main.tex` and `tables/*.tex`, none spanning a line. 7 have more than one key, and each was checked against the `year` field in `references.bib`:

| Line | Command | Years |
|---|---|---|
| 76 | `\citep{lecun2022path,assran2023ijepa,balestriero2026prh}` | 2022, 2023, 2026 |
| 106 | `\citep{schonemann1966procrustes,davis1970rotation}` | 1966, 1970 |
| 194 | `\citep{epps1983normality,balestriero2026prh}` | 1983, 2026 |
| 379 | `\citep{huang2013dssm,yi2019sampling}` | 2013, 2019 |
| 382 | `\citep{perozzi2014deepwalk,tang2015line,grover2016node2vec}` | 2014, 2015, 2016 |
| 382 | `\citep{chien2022giant,zhao2023glem}` | 2022, 2023 |
| 385 | `\citep{grill2020byol,zbontar2021barlow,bardes2022vicreg}` | 2020, 2021, 2022 |

- 🟢 PASS C.9 — All 7 multi-key citations are in ascending year order, with no same-year ties to break. This agrees with Phase 2.
- 🔵 INFO C.9 — Lists of methods written as separate `\citep` commands, such as "GCN \citep{kipf2017gcn}, GraphSAGE \citep{hamilton2017graphsage}, SEAL \citep{zhang2018seal}, and BUDDY \citep{chamberlain2023buddy}" (lines 72 and 379) and "DGI ... BGRL ... GraphMAE ... MaskGAE" (lines 76 and 385), are in time order too. No action needed.

### C.10 Citations use a soft color

- 🟡 WARN C.10 — The color in the preamble is overridden, so it never takes effect. Lines 14–16 set `\definecolor{citecolor}{HTML}{0071BC}` and `\usepackage[...,citecolor=citecolor,linkcolor=linkcolor,urlcolor=citecolor,...]{hyperref}`, and then line 18 loads `\usepackage[preprint]{icml2026}`. At load time, `icml2026.sty` (lines 184–197) runs `\hypersetup{ ... linkcolor=mydarkblue, citecolor=mydarkblue, filecolor=mydarkblue, urlcolor=mydarkblue }` with `\definecolor{mydarkblue}{rgb}{0,0.08,0.45}` (about #001473). The compiled PDF will therefore show ICML's dark navy for citations, links and URLs, not the intended #0071BC. Dark navy is not one of the colors the rule forbids (red, pink, light green), so this is not a violation, but it is close to black and makes citations hard to tell from text. Phase 2's "🟢 PASS Citation color #0071BC" only read the preamble and is wrong about the color that renders. **Fix:** add `\hypersetup{citecolor=citecolor,linkcolor=linkcolor,urlcolor=citecolor}` after `\usepackage[preprint]{icml2026}`, then check the color in the Overleaf PDF.
- 🟢 PASS C.10 — The intended color #0071BC is the soft blue the guide recommends, and the style file's fallback is not red, pink or green.

### AP.4 Main-text references to the appendix exist, and shared numbers agree

#### References resolve
- 🟢 PASS AP.4 — All 37 `\label`s exist and every `\ref` resolves. The appendix targets used from the main text are: "Appendix~\ref{app:proofs} contains full proofs of all three" (line 100), "Table~\ref{tab:alignment_ablation} in Appendix~\ref{app:ablation}" (line 208), "an empirical finding (Appendix~\ref{app:ablation})" (line 220), "Appendix~\ref{app:details} lists all training and alignment settings" (line 244), "Appendix~\ref{app:ablation} compares the alignment step" (line 257) and "we train its connector (Appendix~\ref{app:leap})" (line 290). Each target section has the content the sentence promises, with the exceptions listed below.
- 🔵 INFO AP.4 — `\label{app:leap}` sits after `\paragraph{LEAP port.}`. Paragraphs are unnumbered, so `\ref{app:leap}` prints the section number ("Appendix B"), and the hyperlink probably goes to the start of Appendix B rather than to the LEAP paragraph. This is acceptable. If a direct link matters, make "LEAP port" a `\subsection`, or put `\phantomsection` before the label.
- 🔵 INFO AP.4 — "Complete Proofs of Theorems 1, 2, and 3" (line 414) hard-codes the theorem numbers. They are correct now (`thm:align`, `thm:coldstart` and `thm:heterophily` are the only `theorem` environments), but they break if a theorem is added. You could use `Theorems~\ref{thm:align}--\ref{thm:heterophily}` instead.
- 🔵 INFO AP.4 — Line 366, "the current pipeline improves over the earlier one by 19\% to 34\% (0.263, 0.198, and 0.255; Table~\ref{tab:alignment_ablation})", points to a table in the appendix without saying so. Line 208 does say "in Appendix~\ref{app:ablation}". Adding "in Appendix~\ref{app:ablation}" here would help readers.

#### Main text and appendix disagree
- 🔴 FAIL AP.4 — **Amazon-ratings baseline number.** The main text says "zero-toggle GCV-Ridge-Polar raises structure-only MRR by 44.3\% over unwhitened Procrustes (0.167 to 0.241)" (line 368). The appendix table `tables/tab5_v2_ablation.tex` gives the same baseline as "Unwhitened Stiefel & 0.240 & 0.184 & 0.242 & 0.169", so Amazon is **0.169**, and 0.241/0.169 is a 42.6% gain, not 44.3%. **Fix:** check which run is current. Then either change line 368 to "by 42.6\% ... (0.169 to 0.241)" or correct the table, and say which earlier run 0.167 came from if the two numbers really differ.
- 🔴 FAIL AP.4 — **Split description is out of date after the arXiv experiment.** The appendix says "All experiments use strict zero-leakage 70\% / 15\% / 15\% node splits across 3 random seeds (5 seeds on WebKB)" (Appendix B, "Splits and text encoders"). The main text and `tab15_chrono_arxiv.tex` add a chronological ogbn-arxiv split: "we keep papers up to 2017 as the observed graph, tune on 2018 papers and test on papers from 2019 on". It is not a 70/15/15 random split, and its text is "SBERT on title and abstract", not from the `Graph-COM/Text-Attributed-Graphs` release. **Fix:** change it to "All random-split experiments use ...", and add one sentence on the arXiv split (years, 3 seeds, SBERT on title and abstract).
- 🟡 WARN AP.4 — **"lists all training and alignment settings" promises more than Appendix B contains.** Line 244 says "Appendix~\ref{app:details} lists all training and alignment settings". Appendix B covers PGJ's SIGReg-JEPA, the bilevel predictor, GCV-Ridge-Polar, the τ0 grid, BadView-SSL, the factorial control, unpaired GW and LEAP. It has no settings for:
  - the two-tower baseline. The main text gives only "loss (InfoNCE, or BCE with 3:1 random negatives), width, learning rate and stopping epoch", and "Searching the tower's 8 settings" (line 304) and `tab7_cost.tex` ("the search trains all 8") never list the 8;
  - DEAL. `tab12_deal.tex` gives "learning rate, training length (100 to 800 epochs) and mixing weight", and `tab7_cost.tex` says "its search covers 8 settings", but the grid is not given anywhere;
  - Sup-MLP-Link (width, learning rate, epochs), GraphSAGE-ColdStart and Text-kNN-Struct;
  - the structural dimension k. The main text uses "$k = 128$" (line 182, `tab1_main.tex`), `tab2_heterophilic.tex` uses "$k=256$ on Amazon-ratings", line 366 has "half of the top 32 adjacency eigenvalues" and line 374 has "a 64-dimensional text subspace" and "top 64 principal directions", but Appendix B never states k per experiment;
  - SIGReg-JEPA on arXiv. The main text reports "SIGReg-JEPA takes 297\,s there ... 11.6M parameters", but no epochs are given;
  - how degree-matched negatives are sampled and how ties are broken.

  **Fix:** either change line 244 to "lists \method's training and alignment settings", or add a "Baselines" paragraph to Appendix B with the two-tower, DEAL, Sup-MLP and GraphSAGE grids and a per-experiment k.
- 🟡 WARN AP.4 — **The τ0 grid in the appendix is missing the extended grid.** Appendix B gives "$\tau_0 \in \{0.1, 0.5, 1.5, 3.0, 8.0, 20.0\}$ is selected strictly on validation cold-start MRR". The main text and tables also use a grid up to 500: "extending the grid to 500 gives 4 wins" (line 292, LEAP), "so here we widen the grid to 500; validation then chooses $\tau_0 = 50$" (line 296, arXiv), "\method's gate uses $\tau_0 \in [0.1, 500]$" (`tab15_chrono_arxiv.tex`) and "gate$_{\text{wide}}$ extends that grid to 500" (`tab14_leap.tex`). **Fix:** list the extended grid's values in Appendix B and say where it is used (LEAP gate$_{\text{wide}}$ and the arXiv PGJ gate).
- 🟡 WARN AP.4 — **SIGReg-JEPA training length on BookHis.** Appendix B says "100 epochs on 41.6k-node BookHis", which is fewer than "120 epochs on Cora, CiteSeer, and WikiCS". The main text says "26\,s and 91\,s for SIGReg-JEPA, which trains longer there" (line 304, PubMed and BookHis), `tab7_cost.tex` says "SIGReg-JEPA trains longer on PubMed and BookHis", and line 304 also says "SIGReg-JEPA uses a capped number of PPR-walk steps". The appendix never defines an epoch or the step cap, so a reader sees BookHis getting fewer epochs yet "training longer". **Fix:** in Appendix B, give steps per epoch, or the step cap, per graph, so that "longer" can be checked.
- 🟡 WARN AP.4 — **Theorem names differ between the main text and the appendix proofs.**
  - "\begin{theorem}[Graph Platonic Alignment and Kernel-Mismatch Bound]" vs. "Proof of Theorem~\ref{thm:align} (Graph Platonic Alignment)"
  - "\begin{theorem}[Cold-Start Link Error and Good-View vs.\ Bad-View Nuisance]" vs. "Proof of Theorem~\ref{thm:coldstart} (Cold-Start Link Error and Nuisance Leakage)"
  - "\begin{theorem}[Learned Linear Predictor Recovers the Signed Spectrum]" vs. "Proof of Theorem~\ref{thm:heterophily} (Learned Linear Predictor \texorpdfstring{$P_S$}{P\_S})"

  **Fix:** use each theorem's exact name in its proof title, or drop the parenthetical names.

#### Numbers checked and consistent
- 🟢 PASS AP.4 — Hyperparameters stated in both the main text and the appendix agree:
  - α = 0.85 and maximum walk length 8;
  - M random directions = 128 slices;
  - the Epps–Pulley integral on [−5, 5] = 17 knots, or 9 half-domain knots;
  - λ·L/B in the bilevel predictor = SIGReg weight 2.0/B;
  - ε ridge = 0.05;
  - 480 optimizer steps = "120 epochs of 4 steps";
  - init std 1.0 (and "with std 0.5" given as the variant);
  - BadView: 7 features = log-degree + 6-step return probabilities, edge drop and feature mask;
  - unpaired GW: L = 100, r = 16, 10 restarts;
  - calibration on random non-isolated pairs (up to 5,000);
  - "16 public" encoder pairs (16 + 2 Platonic-Wiki-BERT rows = 18 in `tab1_main.tex`), and "64 of 64 comparisons" = 16 × 2 encoders × {structure, fused};
  - LEAP: "three changes" = "three ways"; "validation search covers 12 settings" = 2 × 2 × 3; "3{,}925 to 10{,}000 epochs" fits "up to 10{,}000 epochs, a checkpoint every 25"; "stops 1{,}000 epochs after" = "40 checkpoints" × 25;
  - BookHis 41,551 nodes ≈ "41.6k"; Amazon-ratings 24,492 ≈ "24.5k".
- 🟢 PASS AP.4 — Numbers in the appendix ablation agree with the main tables:
  - "0.261 to 0.402 on LLM2Vec, 54.0\% relative" matches `tab1_main.tex` PubMed LLM2Vec SIGReg structure 0.402;
  - "0.542 to 0.564 on WikiCS LLM2Vec" and "0.504 to 0.545 on WikiCS OpenAI emb-3" match the bold Spectral-PPR fused values;
  - `tab5` GCV-Ridge-Polar Cora 0.255 and WikiCS 0.412 match `tab1` Spectral-PPR SBERT structure;
  - `tab5` Amazon 0.241 matches `tab2` "PPR (structure) & 0.241";
  - "0.263, 0.198, and 0.255" (line 366) and "19\% to 34\%" match `tab5` and the earlier structure-only values in `tab2` (0.217, 0.167, 0.191 → +21%, +19%, +34%), and "39\% to 69\%" also matches (0.304, 0.232, 0.322);
  - "best on three of six benchmarks (Texas, Cora, WikiCS) and within 0.011 of the best" matches `tab5` (gaps of 0.001, 0.011 and 0.004).
- 🔵 INFO AP.4 (outside this rule's appendix scope, for the numbers reviewer) — "the EmbTable + GoodView cell reproduces the full SIGReg-JEPA trainer (0.254 versus 0.255 MRR on Cora, 0.291 versus 0.299 on WikiCS)" (line 342). The SIGReg-JEPA SBERT structure scores elsewhere are 0.284 and 0.432 (`tab1_main.tex`), or 0.287 and 0.428 (`tab6_two_tower.tex`). The text should say which "full trainer" run 0.255 and 0.299 come from, presumably the 480-step budget.

### AP.5 Every appendix section and subsection has describing text

- 🟡 WARN AP.5 — Appendix A, "\section{Complete Proofs of Theorems 1, 2, and 3}", goes straight into "\subsection{Proof of Theorem~\ref{thm:align} (Graph Platonic Alignment)}" with no text of its own. **Fix:** add one or two sentences, for example "This appendix proves Theorems 1–3 under the latent-position graphon model of Section~\ref{sec:theory}; notation follows Section 2."
- 🟢 PASS AP.5 — All three proof subsections (A.1–A.3) are prose with equations. Appendix B ("Implementation Details and Hyperparameters") is made up of five text paragraphs, including two for "LEAP port". Appendix C ("Alignment-Regularizer Ablation") has two paragraphs describing `tab5_v2_ablation.tex`. No section is only a table or a plot.

### P.4 No outdated or unused files; no unused bib entries

Files in the upload folder: `main.tex`, `references.bib`, `icml2026.sty`, `icml2026.bst`, `algorithm.sty`, `fancyhdr.sty`, `figs/` (5 PDF + 5 PNG) and `tables/` (15 .tex). There are no hidden files.

- 🟡 WARN P.4 — Unused bib entry `yu2015daviskahan` ("A Useful Variant of the {Davis-Kahan} Theorem for Statisticians", `references.bib` line 155). It is never cited, though the Figure 2 caption mentions a "Davis-Kahan bound". **Fix:** cite it where the bound is used (the Theorem 1 statement or the Figure 2 caption), or delete the entry. This agrees with Phase 2.
- 🟢 PASS P.4 — All 5 figure PDFs (`fig0_teaser` … `fig4_main_comparison`) are used with `\includegraphics`, and all 15 table files are pulled in with `\input`. There are no old main files (`paper_v2.tex`, `rebuttal.tex` and the like). Every .sty/.bst is loaded: `algorithm.sty` by `\usepackage{algorithm}`, `fancyhdr.sty` by `icml2026.sty`'s `\RequirePackage{fancyhdr}`, and `icml2026.bst` by `\bibliographystyle{icml2026}`.
- 🔵 INFO P.4 — The 5 PNG previews in `figs/` (`fig0_teaser.png` … `fig4_main_comparison.png`) are not referenced. As planned, leave them out of the Overleaf upload.
- 🔵 INFO P.4 — `tables/tab5_v2_ablation.tex` is the only copy and it is in use, but "_v2" in the name looks like an old version to collaborators. Consider renaming it, for example to `tab5_alignment_ablation.tex`, and updating the `\input` on line 507.
- 🔵 INFO P.4 — `references.bib` lines 218–221 and 20 "% D9 VERIFY" comments are working notes ("entries below were written from memory by an AI assistant"). Remove them once Phase 5 has checked the entries. SUB.3 already covers this, and it is listed here only because collaborators may find them confusing.


## B12 — Figure Guide check (FG-General, FG-Font, FG-Content, FG-Diagram, FG-Plot)

Method: I viewed each full-resolution PNG. From each PDF I read the page size (MediaBox) and every font size set with `Tf`, and I read the generating scripts (`scripts/plot_teaser_diagram.py`, `scripts/make_figures.py`, `scripts/plot_main_comparison.py`). The printed size of the text is the PDF font size times the scale factor (LaTeX width ÷ PDF width). ICML 2026 sets `\textwidth` = 487.8 pt and `\columnwidth` = 234 pt, and `icml2026.sty` sets captions with `font=small`, which is **9 pt**. I checked the plotted values against `tables/tab1_main.tex`, `tab6_two_tower.tex` and `tab2_heterophilic.tex`, `outputs/theory_verification.json`, and the text of main.tex.

| Figure | LaTeX width | PDF width | Scale | Printed size of main text | Smallest printed text |
|---|---|---|---|---|---|
| fig0_teaser | \textwidth | 646.7 pt | 0.754 | 7.5–9.4 pt (box/labels 10–12.5) | 4.1 pt (5.46 sub/superscripts); ticks/τ₀ labels 5.5–5.9 pt |
| fig2_theory_verification | \textwidth | 958.8 pt | 0.509 | ticks 4.6 pt (9), legends 4.2–4.3 pt (8.2–8.5), titles 5.6 pt (11) | 2.9–3.2 pt (5.74/6.3 tick exponents) |
| fig4_main_comparison | \textwidth | 1031.3 pt | 0.473 | ticks 4.5 pt (9.5), legends 4.0 pt (8.5), titles 5.0 pt (10.5) | 2.5 pt (5.18 subscripts in P_S, P*) |
| fig1_alignment_law | \columnwidth | 366.9 pt | 0.638 | ticks/labels 5.7–6.4 pt (9–10), legends 5.2–5.4 pt | 3.9 pt (6.16 superscript in 10⁻²⁶) |
| fig3_anchor_scaling | 0.84\textwidth | 771.6 pt | 0.531 | ticks 4.8 pt (9), legends 4.5 pt (8.4), titles 5.8 pt (11) | 4.5 pt |

Algorithm: main.tex has `\begin{algorithm}` "Platonic Graph Alignment (\method)" (`\label{alg:platonic}`, line 222).

---

### Figure 1: `figs/fig0_teaser.pdf`, caption "Degree-adaptive fusion, shown with \method's label-free structural score" (`fig:teaser`, \textwidth)

- 🟢 PASS **FG-General**: Panel (a) shows the whole scoring path: structural encoder → s_u, text LM → t_u,t_v → orthogonal Q, then the two scores mixed by w = d_u/(d_u+τ₀). Panel (b) shows how the weight depends on degree, with plain-language notes ("no edges: text only", "hubs: mostly structure"). A reader gets the method from the figure and caption alone.
- 🔵 INFO **FG-General**: The caption's main claim ("it beats a constant mixing weight on every graph we test") has no visual evidence in the figure. You could add a small constant-w line (e.g. dashed horizontal w = 0.5) to panel (b), so the contrast with a constant weight shows at a glance.
- 🟢 PASS **FG-Font**: All text is ArialMT/Arial-ItalicMT.
- 🔵 INFO **FG-Font**: The angle brackets in "structure: ⟨P_S s_u, Q t_v⟩" and some math symbols come from Cmsy10/Cmex10 (Computer Modern, a serif font). Set `mathtext.fontset='custom'` with Arial so the brackets match.
- 🟡 WARN **FG-Font (size)**: Panel (b) tick labels (0–30, 0.0–1.0; 7.8 pt in the PDF) and the "τ₀ = 1.5 / 3 / 8" labels (7.28–7.8 pt) print at **about 5.5–5.9 pt** against 9 pt captions. "closed-form GCV-Ridge-Polar" (8.3 pt) and "Structural encoder (JEPA or Spectral-PPR)" (8.4 pt) print at about 6.3 pt. Subscripts print at 4.1 pt. The main box text (10–12.5 pt → 7.5–9.4 pt) is fine. Fix: raise ticks, τ₀ labels and secondary labels to at least 10.5–11 pt in the script (≥ 8 pt printed), or shrink figsize (10.2 × 3.6 in) toward 7 in wide.
- 🟢 PASS **FG-Content**: The pseudocode block (Algorithm "Platonic Graph Alignment") exists. The teaser draws a small graph and a text-document icon as stand-ins for the inputs.
- 🔵 INFO **FG-Content**: There is no concrete example (e.g. a real new paper's title, its top-ranked existing node, and how text and structure each score it). One real example in the teaser or the appendix would make "cold-start" concrete.
- 🟢 PASS **FG-Diagram (one simple core idea)**: One row, one idea, with no legend or crossing arrows.
- 🟡 WARN **FG-Diagram (pure black / gray only secondary)**: The **dashed gray "degree d_u" line and arrow** from node u to the fusion box are drawn in MUTED gray (`plot_teaser_diagram.py` lines 174–176), and so is the "degree d_u" label. That path is the gate, which the caption calls "the paper's main contribution", so it is not secondary. Fix: draw it in black, solid or dashed.
- 🟡 WARN **FG-Diagram (AI look: gray text/divider)**: "closed-form GCV-Ridge-Polar" is gray text, and a **light-gray vertical divider** (#CCCCCC, line 179) separates (a) from (b). The guide lists gray text and gray dividers as AI-HTML markers. Fix: make that label black (or drop it into the caption), and remove the divider, since the panel titles and white space already separate the panels.
- 🟢 PASS **FG-Diagram (no bold)**: No bold text. Only regular and italic Arial appear.
- 🟢 PASS **FG-Diagram (no ALL CAPS, no shadows)**.
- 🟢 PASS **FG-Diagram (thin black borders)**: Boxes have 1.0–1.05 pt black borders and the graph nodes have 1.0 pt black outlines.
- 🟡 WARN **FG-Diagram (contrast)**: The white "Orthogonal Q" sits on the light coral (#dc8969) box with low contrast, unlike the dark indigo and blue boxes. Fix: use a darker fill or black text on a light fill.
- 🟢 PASS **FG-Diagram (short arrows)**: The arrows are short and black with filled heads and roughly fill the gaps. Only the gray degree path is long, and that is unavoidable because it routes around the left side.
- 🟢 PASS **FG-Diagram (text fits boxes)**: The text fits the box widths. The top fusion box has some extra vertical padding, which is acceptable.
- 🔵 INFO **FG-Diagram**: "w ·  structure + (1 − w) ·  text" has an extra space after each "·". Write it as `$w\cdot$structure`.
- 🟢 PASS **FG-Diagram (density)**: Neither sparse nor crowded.
- 🟡 WARN **FG-Plot (landscape)**: The panel (b) axes are nearly square (about 720 × 640 px of plot area). Widen it a little relative to its height.
- 🔵 INFO **FG-Plot (grid)**: Panel (b) has no grid. A faint dashed grid would help read w at a given degree. The ticks (0, 5, …, 30; 0.0–1.0) are round, which is a PASS.
- 🟢 PASS **FG-Plot (colors / consistency)**: Indigo #483e8c (structure) and blue #1b76d2 (text) are both guide-recommended colors and are used consistently: the "structure:" label, structural encoder box and "hubs" note are all indigo, and the "text:" label, LM box and "no edges" note are all blue. The formula w = d_u/(d_u+τ₀), Q, P_S and the s_u/t_v notation match the caption and Eq. (fused score).

### Figure 2: `figs/fig2_theory_verification.pdf`, caption "Numerical verification of Theorems~\ref{thm:align}--\ref{thm:heterophily}" (`fig:theory`, \textwidth)

- 🟢 PASS **FG-General**: The panel titles state the result: "(a) Theorem 1: 0/285 Violations", "(b) … Nuisance Phase Transition", "(c) … Learned Predictor on Heterophily". Panel (a) shows every point below the equality line, so a reader gets the claim from the figure.
- 🔴 FAIL **FG-Font (size)**: The figure is 13.2 in wide in the PDF and printed at 6.75 in (scale 0.51). Tick labels print at **4.6 pt**, legends at **4.2–4.3 pt**, axis labels at about 5 pt and panel titles at 5.6 pt, against 9 pt captions. The log-tick exponents (10⁻⁴ etc.) print at about 3 pt. Fix: save at figsize ≈ (7, 2.2) with ticks ≥ 8 pt, or keep the size and double every font size (ticks ~16 pt, titles ~18 pt).
- 🟡 WARN **FG-Font**: Math text uses DejaVuSans/DejaVuSans-Oblique while the rest is Arial. This shows in "(β)", "(ρ)", "(h)", "Threshold β = λ_k = 0.135", "P_S" and "P*(Z)", where DejaVu is visibly wider. Fix: `mathtext.fontset='custom'`, `mathtext.rm/it='Arial'`.
- 🟡 WARN **FG-Plot / numbers vs text, panel (b)**: The orange "Bad-View Augmentation SSL" step **drops from 1.0 to 0.75 at β = 0.10, to the left of the dotted threshold at β = λ_k = 0.135**. The figure therefore shows ρ < 1 for 0.10 < β < 0.135. The data (`theory_verification.json`) have ρ = 1.0 at β = 0.10 and 0.75 at β = 0.15, so the drop happens between those two values. The early drop comes from `ax.step(..., where="pre")`. The text says the drop is "at β = λ_k = 0.135". Fix: plot markers at the sampled β, or use `where="post"`, or draw the drop at λ_k.
- 🟡 WARN **FG-General, panel (b)**: The second drop (0.75 → 0.25 between β = 0.75 and 0.80) is not explained in the caption or the text, which mention only the single threshold at λ_k. Explain it in one clause, or the reader will wonder whether it contradicts Theorem 2(b).
- 🟢 PASS **Numbers, panel (c)**: At h = 0.05 the plot reads Text-Cosine ≈ 0.39, Identity ≈ 0.50, Signed ≈ 0.685 and Bilevel ≈ 0.71. These match the caption and text (0.393, 0.499, 0.685, 0.711) and the JSON.
- 🟢 PASS **Numbers, panel (a)**: The title's 0/285 matches the caption, the text and the JSON (`n_valid_worlds` 285, 0 violations).
- 🔵 INFO **Labels**: The panel (b) title says "Theorem 2b", while the text writes "Theorem 2(b)" (`\ref{thm:coldstart}(b)`). The legend says "Text-Cosine", while the text and tables write "text cosine". The legend says "Bilevel SIGReg + P*(Z)", while the caption says "neural bilevel SIGReg + P*(Z) JEPA". Align these.
- 🟢 PASS **FG-Plot (round ticks)**: Panel (a) uses log decades 10⁻⁴–10², (b) uses 0.2–1.0 and 0.2–0.8, and (c) uses 0.4–0.8 and 0.2–0.8.
- 🟢 PASS **FG-Plot (landscape)**: Each panel is about 4.4 × 3.65 in, slightly wider than tall.
- 🟢 PASS **FG-Plot (faint dashed grid)**: All three panels have one.
- 🟢 PASS **FG-Plot (colors / no red-green)**: The Okabe-Ito palette (blue, bluish-green, vermilion, orange) is CVD-safe. In (b), bluish-green vs vermilion is the standard color-blind-safe pair. Line styles and markers also differ (dotted ×, dashed ▲, solid ●/■).
- 🔵 INFO **FG-Plot**: In panel (c) at h = 0.95 the Signed, Bilevel and Identity markers sit on top of each other (all ≈ 0.81). Acceptable, but note it in the caption or offset them slightly.
- 🟢 PASS **FG-Plot (legends)**: The legends sit below the axes and do not overlap the data. They do take a lot of vertical space, and at the current font size that space is wasted.

### Figure 3: `figs/fig4_main_comparison.pdf`, caption "Main results. (a) Cold-start MRR on all five text-attributed graphs" (`fig:main_bars`, \textwidth)

- 🟢 PASS **FG-General**: In panel (a), the dark bars are above the gray text cosine bar for every graph, so a reader sees at once that fusion beats text.
- 🟡 WARN **FG-General, panel (b)**: The caption concludes "so the gain comes from the fusion rule", but panel (b) shows only text cosine, two-tower fused and SIGReg fused. With no unfused two-tower ("Alone": 0.366–0.516) or fixed-w bar, the figure cannot show that fusion causes the gain. Fix: add a "Two-tower, alone" bar (Table tab:two_tower column 4), or soften the clause.
- 🔴 FAIL **FG-Font (size)**: The figure is 14.4 in wide in the PDF (1031 pt) and printed at 6.75 in (scale 0.47). Tick labels (9.5 pt) and dataset names print at **4.5 pt**, legends (8.5 pt) at **4.0 pt**, panel titles (10.5 pt) at 5.0 pt, the 7.4–7.8 pt text at 3.5–3.7 pt, and the subscripts in "P_S" and "P*" at **2.5 pt**, against 9 pt captions. This is the most severe size problem in the paper. Fix: build it at about 7 in wide (`figsize=(7.2, 2.2)`) with ticks ≥ 8 pt, or double all font sizes.
- 🟡 WARN **FG-Font**: In panel (c), "Signed P_S, fused" and "Bilevel P*, fused" render P_S and P* in STIXGeneral, a serif font. Fix: set mathtext to Arial.
- 🟢 PASS **Numbers, panel (a)** vs `tab1_main.tex` (strongest encoder per graph): every bar matches. Cora OpenAI: 0.365/0.353/0.443/0.434. CiteSeer OpenAI: 0.461/0.369/0.521/0.512. PubMed RoBERTa: 0.377/0.391/0.489/0.496. BookHis RoBERTa: 0.369/0.401/0.511/0.503. WikiCS LLM2Vec: 0.319/0.495/0.521/0.564. These also match the text's "0.564 MRR" and "0.369 … versus 0.461 on CiteSeer OpenAI emb-3".
- 🟢 PASS **Numbers, panel (b)** vs `tab6_two_tower.tex`: all 21 bars match (e.g. Cora 0.341/0.384/0.397, PubMed 0.382/0.496/0.472, WikiCS LLM2Vec 0.319/0.557/0.522, BookHis 0.314/0.484/0.461). The caption's "within 0.014" holds (largest gap 0.397 − 0.384 = 0.013).
- 🟢 PASS **Numbers, panel (c)** vs `tab2_heterophilic.tex`: Wisconsin 0.121/0.217/0.304/0.287, Cornell 0.129/0.167/0.232/0.212, Texas 0.104/0.191/0.322/0.240. The error bars match the ±std values (e.g. Wisconsin signed 0.304 ± 0.110 → 0.19–0.41).
- 🟡 WARN **Caption vs figure, panel (a)**: "structure alone trails text cosine on the sparse citation graphs". In the panel, PubMed (also a citation graph) has structure 0.391 > text 0.377. The text defines "sparse citation graphs" as mean degree 1.7–3.1, which means Cora and CiteSeer, but a figure-only reader will count PubMed. Fix: write "on Cora and CiteSeer".
- 🔵 INFO **Numbers**: Cora SBERT fused SIGReg is 0.397 in panel (b) and Table tab:two_tower, but 0.401 in Table tab:main_results (separate runs). The caption cites the right table, so this is only a note.
- 🟡 WARN **FG-Plot (consistent labels)**: The x-tick labels say "OpenAI-3" (panels a and b), while the text and every table say "OpenAI emb-3". Fix: use "OpenAI emb-3" in the figure.
- 🟡 WARN **FG-Plot (consistent colors across panels)**: The same color means different things in different panels. Light purple is "SIGReg-JEPA, structure only" in (a) but "Earlier pipeline, structure only" in (c). Blue #1b76d2 is "Spectral-PPR, fused" in (a) but "Bilevel P*, fused" in (c). Dark indigo is "SIGReg-JEPA, fused" in (a)/(b) but "Signed P_S, fused" in (c). Fix: give (c) its own hues, or state in the caption that colors are per panel.
- 🔵 INFO **FG-Plot**: Panel (a) has no error bars, while (b) and (c) show ±1 std. Add them to (a) for consistency, or say "means only" in the caption, which partly does already.
- 🟢 PASS **FG-Plot (round ticks)**: 0.0–0.7 and 0.0–0.6 in steps of 0.1.
- 🟢 PASS **FG-Plot (landscape)**: All panels are wider than tall.
- 🟢 PASS **FG-Plot (sharp bars)**: The bars have square corners.
- 🟢 PASS **FG-Plot (colors deliberate / no red-green)**: The colors are gray, light and dark indigo #483e8c, blue #1b76d2 and coral #dc8969, all from the guide's recommended set.
- 🟢 PASS **FG-Plot (grid)**: Faint horizontal grid lines, which suit a bar chart.
- 🟡 WARN **FG-Plot (legend vs grid/data)**: The legends have no frame. The 0.5 grid line in (c) runs through the text "Signed P_S, fused", and the 0.6 grid line in (b) touches "Two-tower, fused". In (a) the legend ends just left of the WikiCS bars (0.564). Fix: `legend(frameon=True, facecolor='white', edgecolor='none')` or move the legends to a free strip.
- 🔵 INFO **Export**: Two scripts write this same file (`scripts/plot_main_comparison.py` at 300 dpi and `scripts/plot_full_table1_summary.py` at 200 dpi, with different panels). The current file matches `plot_main_comparison.py`. Running the other script would silently overwrite it with an older design.

### Figure 4: `figs/fig1_alignment_law.pdf`, caption "Across all 60 combinations of dataset, text encoder, and structural encoder" (`fig:alignment_law`, \columnwidth)

- 🟢 PASS **FG-General**: The scatter, fit line and r box show the correlation at once, and the triangles visibly form the separate low cluster the caption describes.
- 🟡 WARN **Figure vs text consistency**: The stats box prints "**p = 3.3 × 10⁻²⁶** (n = 60)". The caption says "Points share datasets, encoders, and splits, so the coefficients are descriptive", and the text says "we treat these coefficients as descriptive rather than as significance tests". A p-value in the figure contradicts that disclaimer. Fix: delete the p line and keep r, ρ and n.
- 🔴 FAIL **FG-Font (size)**: The figure is printed at \columnwidth (234 pt) from a 366.9 pt PDF (scale 0.64). Tick labels and axis labels (9–10 pt) print at **5.7–6.4 pt**, the marker and Dataset legends (8.2–8.8 pt) at **5.2–5.6 pt**, and the exponent in 10⁻²⁶ at 3.9 pt, against 9 pt captions. Fix: build at figsize ≈ (3.4, 2.4) in, or raise all fonts to about 13–14 pt at the current size.
- 🟡 WARN **FG-Font**: The stats box ("Pearson r = 0.926 / Spearman ρ = 0.846 / p = …") is mostly DejaVuSans math, while the ticks and labels are Arial, so the box looks like a different font. Fix: mathtext custom Arial.
- 🟢 PASS **Numbers**: r = 0.926, ρ = 0.846 and n = 60 match the caption and text. The in-sample selection claim (the best Mutual-10NN encoder also has the best MRR) holds on what I can read: the WikiCS squares and circles and the Cora squares and circles each have their highest-x point also highest in y.
- 🔵 INFO **Numbers**: The good-view y-values are lower than Table tab:main_results (e.g. top WikiCS SIGReg square ≈ 0.43 vs 0.495–0.497 in Table 1). The caption explains this ("run with the earlier aligner"), so it is fine, but a reader comparing with Table 1 may stumble.
- 🟡 WARN **FG-Plot (colors)**: PubMed (orange #E69F00) and WikiCS (vermilion #D55E00) are hard to tell apart at this marker size, especially around x ≈ 0.15–0.21, where an orange WikiCS circle (0.147, 0.22) and a WikiCS square (0.168, 0.15) sit near the PubMed cluster. Fix: swap PubMed to a clearly different hue (e.g. dark gray or #483e8c), or label the clusters directly.
- 🟢 PASS **FG-Plot (no red-green)**: The CiteSeer green and WikiCS vermilion are the Okabe-Ito CVD-safe pair, and marker shapes add a second channel.
- 🟢 PASS **FG-Plot (round ticks)**: x runs 0.00–0.40 in steps of 0.05 and y runs 0.0–0.5 in steps of 0.1.
- 🟢 PASS **FG-Plot (landscape)**: 1530 × 1075 px, about 1.4:1.
- 🟢 PASS **FG-Plot (faint dashed grid)**: Present.
- 🟢 PASS **FG-Plot (legends not overlapping data)**: The marker legend is above the axes, the Dataset legend is in an empty lower-right area, and the stats box is in an empty upper-left area.
- 🟢 PASS **FG-Plot (labels)**: "Spectral-PPR", "SIGReg-JEPA", "BadView-SSL" and "Mutual-10NN" match the text and tables.

### Figure 5: `figs/fig3_anchor_scaling.pdf`, caption "Anchor-count scaling from zero paired nodes" (`fig:anchors`, 0.84\textwidth)

- 🟢 PASS **FG-General**: The panel (a) curves cross the dashed text cosine lines between m = 128 and 256. Panel (b) shows the jump from m = 0 to m = 16 against the dotted chance line, so both claims are visible.
- 🟡 WARN **FG-General / claim strength**: The panel (b) title "Symmetry Breaking: 16 Anchors Lock In Rotation Q" says more than the text does. The text says the result "shows that useful directions are recovered in a low-dimensional subspace, not that the full k-dimensional map is identified". Fix: retitle it, e.g. "(b) 16 anchors break the symmetry of unpaired alignment".
- 🔴 FAIL **FG-Font (size)**: The figure is printed at 0.84 × 487.8 = 409.8 pt from a 771.6 pt PDF (scale 0.53). Tick labels print at **4.8 pt**, legends at **4.5 pt**, axis labels at 5.3 pt and panel titles at 5.8 pt, against 9 pt captions. Fix: build at about 5.7 × 1.9 in with ticks ≥ 8 pt, or use \textwidth and larger fonts.
- 🔵 INFO **FG-Font**: Arial-Regular is used throughout, with DejaVuSans-Oblique only for italic m and Q. This is a minor mismatch, fixed with the same mathtext setting as the other figures.
- 🟢 PASS **Numbers**: The Text-Cosine (LLM2Vec) dashed line at about 0.32 and Text-Cosine (SBERT) at about 0.233 match Table tab:main_results (0.319, 0.233). At m = 256, LLM2Vec ≈ 0.34 > 0.32 and SBERT ≈ 0.243 > 0.233, which supports "256 anchors beat text cosine for both". At m = 16 the ROC-AUC is about 0.70 (Cora OpenAI), 0.71 (Cora SBERT) and 0.75 (WikiCS), matching "0.70 to 0.75".
- 🟡 WARN **Caption vs figure**: The caption says m = 16 raises "ROC-AUC from chance (0.50)", but at m = 0 (GW) the plotted ROC-AUC is about 0.53–0.56, above the chance line. Fix: write "from near chance (0.53–0.56)".
- 🔵 INFO **Numbers**: The SBERT margin at m = 256 is only about 0.01 MRR, and the title "(a) WikiCS: 256 Anchors (3.1%) Beat Full-Text Cosine" presents it as a clear win. Consider reporting the margin or the error bars in the caption.
- 🔵 INFO **Numbers**: The m = All values (LLM2Vec ≈ 0.48, SBERT ≈ 0.39) sit below Table 1's structure-only scores (0.495, 0.432) because this experiment uses the simpler low-anchor aligner. The text says so, but the caption does not. Add "simpler low-anchor aligner" to the caption.
- 🟡 WARN **FG-Plot (colors)**: In (b), Cora (OpenAI emb-3) in vermilion #D55E00 and Cora (SBERT) in orange #E69F00 are close hues, and their lines overlap from m = 16 to 256. Fix: use a clearly different color for one of them, e.g. #483e8c or gray.
- 🟢 PASS **FG-Plot (round ticks)**: (a) uses 0.0–0.5 in steps of 0.1 and (b) uses 0.5–0.9. The x categories are 0 (GW), 16, …, 256, All.
- 🟢 PASS **FG-Plot (landscape)**: Each panel is about 5.3 × 3.65 in.
- 🟢 PASS **FG-Plot (faint dashed grid)**: Present.
- 🟢 PASS **FG-Plot (legends not overlapping)**: The legends sit below the axes.
- 🟢 PASS **FG-Plot (labels)**: "OpenAI emb-3", "LLM2Vec" and "SBERT" match the tables. The legend says "Text-Cosine", hyphenated and capitalized, while the text writes "text cosine". This is minor; align it with the other figures.
- 🔵 INFO **Layout / FG-Font**: At 0.84\textwidth the figure leaves about 1 in of empty row. Building it at the full \textwidth with larger fonts would fill the row and help the size problem.

---

### Cross-figure

- 🔴 FAIL **FG-Font (size), all plots**: Four of the five figures print their ticks and legends at roughly 4–6 pt, about half the 9 pt caption size. Each script draws at 10–14 in wide and LaTeX scales the result to 3.25–6.75 in. One fix covers all four: draw at the final printed width (7 in for full width, 3.4 in for one column) with font sizes of 8–9 pt.
- 🟡 WARN **FG-Font, all plots**: The math text falls back to DejaVu Sans, STIX or Computer Modern while the rest is Arial. Set `mathtext.fontset='custom'` with `mathtext.rm='Arial'` and `mathtext.it='Arial:italic'` once in a shared rcParams.
- 🟡 WARN **Labels**: "Text-Cosine" (Figs 2, 5), "Text cosine" (Fig 3) and "text cosine" (body and tables) disagree, and so do "OpenAI-3" (Fig 3) and "OpenAI emb-3" (body). Pick one form for each.

### Counts

- 🔴 FAIL: 5 (printed text size in Figs 2–5, plus the same problem summarized across figures)
- 🟡 WARN: 22
- 🟢 PASS: 43
- 🔵 INFO: 15


## B13 — Tables (Figure Guide: Tables and Captions)

Scope: all 15 files in `paper/tables/`, judged from source (no PDF). Rules: FG-Table-Lines, FG-Table-Spacing, FG-Table-Width, FG-Table-Bold, FG-Caption-Detail / position.

**How font size was estimated.** No LaTeX on this machine, so natural table widths were estimated from Times-Roman AFM glyph widths at `\footnotesize` (8 pt), plus `2·\tabcolsep` per column, ignoring `\multicolumn` headers. Targets: `\columnwidth` = 234 pt, `\textwidth` = 487.8 pt (from `icml2026.sty`). ICML captions are `font=small` (9 pt). Estimates are good to about ±10%. Check them in the compiled PDF.

| File | Natural width (est.) | Target | `\resizebox` scale | Effective table font |
|---|---|---|---|---|
| tab1_main | 497 pt | 488 | 0.98 | ~7.9 pt |
| tab2_heterophilic | 300 pt | 234 | 0.78 | ~6.2 pt |
| tab3_cross_graph | 321 pt | 234 | 0.73 | ~5.8 pt |
| tab4_badview_factorial | 362 pt | 234 | 0.65 | ~5.2 pt |
| tab5_v2_ablation | 331 pt | 488 | none | 8 pt |
| tab6_two_tower | 393 pt | 234 | 0.60 | ~4.8 pt (parentheticals ~3.6 pt) |
| tab7_cost | 451 pt | 488 | none | 8 pt |
| tab8_degree_breakdown | 305 pt | 488 | none | 8 pt |
| tab9_degree_matched | 230 pt | 234 | ~1.02 | ~8.1 pt |
| tab10_gate_ablation | 443 pt | 488 | ~1.10 (enlarged) | ~8.8 pt |
| tab11_webkb_signed | 334 pt | 234 | 0.70 | ~5.6 pt |
| tab12_deal | 416 pt | 488 | none | 8 pt |
| tab13_gate_candidates | 468 pt | 488 | ~1.04 (enlarged) | ~8.3 pt |
| tab14_leap | 474 pt | 488 | ~1.03 | ~8.2 pt |
| tab15_chrono_arxiv | 217 pt | 234 | none | 8 pt |

**Checks that pass for all 15 tables**
- 🟢 PASS **FG-Table-Lines**: no table has `|` in its column spec, `\vline` or `\hline`. All use booktabs. The only `|` characters are in the math `$|\lambda|$` in tab11.
- 🟢 PASS **FG-Caption-Position**: in all 15 files, `\caption` comes before `\begin{tabular}`, and `icml2026.sty` sets `\captionsetup[table]{position=above}`. This follows the venue (ICML wants captions above tables), not the guide's general preference for captions below.
- 🟢 PASS **FG-Table-Bold (no rows or headers)**: no header cell, row label or whole row is bold anywhere.
- 🔵 INFO **FG-Table-Spacing**: only tab1, tab2 and tab5 set `\arraystretch`, and all three set it to 0.92. The rest use the default 1.0 with `\footnotesize`. The guide's good example uses 1.1, and MAE's `\tablestyle{4pt}{1.05}` uses 1.05.
- 🟡 WARN **FG-Table-Width (all tables except tab15)**: every numeric column is `r`, so each header is right-aligned instead of centered over its numbers, and column widths follow header length instead of being equal. Fix: use the guide's `x{..}` fixed-width centered column type (`\newcolumntype{x}[1]{>{\centering\arraybackslash}p{#1pt}}`) or `c` for numeric columns. The table sections below list only the worst cases.
- 🟡 WARN **FG-Caption-Detail (bold)**: none of the 12 tables that use bold says in its caption what bold marks. Most bold the best value per row or per row group, not per column (the guide's default). The individual findings follow.

---

### tab1_main.tex (Table 1, main results, `table*`)

- 🟢 PASS FG-Table-Lines: `\begin{tabular}{llrrrrrr}`.
- 🟡 WARN FG-Table-Spacing: `\renewcommand{\arraystretch}{0.92}` squeezes rows below the default, on top of `\footnotesize`. The resize factor is about 0.98, so the font stays near 7.9 pt, which is fine. Fix: use 1.05–1.1. The table has room, since it is a full-width float.
- 🟡 WARN FG-Table-Width: `Spectral-PPR (structure / fused)` puts two numbers in one cell, so that column is about twice as wide as the others, and the guide's equal-width rule fails. It also breaks the symmetry with the SIGReg columns, which are split. Fix: split it into two columns under `\multicolumn{2}{c}{Spectral-PPR}`, with sub-headers Structure and Fused. Do the same for SIGReg, which removes the long header `SIGReg (structure)`.
- 🟢 PASS FG-Table-Bold: I checked all 18 rows. Bold is always the maximum of the row, and ties are bolded on both sides (`0.416 & 0.272 / \textbf{0.416}`, Cora RoBERTa; `0.496 & 0.301 / \textbf{0.496}`, CiteSeer RoBERTa).
- 🟡 WARN FG-Caption-Detail: bold is not defined. Add "Bold: best per row." The symbol `$k=128$` is not explained (presumably the embedding dimension).
- 🟡 WARN FG-Caption-Detail: "on every public Cora and CiteSeer row" is unclear. "Public" apparently means every encoder except Platonic-Wiki-BERT, where Cora structure 0.131 > text 0.103. Fix: "on every Cora and CiteSeer row except the Platonic-Wiki-BERT controls".
- 🟢 PASS caption consistency: "smallest margin 0.045, CiteSeer SBERT" is correct (0.483 − 0.438). The claims that the fused score beats Sup-MLP and BadView-SSL on every row, and that structure-only scores trail text on PubMed SBERT, also check out.
- 🔵 INFO: bolding part of a combined cell (`0.505 / \textbf{0.564}`) is harder to scan than a separate column.

### tab2_heterophilic.tex (Table 2, single column)

- 🟢 PASS FG-Table-Lines: `{llrr}`.
- 🟡 WARN FG-Table-Spacing: `\arraystretch{0.92}` combined with `\resizebox{\columnwidth}` at about 0.78 gives roughly 6.2 pt text, about two-thirds of the 9 pt caption. The width comes from labels like `PPR, earlier, manual whitening (fused)`. Fix: shorten the method labels (for example "PPR, manual whitening†") and move the details to the caption, then set `\arraystretch` back to ≥1.0.
- 🟡 WARN FG-Table-Width: the `r` columns of `0.121 $\pm$ 0.023` cells push the headers MRR and ROC-AUC flush right. Center them.
- 🟢 PASS FG-Table-Bold: I checked all 8 bold cells, and each is the best in its column within its dataset group (for example `\textbf{0.871} $\pm$ 0.185` for Cornell text cosine, ROC-AUC).
- 🔵 INFO FG-Table-Bold: in `\textbf{0.815} $\pm$ 0.006` (Amazon), the bold value is within 0.002 of 0.814 and 0.813, well inside the std. Consider bolding all three, or none.
- 🟡 WARN FG-Caption-Detail: `Dataset (hom.)` does not say that the number is the homophily ratio, or which homophily measure. `$\pm$` is not defined (std over seeds?). `Bilevel + $P^\star$` is not defined in the caption. Bold is not defined.
- 🟢 PASS caption consistency: "39\% to 69\%" (0.304/0.217 = 1.40, 0.232/0.167 = 1.39, 0.322/0.191 = 1.69), "19\% to 34\%" (against Table 5: 0.198/0.167, 0.255/0.191) and "0.615 ... 0.819 ... 0.835" all match the table.
- 🟡 WARN caption/content consistency: the same configuration has different values in Table 11. Here it is `\textbf{0.304} $\pm$ 0.110` for Wisconsin and `\textbf{0.232} $\pm$ 0.083` for Cornell. Table 11's signed \method row gives 0.306 ± 0.107 and 0.226 ± 0.072. Both captions describe GCV-Ridge-Polar with signed $P_S$ and degree-adaptive fusion, on 5 seeds with 100 negatives. Fix: use one run, or say why the two differ.

### tab3_cross_graph.tex (Table 3, single column)

- 🟢 PASS FG-Table-Lines: `{llrrrrrrrr}`.
- 🟡 WARN FG-Table-Spacing: there are 10 columns at `\tabcolsep` 2.5pt, and `\resizebox{\columnwidth}` scales them by about 0.73, to roughly 5.8 pt. Fix: put the encoder into the row label, for example "Cora→CiteSeer (SBERT)", or merge the pair column with arrows, or move the table to `table*`.
- 🟡 WARN FG-Table-Width: column widths follow the headers (`Centered` and `Random` against `Ret.`). Use equal centered columns.
- 🟢 PASS FG-Table-Bold: each bold value is its row's maximum (6 of 6 checked, for example `0.394 & \textbf{0.396}`).
- 🟡 WARN FG-Caption-Detail: bold is not defined ("best per row").
- 🟢 PASS caption consistency: every Ret. value equals $Q_{src}/Q_{tgt}$ (99, 96, 83, 76, 83, 93%). The claim that text cosine beats both maps on every pair holds.
- 🔵 INFO: "$Q_{\mathrm{src}}$ is close to source-text PCA" is loose for WikiCS→Cora, where the values are 0.298 and 0.337.

### tab4_badview_factorial.tex (Table 4, single column)

- 🟢 PASS FG-Table-Lines: `{lrrrr}`.
- 🔴 FAIL FG-Table-Spacing: `\resizebox{\columnwidth}` scales the table by about 0.65, so the text comes out near 5.2 pt, under 60% of the caption size. The cause is the long row label `AnonGCN + BadView (original BadView-SSL)` together with ± cells. Fix: shorten the labels (for example "AnonGCN + Bad (=BadView-SSL)"), move the stds into the caption ("std ≤ 0.016"), or move the table to `table*`.
- 🟡 WARN FG-Table-Width: the MRR columns hold `0.035 $\pm$ 0.004`, while the AUC columns hold bare `0.674`, so the numeric columns differ a lot in width.
- 🟢 PASS FG-Table-Bold: each of the 4 bold cells is its column's maximum (`\textbf{0.254}`, `\textbf{0.866}`, `\textbf{0.303}`, `\textbf{0.908}`).
- 🔵 INFO FG-Caption-Detail: bold (best per column) is not defined.
- 🟡 WARN FG-Caption-Detail: the caption says "mean $\pm$ std over 3 seeds", but the AUC columns show no std. The caption also does not define AnonGCN, EmbGCN, EmbTable, GoodView or BadView.
- 🔵 INFO: the "original BadView-SSL" row gives Cora 0.035 and WikiCS 0.056. Table 1's BadView-SSL SBERT values are 0.024 and 0.045. The matched trainer probably explains the gap; say so.

### tab5_v2_ablation.tex (Table 5, appendix, `table*`)

- 🟢 PASS FG-Table-Lines: `{lrrrrrr}`.
- 🟡 WARN FG-Table-Spacing: `\renewcommand{\arraystretch}{0.92}` squeezes the rows. There is no resize, so the font stays at 8 pt.
- 🟡 WARN FG-Table-Width: the headers are right-aligned. The table is about 331 pt wide in a 488 pt float, so wider centered columns would fill the space.
- 🟢 PASS FG-Table-Bold: each of the 6 bold cells is its column's maximum (0.264, 0.209, 0.255, 0.245, 0.255, 0.412).
- 🟢 PASS caption consistency: "best on three of six benchmarks and within 0.011 of the best on the other three" is correct (the gaps are 0.001, 0.011 and 0.004). So is "0.181 vs.\ 0.241".
- 🔵 INFO FG-Caption-Detail: bold is not defined. The caption does not name the structural encoder for the Cora and WikiCS columns, though their values match Spectral-PPR SBERT in Table 1.

### tab6_two_tower.tex (Table 6, single column)

- 🟢 PASS FG-Table-Lines: `{llrrrrrrr}`.
- 🔴 FAIL FG-Table-Spacing: there are 9 columns, and two contain `\scriptsize(0.610 / 0.934)` parentheticals. `\resizebox{\columnwidth}` scales the table by about 0.60, so the body text is about 4.8 pt and the parentheticals about 3.6 pt, roughly half and under half of the 9 pt caption. Fix: make it a `table*`, or drop the Hits@10/ROC-AUC parentheticals into an appendix table, or drop the Encoder column.
- 🟡 WARN FG-Table-Width: `Fused (degree)` and the SIGReg `Fused` columns are about twice as wide as the others because of the parentheticals.
- 🟢 PASS FG-Table-Bold: each bold value is its row's maximum (7 rows checked). The CiteSeer SBERT tie (`\textbf{0.483} ... & \textbf{0.483}`) is bolded on both sides.
- 🟡 WARN FG-Caption-Detail: bold is not defined ("best per row"). The other columns and the $^{\ast}$ marker are well defined.
- 🟡 WARN caption consistency: the caption says "on the Table~\ref{tab:main_results} splits", but the SIGReg-JEPA values differ from Table 1. Cora SBERT structure/fused are `0.287` / `0.397` here and 0.284 / 0.401 in Table 1. CiteSeer SBERT is `0.310` / `0.483` against 0.322 / 0.486. WikiCS SBERT is `0.428` / `0.456` against 0.432 / 0.458. "Rerun together in one script" is the likely cause; say outright that these SIGReg-JEPA numbers come from a rerun and differ slightly from Table 1.
- 🟢 PASS caption claims: "within 0.014 MRR ... on Cora and CiteSeer" holds (the largest gap is 0.013), and the tower beats SIGReg-JEPA on PubMed, WikiCS and BookHis.

### tab7_cost.tex (Table 7, `table*`)

- 🟢 PASS FG-Table-Lines: `{lrrrrrr}`.
- 🔵 INFO FG-Table-Spacing: default row spacing and 8 pt with no resize. The table is about 451 pt, which fits in 488 pt.
- 🟡 WARN FG-Table-Width: the row `Nodes / observed edges` with cells like `169{,}343 / 369{,}033` sets every column's width, so the timing numbers sit right-aligned in wide columns. Fix: split it into two rows, "Nodes" and "Observed edges".
- 🟢 PASS FG-Table-Bold: no bold. The table reports cost and has no best-per-column claim.
- 🟢 PASS FG-Caption-Detail: the caption is detailed (hardware, ±, the timing scope, "Best setting" and "8-setting search", parameters).

### tab8_degree_breakdown.tex (Table 8, `table*`)

- 🟢 PASS FG-Table-Lines: `{llrrrrrrr}`.
- 🔵 INFO FG-Table-Spacing: default spacing and 8 pt, no resize, about 305 pt in a full-width float.
- 🟡 WARN FG-Table-Width: the headers are right-aligned. The `Overall` column mixes a count (`3{,}268`) with MRRs. The caption explains this, but a separate "n edges" column would be cleaner.
- 🟢 PASS FG-Table-Bold: I checked all 28 bold cells. Each is the best of Text, Structure and Fused in its column within its dataset (for example `\textbf{0.596}`, CiteSeer 8–15 Structure).
- 🟡 WARN FG-Caption-Detail: bold is not defined ("best per column within each dataset").
- 🔵 INFO: the CiteSeer shares `21\% & 22\% & 27\% & 20\% & 9\% & 3\%` sum to 102% because of rounding.
- 🟡 WARN caption consistency: the caption says "Table~\ref{tab:main_results} splits and 500 random negatives", but several Overall values differ from Table 1 and Table 6. PubMed fused is `0.455` against 0.472, and PubMed structure `0.352` against 0.362. CiteSeer structure is `0.313` against 0.322 in Table 1 and 0.310 in Table 6. Cora text is `0.342` against 0.341. If pooling (or a different edge cap) explains the gap, say so in the caption.
- 🟢 PASS caption claims: structure beats text from about $d_u$ = 4 (Cora, CiteSeer), 8 (PubMed) and 16 (WikiCS). Fused trails text in the low-degree buckets.

### tab9_degree_matched.tex (Table 9, single column)

- 🟢 PASS FG-Table-Lines: `{lrrrr}`.
- 🔵 INFO FG-Table-Spacing: the resize is about 1.0 (≈8 pt) with default spacing.
- 🟡 WARN FG-Table-Width: every cell packs two numbers (`0.150 / 0.095`), which makes values hard to compare down a column. Fix: use two sub-columns, Random and Matched, under each method, or a `table*`.
- 🟡 WARN FG-Table-Bold: bold is applied only to the matched value, as in `0.593 / \textbf{0.595}`. The best random value in every row (Fused: 0.593, 0.700, 0.670, 0.618) is not bolded. Fix: bold the best in both halves, or say in the caption that bold marks the best matched-negative score.
- 🟡 WARN FG-Caption-Detail: the caption does not state the number of seeds, and bold is not defined.
- 🟡 WARN caption consistency: some values differ from the same cells in Tables 10, 12 and 14 (SBERT, 100 matched negatives). WikiCS fused matched is `0.618 / \textbf{0.560}` here and 0.563 elsewhere. CiteSeer text is `0.648 / 0.618` against 0.617 in Table 10. CiteSeer popularity matched is `0.132 / 0.064` against 0.065 in Table 10's "Degree only". Fix: use one run.

### tab10_gate_ablation.tex (Table 10, `table*`)

- 🟢 PASS FG-Table-Lines: `{llrrrrrrrrrrc}`.
- 🔵 INFO FG-Table-Spacing: the natural width is about 443 pt, so `\resizebox{\textwidth}` enlarges the table about 1.10× (≈8.8 pt) above the other full-width tables (8 pt). Fix: remove `\resizebox` so the font size matches across tables. Default spacing.
- 🟡 WARN FG-Table-Width: the header `Structure` labels a column of encoder names (`SIGReg-JEPA`, `Spectral-PPR`), while Tables 1, 6 and 8 use "Structure" for the structure-only score. Rename it "Encoder" or "Structural encoder". The headers are right-aligned.
- 🟢 PASS FG-Table-Bold: I checked all 21 bold cells. Each is the best per row within its negative-set group, and the tie `\textbf{0.397} & \textbf{0.397}` (Cora SIGReg) is bolded on both sides.
- 🟡 WARN FG-Caption-Detail: bold is not defined ("best per row within each candidate set").
- 🔴 FAIL caption/content consistency: "A fixed weight with a popularity prior beats the gate in 2 of 20" does not match the table. Five cells have fixed $w$ + prior > gate: the two named (WikiCS and BookHis Spectral-PPR, random) plus WikiCS Spectral-PPR matched (`0.601 & 0.599`), BookHis SIGReg-JEPA matched (`0.496 & 0.493`) and BookHis Spectral-PPR matched (`0.521 & 0.518`). Likewise, "adding the same prior to the gate beats it in 18 of 20 and ties in 2" does not match. The table shows 18 wins, 1 exact tie (Cora SIGReg random, 0.397) and 1 loss (CiteSeer SIGReg random, `\textbf{0.483} & 0.481`). The counts are presumably by the 95% bootstrap. Fix: say "significantly beats" or "ties (interval includes zero)", and mark the significant cells with $^{*}$ as Table 13 does.

### tab11_webkb_signed.tex (Table 11, single column)

- 🟢 PASS FG-Table-Lines: `{lrrrrrr}`. The `|` characters are only in `$|\lambda|$`.
- 🟡 WARN FG-Table-Spacing: `\resizebox{\columnwidth}` scales the table by about 0.70, to roughly 5.6 pt, mostly because of the ± cells and labels like `Largest $|\lambda|$, $P_S$ (signed, \method)`. Fix: move the stds into the caption or move the table to `table*`.
- 🟡 WARN FG-Table-Width: the Fused columns (`0.249 $\pm$ 0.073`) are much wider than the Struct. columns (`0.239`).
- 🔵 INFO FG-Table-Bold: there is no bold. That is allowed, though bolding the best row would match the other tables.
- 🟡 WARN FG-Caption-Detail: `--` (not applicable) and $\lambda$ (adjacency eigenvalue) are not defined. The caption claims "does not raise ROC-AUC consistently", but the table has no ROC-AUC. Point to where it is shown, or drop the claim.
- 🟡 WARN caption consistency: the signed \method row (`0.306 $\pm$ 0.107 & 0.263 & 0.226 $\pm$ 0.072 & 0.195 & 0.322 $\pm$ 0.086 & 0.249`) differs from the same configuration in Table 2 (fused 0.304, 0.232, 0.322) and Table 5 (structure 0.263, 0.198, 0.255).
- 🟢 PASS caption claims: signed beats unsigned on fused MRR on all three graphs, and magnitude ordering without $P_S$ hurts.

### tab12_deal.tex (Table 12, `table*`)

- 🟢 PASS FG-Table-Lines: `{lrrrrrrrrrrrr}`.
- 🔵 INFO FG-Table-Spacing: default spacing and 8 pt, no resize, about 416 pt.
- 🟡 WARN FG-Table-Width: the headers are right-aligned.
- 🟢 PASS FG-Table-Bold: I checked all 10 bold cells. Each is the best per row in its candidate group (for example WikiCS matched `\textbf{0.599}`, Spectral).
- 🟡 WARN FG-Caption-Detail: bold is not defined. "The last two columns are \method's fused scores" should say "the last two columns of each group", since both halves end with SIGReg and Spectral.
- 🔴 FAIL caption/content consistency: CiteSeer Spectral fused is `0.478` (random) and `0.665` (matched) here. Tables 1, 6 and 10 give 0.483 for random, Table 10 gives 0.667 for matched, and Table 14 gives 0.482. All these captions claim identical splits and candidates, so at least one table has the wrong number. The other Spectral and SIGReg cells match Table 10.

### tab13_gate_candidates.tex (Table 13, `table*`)

- 🟢 PASS FG-Table-Lines: `{llrrrrrrrrrc}`.
- 🔵 INFO FG-Table-Spacing: the resize enlarges the table slightly (about 1.04×). Default spacing.
- 🟡 WARN FG-Table-Width: the group header `Gate $-$ (full ranking)` reads as "gate minus full ranking". Rename it "Gate $-$ other rule (full ranking)". The header `Structure` holds encoder names again (see tab10). The headers are right-aligned.
- 🟢 PASS FG-Table-Bold: there is no bold. Significance is marked with $^{*}$, which the caption defines.
- 🟢 PASS FG-Caption-Detail: the candidate sets, per-degree logistic and $^{*}$ are defined. "All 30 random, matched and full-ranking cases" is correct (every value is positive and starred). "Ties in 7 of 10" for exact-degree candidates is correct (7 unstarred). The Full deltas agree with the left block within rounding.
- 🔵 INFO: `Exact-degree coverage` appears only on each dataset's first row. Say "per dataset" in the caption.

### tab14_leap.tex (Table 14, `table*`)

- 🟢 PASS FG-Table-Lines: `{lrrrrrrrrrrrrrr}`.
- 🔵 INFO FG-Table-Spacing: the resize is about 1.03, roughly 8 pt. Default spacing.
- 🟡 WARN FG-Table-Width: the headers are right-aligned, and the `$^{+}$`/`$^{-}$` superscripts shift the numbers in right-aligned columns out of line.
- 🟢 PASS FG-Table-Bold: I checked all 10 bold cells. Each is the best per row in its candidate group.
- 🟢 PASS markers: every $^{+}$/$^{-}$ points the right way against LEAP + fixed $w$ (for example `0.408$^{-}$` < 0.449, `0.576$^{+}$` > 0.554).
- 🟡 WARN FG-Caption-Detail: bold is not defined. "The last two columns" has the same issue as tab12.
- 🟡 WARN consistency: CiteSeer Spectral random is `0.482`, which disagrees with 0.483 (Tables 1, 6, 10) and 0.478 (Table 12). See tab12.

### tab15_chrono_arxiv.tex (Table 15, single column)

- 🟢 PASS FG-Table-Lines: `{lcccc}`.
- 🔵 INFO FG-Table-Spacing: 8 pt with no resize, about 217 pt in 234 pt. Default spacing, and the tall table might benefit from 1.05.
- 🟢 PASS FG-Table-Width: the columns are centered (`c`), with one-word headers and same-width numbers.
- 🟢 PASS FG-Table-Bold: each of the 4 bold cells is its column's maximum over all 19 rows (0.697, 0.665, 0.754, 0.120).
- 🔵 INFO FG-Caption-Detail: bold (best per column) is not defined.
- 🟡 WARN caption/content consistency: "We run the baselines with random and degree-matched candidates only" does not match the two-tower rows, which have no matched result (`Two-tower & 0.566 & -- & -- & --`). Fix: "two-tower with random candidates only; DEAL and LEAP with random and matched". The row `LEAP + gate$_{\text{wide}}$` uses a subscript defined only in Table 14's caption; define it here too. `--` is not defined explicitly.

---

### Counts

- 🔴 FAIL: 4. tab4 font ≈5.2 pt; tab6 font ≈4.8 pt with ≈3.6 pt parentheticals; tab10 caption counts "2 of 20" and "18 of 20 ... ties in 2" do not match the printed numbers; CiteSeer Spectral fused is 0.478 in tab12, 0.482 in tab14 and 0.483 elsewhere.
- 🟡 WARN: 41
- 🟢 PASS: 42, including the 3 checks that pass across all tables (no vertical lines, captions above as ICML requires, no bold rows or headers)
- 🔵 INFO: 19


## B14 — G.5 numeric accuracy (prose vs. tables)

Source: `paper/main.tex` + `paper/tables/*.tex`. Every value below was computed by hand from the table cells, using rounded table values. "Gate − fixed" etc. are differences of the printed 3-decimal values.

Summary: 🔴 5 · 🟡 22 · 🟢 ~95 · 🔵 ~35

---

### Abstract

- 🟢 `this degree gate beats the best constant mixing weight on five text-attributed graphs, also with degree-matched negatives`: Tab10 Gate > Fixed w in all 20 cells (smallest gap 0.007).
- 🟢 `and when each new node ranks all observed nodes`: Tab13 Full column is starred and positive in all 10 rows.
- 🟢 `on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20`: Tab15 SIGReg gate − fixed = +0.057/+0.018/+0.006/+0.015, Spectral +0.037/+0.005/+0.002/+0.007. Spectral ties on exact-degree (prose says so in §4). PASS, but note that "beats" in the abstract covers a tie.
- 🟢 `Most of its gain comes from ranking existing nodes of different degrees against each other`: Tab13 Exact column has only 3 of 10 starred.
- 🟢 `the gate also improves a supervised two-tower model and DEAL over their best constant weight`: Tab6 Fused (degree) > Fused (fixed w) on 7/7 rows. Tab12 + gate > + fixed w on 10/10 cells numerically (the smallest gaps, +0.002 and +0.003, are the ties the text reports).
- 🟢 `but it does not help LEAP`: Tab14 has 2 wins, 4 ties, 4 losses.
- 🟢 `PGJ beats text cosine on all 16 configurations`: Tab1 has 16 public rows, and both fused variants are above text cosine in each.
- 🟢 `and LEAP on all five graphs`: Tab14 min(PGJ) − max(LEAP fusions) ≥ 0.011 in every cell.
- 🟡 `trains 4 to 20 times faster than a tuned two-tower model on the three larger graphs`: Tab7 two-tower (best setting) / Spectral-PPR gives PubMed 33.6/8.4 = 4.0, WikiCS 125.4/6.1 = **20.6**, BookHis 129.3/12.0 = 10.8. The upper end rounds to 21; write "4 to 21" or "about 4 to 20".
- 🟡 `Link-supervised structure scores higher there`: mostly true, but not in every cell. Tab6 WikiCS LLM2Vec: Spectral-PPR fused **0.564** > two-tower fused (degree) 0.557. Tab12 WikiCS matched: Spectral **0.599** ≥ DEAL + gate 0.598.
- 🟡 `on arXiv a text-plus-popularity score and LEAP and DEAL fused with text all beat PGJ`: they beat **gated PGJ without the prior** (Tab15: 0.658/0.603 random, 0.629/0.622 matched). PGJ gate + prior (0.689/0.697 random, 0.665/0.661 matched) beats text + prior (0.675/0.634), DEAL + gate (0.685/0.642), and LEAP + fixed w (0.670/0.661; it ties LEAP's 0.661 for Spectral matched). Say "gated PGJ" or "PGJ without a popularity prior".

### Introduction

- 🟡 `(0.006 to 0.057 Mean Reciprocal Rank, MRR)`: Tab10 Gate − Fixed w, smallest gaps: PubMed matched 0.610−0.603 = 0.007 and 0.618−0.611 = 0.007, BookHis Spectral matched 0.518−0.511 = 0.007. Largest: PubMed Spectral random 0.477−0.420 = 0.057. Tab10 therefore gives 0.007 to 0.057. Tab13 "Matched" gives +0.006 for BookHis Spectral, so the two tables round differently. Pick one source (also in §4 `by 0.006 to 0.057 MRR`).
- 🔵 `it never loses to a constant weight plus an explicit popularity prior (6 wins, 4 ties`: Tab10 matched, Gate − (Fixed w + prior): Cora +0.020/+0.023, CiteSeer +0.027/+0.020, PubMed +0.004/+0.001, WikiCS +0.015/**−0.002**, BookHis **−0.003/−0.003**. The gate is numerically below in 3 cells, so "never loses" depends on bootstrap intervals that are not shown. Win/tie split is plausible (ties = PubMed Spec, WikiCS Spec, BookHis ×2).
- 🟢 `with candidates of one degree it mostly ties the constant weight`: Tab13 Exact, 7/10 unstarred.
- 🟢 `on all seven configurations we test`: Tab6 has 7 rows, all with degree > fixed.
- 🔵 `for DEAL it beats the best constant weight in 8 of 10 graph and negative-set combinations and ties in 2`: Tab12 + gate − + fixed w = .037 .046 .049 .010 .015 / .032 .035 .008 **.002 .003**. Consistent; the tie calls need the CIs.
- 🟢 `for LEAP ... it wins in only 2 of 10 and loses in 4`: Tab14 has + markers on Cora/CiteSeer matched and − markers on PubMed/WikiCS/BookHis random and BookHis matched.
- 🟢 `\method beats text cosine on all 16 public TAG configurations, a supervised MLP and bad-view SSL on every row`: Tab1 max(fused) > Sup-MLP and > BadView in all 18 rows.
- 🟢 `LEAP on every graph with or without text fusion`: see the §4 LEAP checks.
- 🟡 `trains 4 to 20 times faster than the tuned two-tower on the three larger graphs`: same as the abstract (WikiCS is 20.6×).
- 🟢 `43 to 59 times faster than LEAP on all six graphs`: Tab7 LEAP/Spectral = 49.8, 43.4, 46.2, 59.1, 53.2, 43.3.
- 🟡 `but popularity alone beats gated \method with random negatives`: Tab15 has no popularity-only row. The 0.675 row is "Text + degree prior", so this is text plus popularity, not popularity alone. §4 words it correctly (`Text cosine plus a $\log(1+d_u)$ prior alone scores 0.675`).
- 🟢 `and LEAP and DEAL with text fusion beat it`: 0.670/0.661 and 0.685/0.642 versus gated 0.658/0.629 (SIGReg) and 0.603/0.622 (Spectral).
- 🟡 `structure-only \method trails text cosine on every Cora and CiteSeer row`: Tab1 Cora Platonic-Wiki-BERT has structure **0.131** (SIGReg) and **0.115** (Spectral), both above text 0.103. Add "public", as the Tab1 caption does.
- 🟡 `with the same gate the two-tower model and DEAL score higher than \method on PubMed, WikiCS and BookHis`: not in every cell. On WikiCS LLM2Vec, Spectral-PPR fused 0.564 > two-tower 0.557 (Tab6). On WikiCS matched, Spectral 0.599 vs DEAL + gate 0.598 (Tab12).
- 🟢 `overtakes text above roughly 4 to 16 of them, depending on the graph`: Tab8 crossover is at the 4–7 bucket (Cora, CiteSeer), 8–15 (PubMed) and 16+ (WikiCS).
- 🟢 `With degree-matched negatives, fused scoring still beats text on all four graphs we test`: Tab9 matched fused 0.595/0.679/0.610/0.560 vs text 0.518/0.618/0.570/0.377.
- 🔵 `Pearson $r = 0.926$ across 60 configurations; $r = 0.812$ without the bad-view baseline`: figure only, no table. The counts are consistent: 20 dataset–encoder pairs (18 Tab1 rows + PWB on CiteSeer and PubMed) × 3 structural encoders = 60, and 40 without BadView.
- 🟢 `lifts MRR by 39\% to 69\%`: Tab2 fused / earlier structure: 0.304/0.217 = +40.1%, 0.232/0.167 = +38.9%, 0.322/0.191 = +68.6%.
- 🟢 `(19\% to 34\% when both use structure only)`: Tab5 PGJ / Tab2 earlier: 0.263/0.217 = +21.2%, 0.198/0.167 = +18.6%, 0.255/0.191 = +33.5%.
- 🔵 `3.1\% paired anchors suffice to beat text cosine on WikiCS`: the arithmetic holds (256/(0.7·11,701) = 3.13%). The MRR claim is figure-only.
- 🟡 `transfers zero-shot across disjoint graphs with up to 98.7\% retention`: Tab3 Ret. shows 99%. From the printed MRRs, 0.409/0.413 = 99.0%, and the interval allowed by rounding is [98.8%, 99.3%], so 98.7% cannot come from the table means. It may be a mean of per-seed ratios; if so, state that or use 99%. G.5 also applies: §4 calls this a negative result (raw text beats Q_src on all six pairs), while the intro presents it as a positive finding.

### Method §3 (numbers in prose)

- 🔵 `mean observed degree 25.1`: 2·103,677/(0.7·11,701) = 25.3 from Tab7. Close; the definition may differ (for example, per-split means).
- 🔵 `mean degree 1.7 to 3.1`: from Tab7 with 70% observed nodes, Cora = 2.80, CiteSeer = 1.80, PubMed = 3.18 (so about 1.8 to 3.2). This can't be pinned down without exact observed-node counts. Check the definition.
- 🔵 `8\% to 20\% of observed nodes become isolated`: not in the tables.

### §4.1 Setup

- 🟡 `BookHis (41,551 nodes, 179,287 undirected edges)` vs Tab7 `41{,}551 / 124{,}490` observed edges: a 70% node split should keep about 0.7² ≈ 49% of edges. The other graphs keep 47–50% (Cora 2,654/5,278 = 0.50, CiteSeer 0.47, PubMed 0.50, WikiCS 0.48), but BookHis keeps **69%**. Either the total edge count or the observed count may be wrong, or the edges are counted differently. Check.
- 🟢 Homophily values (0.196, 0.131, 0.108, 0.380) match the Tab2 labels (0.20, 0.13, 0.11, 0.38).
- 🟢 `On seven representative rows`: Tab6 has 7 rows.

### §4.2 Main results

- 🟢 `The better fused score beats text cosine, Sup-MLP-Link and BadView-SSL on every row`: Tab1, all 18 rows.
- 🟢 Tab1 caption `each fused variant alone also beats text cosine on every row (smallest margin 0.045, CiteSeer SBERT)`: 0.483 − 0.438 = 0.045 is the minimum over all 36 fused cells.
- 🟡 Tab1 caption `structure-only scores trail text cosine on every public Cora and CiteSeer row and on PubMed SBERT`: the list is incomplete. PubMed RoBERTa Spectral-PPR structure **0.338** < text 0.377 also trails.
- 🟡 `On dense WikiCS, structure alone already beats both text cosine and Sup-MLP-Link`: true for the 4 public rows. On WikiCS Platonic-Wiki-BERT, SIGReg structure 0.150 < Sup-MLP 0.208. Add "public" or "on every public row".
- 🔵 `GraphSAGE-ColdStart collapses to 0.110 MRR on SBERT (and Text-kNN-Struct lags on sparse Cora at 0.289)`: not in any table.
- 🟢 `Fusion raises WikiCS LLM2Vec further to 0.564 MRR`: Tab1 Spectral fused 0.564. 🔵 `(0.962 ROC-AUC)` is not in the tables.
- 🟢 `WikiCS OpenAI emb-3 to 0.545 MRR`: Tab1 0.545.
- 🟢 `0.369 and 0.307 versus 0.461 on CiteSeer OpenAI emb-3`: Tab1.
- 🟢 `structure-only MRR on 14 of 16 rows`: SIGReg is below Spectral only on WikiCS LLM2Vec (0.495 < 0.505) and WikiCS OpenAI (0.497 < 0.498).
- 🟢 `in fused MRR on 8 of 16 rows`: SIGReg ≥ Spectral on Cora OpenAI and RoBERTa (tie 0.416), CiteSeer ×4 (RoBERTa tie 0.496), BookHis ×2, which makes 8.
- 🟢 `leads in structure-only MRR on all five PubMed and BookHis configurations`: 0.402/0.350, 0.391/0.338, 0.362/0.313, 0.401/0.397, 0.361/0.352.
- 🟢 `0.511 versus 0.503 on RoBERTa, 0.461 versus 0.450 on SBERT`: Tab1.
- 🔵 `Mutual-10NN alignment drops to 0.074 to 0.168`: not in a table.
- 🟢 `fused scoring beats text cosine everywhere and beats Sup-MLP-Link on WikiCS and Cora`: PWB rows give 0.304 > 0.208 and 0.165 > 0.156.
- 🔵 `(0.224 versus 0.218)`: from the extended sweep, not in a table.
- 🟡 Fig.~4 caption `structure alone trails text cosine on the sparse citation graphs`: §3 counts PubMed among the sparse citation graphs, and on PubMed LLM2Vec and RoBERTa SIGReg structure (0.402, 0.391) beats text (0.314, 0.377). This holds only for Cora and CiteSeer, unless the panel's PubMed encoder is SBERT.

### §4.3 Gate across structural scores (two-tower)

- 🟢 `The tuned tower beats every structure-only score, including dense WikiCS (0.440 versus 0.428 on SBERT, 0.516 versus 0.495 on LLM2Vec) and sparse CiteSeer (0.458 versus 0.310 on SBERT)`: Tab6 Alone > Structure on 7/7 rows, and also above Tab1 Spectral structure.
- 🟢 `Degree-adaptive weighting helps the tower on every row (for example, 0.438 to 0.475 on WikiCS SBERT and 0.516 to 0.557 on WikiCS LLM2Vec)`: Tab6.
- 🟢 `PubMed (0.496 versus 0.472), both WikiCS rows (0.475 versus 0.456, 0.557 versus 0.522) and BookHis (0.484 versus 0.461)`: Tab6.
- 🟢 `on WikiCS it also has higher Hits@10 and ROC-AUC`: 0.679/0.942 vs 0.646/0.920, and 0.758/0.967 vs 0.710/0.945.
- 🟡 `stays ahead on Cora and CiteSeer by 0.005 to 0.014 MRR`: Tab6 gives Cora 0.397 − 0.384 = **0.013**, CiteSeer SBERT 0.005, CiteSeer OpenAI 0.010. The table maximum is 0.013. "Within 0.014" (Tab6 caption, Fig.~4, Limitations) is still true, but "by … to 0.014" is not supported by the printed values.
- 🔵 `which is within one to two seed standard deviations`: the stds are not shown in Tab6.
- 🟢 `Fused Spectral-PPR has the best MRR on three of the seven rows (Cora, CiteSeer SBERT and WikiCS LLM2Vec)`: 0.402, 0.483 (tied with SIGReg 0.483; both bold) and 0.564. Note that CiteSeer is a tie.
- 🟢 `(by 0.019, 0.009 and 0.034)`: 0.496−0.477, 0.475−0.466, 0.484−0.450.
- 🔵 Cross-table: Tab6 SIGReg values differ from Tab1 (Cora structure 0.287 vs 0.284, CiteSeer SBERT 0.310 vs 0.322, fused 0.483 vs 0.486, CiteSeer OpenAI fused 0.518 vs 0.521, WikiCS SBERT fused 0.456 vs 0.458). The caption explains the rerun, so this is not an error, but prose comparing with Tab1 should use matching values.

### §4.3 Is the degree gate needed? (Tab10)

- 🟢 `the gate rows reproduce Table~\ref{tab:main_results} to within 0.004 MRR`: the largest gap is Cora SIGReg, 0.401 − 0.397 = 0.004.
- 🟡 `by 0.006 to 0.057 MRR`: Tab10 gives 0.007 to 0.057 (see the intro item).
- 🔵 `the 95\% paired bootstrap interval over test edges excludes zero in all 20 cases`: the CIs are not shown.
- 🟢 `it beats the gate for Spectral-PPR on the two densest graphs, WikiCS and BookHis (by 0.031 and 0.027 MRR)`: 0.497 − 0.466 = 0.031 and 0.477 − 0.450 = 0.027. These are the only 2 random cells where fixed + prior > gate (caption `2 of 20` ✓).
- 🟢 `where ranking by degree alone reaches only 0.043 to 0.095 MRR`: Tab10 matched degree-only values are 0.095, 0.065, 0.043, 0.052, 0.048.
- 🔵 `(6 wins and 4 ties for the gate)`: see the intro item; 3 of the 4 "ties" have the gate numerically below.
- 🔵 `the gate beats the fixed weight in 18 of 20 cases and ties in 2`: Gate + prior > Fixed + prior numerically in all 20 cells. The smallest gaps are WikiCS SIGReg random (+0.004) and WikiCS Spectral matched (+0.001), which are the plausible ties. Needs the CIs.
- 🟢 `Spectral-PPR on WikiCS rises from 0.466 to 0.506` and `(0.599 to 0.602)`: Tab10.
- 🔵 `69.3 versus 93.3 on WikiCS`: not in a table.

### §4.3 Where the gate's gain comes from (Tab13)

- 🟢 Caption `beats a fixed weight in all 30 random, matched and full-ranking cases`: all 30 cells are starred and positive.
- 🟢 `on all ten graph and encoder pairs (by 0.010 to 0.061 MRR)`: Full column min is +0.010 (BookHis SIGReg) and max is +0.061 (WikiCS Spectral). The left-panel differences agree to within ±0.001.
- 🟢 `a fixed weight barely moves MRR from text cosine on Cora, CiteSeer and BookHis ($-0.004$ to $+0.007$)`: fixed − text = −0.004, +0.003, −0.004, −0.001, +0.007, −0.001.
- 🔵 `never more than 0.3 percentage points above ... (for example, 2.1\% versus 8.9\% on Cora and 85.9\% versus 85.6\% on WikiCS)`: not in a table. The arithmetic of the example holds (85.9 − 85.6 = 0.3).
- 🟢 `it ties a fixed weight in 7 of 10 cases. It wins only on WikiCS, where just 12\% ... and for Spectral-PPR on BookHis`: Exact starred = WikiCS ×2 and BookHis Spectral; coverage is 12%.
- 🔵 `rises only from between 0.21 and 0.46 at degree 1 to between 0.40 and 0.57 ... from between 0.05 and 0.11 to between 0.71 and 0.90`: not in a table.
- 🟢 `the gate is ahead in 7 of 10 cases and behind in 1`: Per-degree logistic starred + = Cora Spec, CiteSeer ×2, WikiCS ×2, BookHis ×2 (7); starred − = PubMed Spec (1).
- 🟢 `ties the gate on BookHis and for Spectral-PPR on PubMed, and beats it for Spectral-PPR on WikiCS (by 0.007)`: Fixed w + prior column: +0.002, −0.004, −0.002 unstarred; −0.007*.

### §4.3 DEAL (Tab12)

- 🟡 `(by 0.013 to 0.031 MRR; Spectral-PPR ties it on CiteSeer)`: PGJ − DEAL (random): Cora 0.026/0.031, PubMed 0.017/0.022, CiteSeer SIGReg 0.483 − 0.471 = **0.012**. The table gives 0.012 to 0.031.
- 🟡 `loses on the two densest graphs, WikiCS and BookHis (by 0.016 to 0.046)`: WikiCS 0.026/0.016, BookHis 0.495 − 0.461 = 0.034 and 0.495 − 0.450 = **0.045**. The table gives 0.016 to 0.045.
- 🟢 `with degree-matched negatives it also loses on PubMed, and only Spectral-PPR on WikiCS ties DEAL`: PubMed 0.610/0.618 < 0.630. WikiCS Spectral 0.599 vs 0.594 (+0.005, tie per CI); every other matched cell is a clear win or loss.
- 🟢 `improves on DEAL's own score on every graph under both kinds of negatives (by 0.004 to 0.056)`: gate − DEAL = .035 .033 .056 .010 .020 / .039 .047 .016 .004 .007.
- 🟢 `changes DEAL's MRR by only $-0.013$ to $+0.012$`: fixed − DEAL = −.002 −.013 +.007 .000 +.005 / +.007 +.012 +.008 +.002 +.004.
- 🟢 `beats that constant weight in 8 of 10 cases (by up to 0.049)`: max is PubMed random 0.511 − 0.462 = 0.049. 🔵 The ties (+0.002, +0.003) need the CIs.
- 🔵 `DEAL with the gate beats both \method variants in 17 of 20 ... and ties in the other 3`: DEAL + gate − PGJ is positive in 19 of 20 cells (WikiCS matched Spectral −0.001). The smallest gaps are Cora random Spec +0.004, Cora matched SIGReg +0.003 and WikiCS matched Spec −0.001, which are plausible ties. Needs the CIs.
- 🟡 Cross-table: CiteSeer Spectral random is **0.478** in Tab12 but 0.483 in Tab1 and Tab10 and 0.482 in Tab14; CiteSeer Spectral matched is 0.665 in Tab12 vs 0.667 in Tab10 and Tab14. The caption says identical splits and candidates, so the same PGJ cell should match.

### §4.3 LEAP (Tab14)

- 🟢 `LEAP scores below text cosine on Cora, CiteSeer and PubMed under both kinds of negatives, above it on WikiCS, and on BookHis above it only with random negatives`: all 10 cells check out.
- 🟢 `both \method variants beat it on every graph (by 0.10 to 0.33 MRR`: PGJ − LEAP, min WikiCS SIGReg random 0.456 − 0.357 = 0.099, max CiteSeer SIGReg matched 0.679 − 0.347 = 0.332.
- 🟢 `helps it on every graph (by 0.04 to 0.28)`: fixed w − LEAP = .154 .272 .132 .041 .103 / .132 .282 .140 .044 .105.
- 🟢 `still score higher than every LEAP fusion on every graph (by 0.011 to 0.086)`: min PubMed SIGReg matched 0.610 − 0.599 = 0.011, max WikiCS Spectral matched 0.599 − 0.513 = 0.086.
- 🟢 `wins in 2 of 10 ..., ties in 4 and loses in 4`: from the +/− markers.
- 🟡 `by 0.015 to 0.047: with random negatives on PubMed, WikiCS and BookHis, and with degree-matched negatives on BookHis`: losses are 0.449−0.408 = 0.041, 0.398−0.369 = 0.029, 0.438−0.391 = 0.047, 0.476−0.462 = **0.014**. The table gives 0.014 to 0.047.
- 🟢 `extending the grid to 500 gives 4 wins, 2 ties and 4 losses, with the same four losses`: the gate_wide markers have + on Cora, CiteSeer, PubMed and WikiCS matched, and − on PubMed, WikiCS and BookHis random and BookHis matched.
- 🔵 `Its selected $\tau_0$ is 20 ... on every split`: not in the table.

### §4.3 Chronological arXiv (Tab15)

- 🔵 `($-0.003$ for SIGReg-JEPA, $-0.020$ for Spectral-PPR)` (narrow grid): not in Tab15.
- 🟡 `($+0.058$ random, $+0.018$ matched, $+0.006$ exact-degree, $+0.015$ full ranking)`: Tab15 gives 0.658 − 0.601 = **0.057**; matched 0.018 ✓, exact 0.006 ✓, full 0.015 ✓. This is rounding only, but the table gives 0.057.
- 🔵 `for Spectral-PPR under three, tying with exact-degree`: +0.037, +0.005, +0.002 (tie), +0.007. Calling +0.005 a win needs the CIs.
- 🟢 `0.675 with random negatives, above both gated \method variants (0.658 and 0.603)`.
- 🟢 `a constant weight plus the prior beats the gate on every candidate set but exact-degree`: SIGReg 0.685 > 0.658, 0.649 > 0.629, 0.120 > 0.105 (exact 0.754 vs 0.753 is a tie); Spectral 0.688 > 0.603, 0.652 > 0.622, 0.119 > 0.088 (exact 0.750 = 0.750).
- 🟢 `(0.689 and 0.697 random, 0.665 and 0.661 matched)` and `(by 0.016 and 0.009)`: 0.665 − 0.649 and 0.661 − 0.652. `but not under full ranking`: 0.109 < 0.120 and 0.114 < 0.119 ✓.
- 🟢 `LEAP ... (0.670 random, 0.661 matched) and DEAL with the gate (0.685, 0.642) both beat gated \method under both candidate sets`.
- 🟡 `though not \method with the gate and the prior`: Spectral gate + prior matched is 0.661, exactly equal to LEAP + fixed w (0.661), and SIGReg gate + prior random is 0.689 vs DEAL + gate 0.685 (+0.004). Say "matches or beats".
- 🟢 `helps DEAL ($+0.055$ random, $+0.014$ matched over a constant weight)`: 0.685 − 0.630 and 0.642 − 0.628.
- 🟢 `(0.584 versus 0.586)`: Tab15 two-tower.
- 🟢 The caption's node and edge counts (369,033 edges) match Tab7. 🔵 `90{,}941 nodes`, `48{,}603`, `53\%`, `selected: 50 on every seed` and `at most 0.011` cannot be checked from the tables.

### §4.3 Training cost (Tab7)

- 🟢 `which has 39 to 52 times more observed edges`: 103,677/2,654 = 39.1 and 103,677/2,002 = 51.8.
- 🟢 `takes 125\,s` (125.4), `(13.0\,s)`, `(6.1\,s)`.
- 🟢 `34\,s and 129\,s, against 8.4\,s and 12.0\,s ... 26\,s and 91\,s`: 33.6, 129.3, 26.2, 90.7.
- 🟢 `takes 114 to 494\,s on the three larger graphs`: 113.7, 494.4, 464.9.
- 🟢 `(3.72M on BookHis versus 0.53M for the tower)`: 525K.
- 🟢 `comes within 0.009 MRR of the degree-fused tower or exceeds it`: Tab6 WikiCS SBERT 0.475 − 0.466 = 0.009; LLM2Vec 0.564 > 0.557.
- 🟢 `about 20 times less training time ... (80 times less than its full search)`: 20.6× and 494.4/6.1 = 81.0×.
- 🟢 `4 and 11 times faster but trails the fused tower by 0.019 and 0.034 MRR`: 4.0×, 10.8×; Tab6 0.496 − 0.477 and 0.484 − 0.450.
- 🟢 `trains in 6 to 58\,s on the five graphs`: 5.9 to 58.1.
- 🟢 `1.4 to 6.1 times as long as Spectral-PPR`: 2.81, 3.79, 1.42, 6.15, 4.84.
- 🟢 `less than the tower on the three larger graphs`: 11.9 < 33.6, 37.5 < 125.4, 58.1 < 129.3.
- 🟢 `3{,}925 to 10{,}000 epochs`: Tab7 epoch rows, minimum CiteSeer 3,925.
- 🟢 `takes 83 to 639\,s` (82.5 to 638.9; the five graphs).
- 🟢 `43 to 59 times as long as Spectral-PPR on every graph`: 43.3 to 59.1, arXiv included.
- 🟢 `Spectral-PPR takes 39\,s, against 70\,s ..., 190\,s ... and 1{,}684\,s`: 38.9, 69.9, 190.4, 1684.0.
- 🟢 `SIGReg-JEPA takes 297\,s there, longer than the tower or DEAL, and stores 11.6M parameters`: 296.5, 11.64M.

### §4.4 Degree breakdown (Tab8, Tab9)

- 🟢 `(MRR at most 0.019 ...)`: d_u = 0 structure values are 0.010, 0.007, 0.019, 0.006.
- 🟢 `overtaking text cosine at about 4 observed edges on Cora and CiteSeer, 8 on PubMed and 16 on WikiCS` (also in the caption): Cora 0.381 > 0.335 at 4–7; CiteSeer 0.454 > 0.345 at 4–7; PubMed 0.491 > 0.367 at 8–15; WikiCS 0.496 > 0.228 at 16+.
- 🟢 `weakest on hubs (0.109 on Cora at $d_u \geq 16$)`: the 16+ bucket is the lowest text value on every graph.
- 🟢 `60\% of Cora and 70\% of CiteSeer test edges have $d_u \leq 3$, ... 86\% of WikiCS`: 10+17+33 = 60, 21+22+27 = 70, 86.
- 🟢 `fused scoring trails text cosine in the low-degree buckets of every graph`.
- 🔴 `by up to 0.11 MRR on WikiCS ($d_u$ from 8 to 15: 0.133 versus 0.245)`: 0.245 − 0.133 = 0.112, but the largest WikiCS gap in Tab8 is at **d_u = 0: 0.377 − 0.259 = 0.118**. "Up to 0.11" understates the maximum, and the bucket named is not the largest. Write "by up to 0.12 (d_u = 0: 0.259 versus 0.377)", or say "0.11 at d_u 8–15".
- 🔴 `(for example, 0.139 to 0.225 MRR for WikiCS edges with $d_u$ from 8 to 15)`: Tab8 gives fused WikiCS 8–15 = **0.133**, not 0.139, and the text says the experiment uses the same splits, SBERT and SIGReg-JEPA. Align the baseline with Tab8, or explain the different run.
- 🔵 `overall MRR falls on all four graphs under random negatives (by 0.021 to 0.058)` and `$-0.019$ to $+0.014$ ... $-0.010$ to $+0.023$`: not in the tables.
- 🟢 `(ranking by degree falls to 0.043 to 0.095 MRR)`: Tab9 matched popularity values are 0.095, 0.064, 0.043, 0.052.
- 🔵 `except two small WikiCS buckets ($d_u = 1$ and 2 to 3, by at most 0.004)`: there is no per-bucket matched table.
- 🟢 `it stays above text overall on all four graphs` / Tab9 caption `fused scoring stays above text on every graph`: holds for random and matched.
- 🟢 `structure alone falls from 0.522 to 0.409 overall`. 🔵 `(0.527 versus 0.569)` is not in a table. 🟢 `(0.512 versus 0.377)`.
- 🔵 `ranking by degree still reaches 0.689 and 0.835 MRR there`: not in a table.
- 🟡 Cross-table: Tab9 WikiCS matched fused is **0.560**, but Tab10 Gate (SIGReg matched) and Tab12 SIGReg matched both give 0.563. Tab9 CiteSeer matched popularity and text are 0.064/0.618, vs Tab10 0.065/0.617. Same setting, different numbers.
- 🟡 Cross-table: Tab8 says it uses the Tab1 splits, but its PubMed Overall gives structure **0.352** and fused **0.455**, vs Tab1/Tab6 PubMed SBERT 0.362 and 0.472 (a 0.017 gap). CiteSeer structure is 0.313 vs 0.322. If Tab8 is an older run, say so.

### §4.5 Encoder selection

- 🔵 r/ρ values (0.926, 0.846, 0.812, 0.601, 0.985, 0.991, 0.819, −0.175, 0.065) are from the figure only.
- 🟢 `which contribute only three and two text encoders`: Tab1 has 3 PubMed and 2 BookHis public encoders.
- 🔵 `(10 of 10 cases)`: 5 graphs × 2 good-view encoders = 10 is consistent; not verifiable.

### §4.6 View control (Tab4)

- 🟢 `outperforms anonymous BadView-SSL by 2.9 to 13.1$\times$`: Tab1 SIGReg structure / BadView, min BookHis SBERT 0.361/0.125 = 2.89, max Cora OpenAI 0.353/0.027 = 13.07.
- 🔴 `reproduces the full SIGReg-JEPA trainer (0.254 versus 0.255 MRR on Cora, 0.291 versus 0.299 on WikiCS)`: Tab1 SIGReg (structure) SBERT is **0.284** on Cora and **0.432** on WikiCS (Tab6: 0.287 and 0.428). The 0.255 equals Tab1's Spectral-PPR Cora SBERT structure and Tab5's Cora entry, and 0.299 appears in no table. If the reference is a different run (for example, a different aligner), name it. As written, a reader comparing with Tab1 sees the 480-step control far below the full SIGReg-JEPA on WikiCS (0.291 vs 0.432).
- 🟢 `(at most 0.039 MRR on Cora and 0.067 on WikiCS)`: AnonGCN rows.
- 🟢 `raises bad-view MRR to 0.213 on Cora and 0.292 on WikiCS`.
- 🟢 `good views score 0.200 versus 0.213 on Cora and 0.303 versus 0.292 on WikiCS`. 🔵 `varied by about 0.01 MRR` cannot be checked.
- 🟢 `leads EmbGCN + BadView by 1.2$\times$ on Cora (0.254 versus 0.213)`: 1.19×. `ties it on WikiCS (0.291 versus 0.292)`, `(0.303)` ✓.
- 🟢 `(0.126 on Cora, 0.038 on WikiCS)`.
- 🔵 `(with std 0.5, ... 0.275 versus 0.221)`: not in a table.

### §4.7 Anchor scaling

- 🟢 `256 paired anchors (3.1\% of observed nodes)`: 256/(0.7 × 11,701) = 3.13%.
- 🔵 `0.70 to 0.75`, `up to 4$\times$ higher Hits@10`: figure only.

### §4.8 Heterophilic graphs (Tab2, Tab5, Tab11)

- 🟢 `collapses Cornell ROC-AUC to 0.615`, `recovering Cornell ROC-AUC to 0.819 (0.835 for symmetric neural bilevel)`: Tab2.
- 🟢 `lifts five-seed MRR by 39\% to 69\% ... (reaching 0.304 on Wisconsin, 0.232 on Cornell, and 0.322 on Texas)`: +40.1%, +38.9%, +68.6%.
- 🟢 `improves over the earlier one by 19\% to 34\% (0.263, 0.198, and 0.255`: +21.2%, +18.6%, +33.5%.
- 🟢 `from 0.249 to 0.306 on Wisconsin, 0.189 to 0.226 on Cornell, and 0.187 to 0.322 on Texas`: Tab11.
- 🟡 Cross-table: the same signed P_S + fused configuration is 0.304/0.232/0.322 in Tab2 but **0.306/0.226**/0.322 in Tab11. Structure-only is 0.263/0.198/0.255 in Tab5 vs 0.263/**0.195/0.249** in Tab11. The paragraph quotes both sets back to back. ROC is also inconsistent: Tab2 Cornell 0.819 vs prose `0.855 versus 0.820`.
- 🔵 `in 11 of 15 seed-level comparisons`, `0.855 versus 0.820`: not in a table.
- 🟢 `Keeping magnitude modes without $P_S$ is the worst variant on every graph`: Tab11 fused 0.166, 0.130 and 0.115 are the lowest of the four variants.
- 🔴 `raises structure-only MRR by 44.3\% over unwhitened Procrustes (0.167 to 0.241)`: Tab5 Amazon "Unwhitened Stiefel" is **0.169**, which gives 0.241/0.169 = +42.6%. Only 0.167 gives 44.3%. Either the table or the prose is wrong.
- 🟢 `(0.815 structure-only versus 0.814 for manual whitening with fusion)`, `0.275 fused MRR (versus 0.293 ...)`: Tab2.
- 🟢 Tab2 caption numbers (39–69%, 19–34%, 0.615/0.819/0.835, ROC match) ✓.
- 🟢 Tab5 caption `(0.181 vs.\ 0.241)` and `best on three of six benchmarks and within 0.011 of the best on the other three`: Wisconsin 0.001, Cornell 0.011, Amazon 0.004.
- 🟢 Tab11 caption `raises mean fused MRR over the unsigned encoder on all three graphs`.

### §4.9 Cross-graph transfer (Tab3)

- 🟢 `$Q_{\mathrm{src}}$ keeps 76\% to 99\%`: Ret. column.
- 🟡 `Raw target text cosine beats $Q_{\mathrm{src}}$ on all six pairs (by 0.049 to 0.107 MRR)`: raw − Q_src = 0.057, 0.049, 0.096, 0.053, **0.106**, 0.071. The table maximum is 0.106.
- 🟡 `and $Q_{\mathrm{tgt}}$ on five (by 0.031 to 0.053`: raw − Q_tgt = 0.053, 0.035, 0.034, **0.030** (OpenAI Cora→CiteSeer 0.470 − 0.440), 0.045. The table minimum is 0.030. 🟢 `it trails by 0.002 from Cora to WikiCS`: 0.224 vs 0.226; centered 0.231 leads ✓.
- 🟡 `below them by 0.038 from WikiCS to Cora with SBERT`: 0.298 − 0.337 = **−0.039**. 🟢 `within 0.003 ... on four pairs` (0.001, 0.003, 0.002, 0.000) and `above them by 0.016 with OpenAI emb-3` (0.338 − 0.322) ✓.
- 🟢 `$Q_{\mathrm{tgt}}$ beats target-text PCA on only two pairs`: Cora→WikiCS (0.226 > 0.215) and Cora→CiteSeer OpenAI (0.440 > 0.415).
- 🟡 Tab3 caption `Text cosine, raw or centered, beats both structure-fitted maps on every pair`: raw text 0.224 < Q_tgt 0.226 on Cora→WikiCS, so only centered text beats both maps on every pair. Reword, e.g. "the better of raw and centered text cosine".

### Appendix C (Tab5)

- 🔴 `Table~\ref{tab:alignment_ablation} compares five alignment regularizers`: Tab5 has **four** rows (Unwhitened Stiefel, AutoShrink, GCV-Ridge, GCV-Ridge-Polar).
- 🟢 `degrades WebKB MRR below unwhitened Stiefel`: 0.225 < 0.240, 0.160 < 0.184, 0.223 < 0.242.
- 🟢 `(0.181 versus 0.241)`, `best on three of six benchmarks (Texas, Cora, WikiCS) and within 0.011 of the best on the rest; unprojected GCV-Ridge leads on Wisconsin and Cornell, and hard PCA leads on Amazon-ratings`.
- 🟢 `$+0.141$ ... (0.261 to 0.402 on LLM2Vec, 54.0\% relative)`: 0.402 − 0.261 = 0.141 and 0.402/0.261 = 1.540. 0.402 matches Tab1; 🔵 0.261 (earlier pipeline) is not in a table.
- 🟢 `from 0.542 to 0.564 on WikiCS LLM2Vec and from 0.504 to 0.545 on WikiCS OpenAI emb-3`: the end values match Tab1 Spectral fused; 🔵 the start values are not in a table.
- 🔵 `(64 of 64 comparisons)`: 16 × 2 encoders × 2 (structure, fused) = 64 is consistent; not verifiable. 🔵 `$+0.077$ to $+0.081$ on BookHis`, and the Hits@10 figures 0.645→0.783 and 0.606→0.739, are not in a table.

### Conclusion

- 🟢 `improves on text alone across five text-attributed graphs`.
- 🟢 `the gate beats the best constant weight on every graph, and its gain survives degree-matched negatives and full ranking`: Tab10 and Tab13.
- 🟢 `does the same for DEAL on every graph with random negatives`: Tab12 + gate − + fixed w random = +0.037 to +0.049, smallest +0.010.
- 🟡 `popularity and link-trained baselines fused with text score higher than \method`: true only for PGJ without the prior (see the abstract item).
- 🟡 `link-supervised structure scores higher than our label-free \method on the larger graphs`: there are exceptions (Tab6 WikiCS LLM2Vec, Spectral 0.564 > 0.557; Tab12 WikiCS matched, Spectral 0.599 ≥ DEAL + gate 0.598).
- 🟢 `Spectral-PPR offers most of the benefit at a fraction of the training cost`: Spectral's gain over text as a share of the tower's: PubMed 0.095/0.114 = 83%, WikiCS SBERT 0.233/0.242 = 96%, BookHis 0.136/0.170 = 80%. Time is 4–21× less.
- 🔵 Roman-empire `(0.527 ROC-AUC; fused scoring reaches 0.057 MRR versus 0.054 text cosine)`: not in a table.
- 🟢 `ties our encoder on WikiCS and trails it by 1.2$\times$ on Cora`: Tab4 0.292 vs 0.291 and 0.254/0.213 = 1.19.

### Related work (numbers)

- 🟡 `it comes within 0.014 MRR of our fused structural scores on Cora and CiteSeer and beats them on PubMed, WikiCS and BookHis`: "our fused structural scores" includes Spectral-PPR. Tab6 Cora tower 0.384 vs Spectral **0.402**, a gap of 0.018 > 0.014, and WikiCS LLM2Vec Spectral 0.564 > tower 0.557. The claim holds only for SIGReg-JEPA, as the other sections state it.
- 🟢 `our degree gate improves DEAL over its best constant weight on every graph with random negatives` and `\method beats it on every graph, with or without text fusion` (LEAP).
- 🟡 `on its own it trails text cosine on sparse citation graphs`: on PubMed (a sparse citation graph per §3), SIGReg structure beats text for LLM2Vec (0.402 vs 0.314) and RoBERTa (0.391 vs 0.377). Write "on Cora and CiteSeer". 🟢 `and a supervised text tower on every graph we test`: Tab6 Alone > Structure on 7/7 rows.

### Limitations

- 🟢 `comes within 0.014 MRR of fused SIGReg-JEPA on Cora and CiteSeer and beats it on PubMed, WikiCS and BookHis`.
- 🟢/🔵 `DEAL with the gate beats both \method variants or ties them on every graph`: numerically ≥ in 19/20 cells, −0.001 in one; consistent with the "ties".
- 🟡 `it loses to a constant weight about as often as it wins`: with the main grid it is 2 wins vs 4 losses (Tab14), twice as many losses; only the wide grid gives 4/4. Say "more often than it wins", or cite the wide grid.
- 🟢 `gated \method trails a text-plus-popularity score with random negatives and trails LEAP and DEAL with text fusion`: correctly qualified as "gated".
- 🟢 `With random negatives this costs MRR on low-degree endpoints of every graph`: Tab8.

### Figure captions with numbers

- 🟢 Fig.~1 (teaser) `beats a constant mixing weight on every graph we test`: holds for the five graphs and for arXiv with the wide grid. 🔵 On arXiv it fails with the τ0 ≤ 20 grid (−0.003/−0.020, prose only).
- 🟢 Fig.~4(b) `comes within 0.014 MRR ... on the three Cora and CiteSeer configurations and beats it on PubMed, both WikiCS configurations and BookHis`.
- 🔵 Fig.~2, Fig.~3 and Fig.~1-alignment numbers (285 worlds, 0.999, 0.135, 0.393, 0.499, 0.685, 0.711, 0.042, 0.835, r/ρ): synthetic or figure-only.


# Phase 4: Section review

## Phase 4 section review: title and abstract

Reviewed against the full `paper/main.tex` and `paper/tables/*.tex` as of 2026-12-21. The abstract is 246 words in source, about 14 to 16 lines in one column (guide S.3 limit: 18).

### Weaknesses (most important first)

#### 1. "Link-supervised structure scores higher there" puts the PGJ-vs-supervised loss in a smaller scope than the paper shows
Abstract: *"Link-supervised structure scores higher there"*, where "there" points back to *"the three larger graphs"*.
- **DEAL with the gate beats PGJ on the small graphs too.** Table `tab:deal` (random negatives): Cora 0.406 vs 0.397/0.402, CiteSeer 0.504 vs 0.483/0.478. Matched negatives: CiteSeer 0.696 vs 0.679/0.665. The text says *"DEAL with the gate beats both \method variants in 17 of 20 ... and ties in the other 3"*, and the Limitations say DEAL+gate *"beats both \method variants or ties them on every graph"*. So link-supervised structure is at least as good **everywhere**, not only on the larger graphs. Only the two-tower comparison is limited to the larger graphs.
- **The claim is not even true on every larger-graph row.** In Table `tab:two_tower`, fused Spectral-PPR has the best MRR on WikiCS LLM2Vec (0.564 vs the tower's 0.557). With degree-matched negatives, Spectral-PPR ties or beats DEAL+gate on WikiCS (0.599 vs 0.598).
- A reviewer who checks Table `tab:deal` will read the abstract as underselling the strongest baseline. Suggested wording: "with the same gate, link-trained DEAL matches or beats PGJ on every graph, and a two-tower model beats it on the three larger ones."

#### 2. The speed claim picks the slowest strong baseline and leaves out arXiv
Abstract: *"its training-free spectral variant trains 4 to 20 times faster than a tuned two-tower model on the three larger graphs"*.
- The numbers are right (Table `tab:cost`: 33.6/8.4 = 4.0, 129.3/12.0 = 10.8, 125.4/6.1 = 20.6). But DEAL, which the gate makes stronger than PGJ (point 1), takes only 1.4 to 6.1 times as long as Spectral-PPR. Comparing against the tower alone makes the cost advantage look bigger than it is against the best competitor.
- "The three larger graphs" leaves out arXiv, the largest graph in the paper. There Spectral-PPR is only 1.8 times faster than the tower (38.9 s vs 69.9 s), and SIGReg-JEPA is *slower* than the tower and DEAL (296.5 s). The body says this plainly (*"label-free training as such is not cheaper than link-supervised training on the largest graph"*). The abstract does not.
- Wording: *"training-free ... variant trains ... faster"* contradicts itself. Say "runs" or "needs 4 to 20 times less compute".
- "tuned two-tower" can be read as including the 8-setting search. The ratio actually uses the tower's selected setting alone, which is the fair comparison. Say "the selected setting of a tuned two-tower model", or drop "tuned".

#### 3. The arXiv gate result depends on a grid that was widened after a negative result, and the abstract hides this in a short clause
Abstract: *"and on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20"*.
- In the body (`Chronological arrival on ogbn-arxiv`), validation picks $\tau_0=20$ at the top of the grid. The gate then *"does not beat a constant weight with degree-matched negatives ($-0.003$ ... $-0.020$), so here we widen the grid to 500"*. A reviewer will ask whether widening the grid was a response to the test result. It is defensible, because a boundary choice on validation is its own signal, but the abstract should not treat it as an ordinary condition. Say "once the $\tau_0$ grid is widened beyond its default", and state in the body that validation hitting the boundary is what triggered the widening.
- A reader outside the work cannot parse "once $\tau_0$ may exceed 20", since the default grid has not been introduced. The baselines on arXiv were not given the wide grid (DEAL's gate picked 20 on every seed, per the `tab:chrono` caption), so the gate comparison across methods is also uneven.
- Spectral-PPR ties the constant weight on exact-degree candidates on arXiv. That is fine under "most of its gain comes from cross-degree ranking", but the abstract's "beats" covers all candidate sets for both encoders.

#### 4. The abstract says PGJ maps the wrong way, and that its map is orthogonal
Abstract: *"we map topology-only embeddings into text space with one closed-form orthogonal map (PGJ)"*.
- In the method, $W_\lambda$ regresses structure on text, and $\hat s_v = \mathrm{normalize}(Q\,\mathrm{normalize}(f_T(x_v)-m_T))$ maps **text into the structural space** ($Q$ is $k\times d$). Figure 1's caption also says $Q$ *"maps the new node's frozen text embedding $t_v$ into the same space"*. The abstract states the reverse.
- $Q$ is row-orthonormal ($QQ^\top=I_k$), and the paper itself notes it is *"not [an isometry] on the full text space"*. "Orthogonal" is loose. "Row-orthonormal" or "an orthogonal projection" would be accurate.
- The acronym PGJ is never spelled out in the abstract, and in the body it stands for "Platonic Graph Alignment", which does not fit the letters (J = JEPA is left over from an earlier name). Either rename it to match, or spell out the acronym in the body so it fits the letters.

#### 5. The abstract drops conditions that the body keeps
- **Encoder.** *"this degree gate beats the best constant mixing weight on five text-attributed graphs"* comes from Tables `tab:gate_ablation`/`tab:gate_candidates`, which use **SBERT only**. Add "(SBERT)", or "with one text encoder".
- **Popularity.** Under random negatives, a constant weight plus a $\log(1+d)$ prior beats the gate for Spectral-PPR on WikiCS and BookHis (Table `tab:gate_ablation`). "Also with degree-matched negatives" covers this only for a reader who already knows why matched negatives matter. One clause would answer the most likely reviewer question, "is the gate just popularity?": "and it is not explained by a popularity prior once negatives are degree-matched".
- **Theory.** *"We also bound cold-start score error by cross-modal misalignment"* omits *"against a structural oracle"*. Section 2 stresses that this *"is not a ranking guarantee"*. A reader of the abstract would assume it bounds the link-prediction error that is measured (MRR). Write "bound the error of the cold-start score against a structural oracle".
- **arXiv popularity.** *"a text-plus-popularity score ... beat PGJ"* is true for random negatives (0.675 vs 0.658/0.603). With matched negatives it is 0.634 vs 0.629/0.622, which is within the reported std (≤0.011). It holds as written, but "PGJ" here means gated PGJ *without* the prior. With the prior, PGJ has the best arXiv scores (0.689/0.697), and the baselines were not given the prior. A careful reviewer will see that the abstract states the loss but not the asymmetry. Optional: "... all beat gated PGJ without a popularity prior".

#### 6. Two sentences stack too much to follow
- *"With the component scores held fixed, this degree gate beats the best constant mixing weight on five text-attributed graphs, also with degree-matched negatives and when each new node ranks all observed nodes, and on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20."* This is one sentence with three appended conditions, two of them with "and". Split it: one sentence for the random-split evidence, one for arXiv.
- *"on arXiv a text-plus-popularity score and LEAP and DEAL fused with text all beat PGJ"* reads as "LEAP and DEAL fused" or as "(LEAP) and (DEAL fused)". Use commas: "a text-plus-popularity score, LEAP fused with text and DEAL fused with text all beat gated PGJ".
- *"With the gate, PGJ beats text cosine on all 16 configurations and LEAP on all five graphs"*. "16 configurations" is not defined (graph × text encoder), and the arXiv LEAP loss comes one sentence later, so the reader sees "beats LEAP" and then "LEAP beats PGJ". Write "on all five random-split graphs".

#### 7. The framing is different from the rest of the paper (title and abstract vs body)
- The title and abstract now present the paper as a degree-gate paper, which fits what the controls show. But the body still spends Section 2 (three theorems), Figure 2, the intro's PRH/JEPA motivation, the keyword "JEPA", heterophily (Tables 2, 11), Mutual-10NN, the view-design factorial and cross-graph transfer on the label-free PGJ story. The abstract uses one sentence for all of this (the bound), and does not mention heterophily, the signed predictor, Mutual-10NN or the bad-view control.
- That is a defensible choice (guide G.4), but a reviewer will see two papers: a gate paper with a long JEPA appendix in the main text. Either cut the theory and side studies in the body to match, or add one sentence to the abstract on why the label-free route is interesting despite losing to supervision. Currently the abstract never says why a reader should want a label-free structural score.
- Terms: the title says "degree-adaptive fusion", the abstract says "degree gate" and "one-parameter rule", and the body uses all three plus "fusion rule". Say once in the abstract that they are the same thing ("this degree-adaptive fusion, or degree gate, ...").

#### 8. Minor
- *"also improves a supervised two-tower model and DEAL over their best constant weight"*: for DEAL it is 8 wins and 2 ties out of 10, so "improves" is slightly strong. Use "improves or matches", or "improves in most cases". On arXiv it does not improve the two-tower model (0.584 vs 0.586). The abstract's "on random node splits" covers that.
- *"but it does not help LEAP"* is accurate (2 wins, 4 ties, 4 losses). The body admits *"we have not established what separates them"*. A short "for reasons we do not identify" would preempt a reviewer asking.
- The title's "with Text" is weak. "Text-Attributed Graphs" is the standard phrase and would help search.
- The running title (`\icmltitlerunning`) leaves out the "How Much to Trust Topology" question, which is fine.

### Strengths (most important first)

1. **It states its own negative results honestly.** The abstract says where the method loses: LEAP is not helped by the gate, link-supervised structure scores higher, and on arXiv popularity, LEAP and DEAL beat PGJ. This is uncommon and makes the positive claims believable. The memory note "accuracy over claims" is clearly followed.
2. **Clear problem and conflict in two sentences.** *"A new node ... arrives with text but no edges ... Yet the existing node at the other end ... often has many edges."* This is a real, intuitive tension (guide G.3), and a reader outside the subfield gets it immediately.
3. **The contribution fits in one line and matches the title.** "$w=d/(d+\tau_0)$" is concrete, one parameter, and a reader can use it. The title's question "How Much to Trust Topology" matches what the paper shows: the gain is in the weighting, not the encoder.
4. **The evidence uses the right controls.** "With the component scores held fixed", degree-matched negatives, full ranking, and the mechanism claim (*"Most of its gain comes from ranking existing nodes of different degrees"*) all match Tables `tab:gate_ablation` and `tab:gate_candidates` (20/20 and 10/10 bootstrap-significant wins, 7/10 ties with exact-degree candidates).
5. **Most numbers check out.** 16/16 over text cosine (Table 1), PGJ above LEAP and LEAP+fixed $w$ on all five random-split graphs (Table `tab:leap`, by 0.011 to 0.086), and the 4 to 20 times ratio (Table `tab:cost`) are all correct as stated.
6. **The scope is stated.** "On random node splits" and the separate arXiv sentence keep the claim tied to its setting.


## Phase 4 section review: Introduction (incl. teaser Figure 1)

Scope: `\section{Introduction}` (main.tex lines 70–91) and the teaser figure/caption (lines 80–85, `figs/fig0_teaser.pdf`). I read the whole paper and the tables and checked every number in the findings paragraphs against Section 4 and `tables/*.tex`. The introduction is about 1,230 words.

### Weaknesses (most important first)

#### 1. The introduction and teaser still say the gate is general, while the paper's own results say it is not
- Paragraph 2: "The rule works with any structural score that can compare an existing node with a text-only new node, and we find that it, rather than the structural encoder, is what makes structure useful in cold start."
- Teaser caption: "The gate is the paper's main contribution: it beats a constant mixing weight on every graph we test and also improves supervised structural scores".

Section 4.3 says the opposite: "So the gate is not a general-purpose fusion rule: it improves the two-tower model and DEAL over a constant weight but not LEAP" (Table 14: 2 wins, 4 ties, 4 losses). On ogbn-arxiv the gate loses to a constant weight with the standard grid ($-0.003$ / $-0.020$ matched), wins only after the grid is widened to 500, and does not help the two-tower model there (0.584 vs 0.586, Table 15). So "every graph we test" is false for arXiv under the paper's default protocol, and "works with any structural score" is contradicted by LEAP. Paragraph 4 of the introduction does say "carries over to some other structural scores but not all". That leaves paragraph 2 and the caption contradicting paragraph 4. A reviewer will catch this on a first read. Fix: change paragraph 2 to "can be applied to any structural score…; it helps two of the three we test", and change the caption to "beats a constant weight on all five random-split graphs".

#### 2. The motivation is a per-node reliability story, and the paper's own analysis rejects it
Paragraph 2 motivates the gate with "what its neighborhood says is more reliable the more edges it has". Paragraph 4 then says "we read it as a cross-degree calibration rather than a per-node reliability estimate", and §4.3 shows the gate mostly ties a constant weight among candidates of one degree (7 of 10). The per-bucket linear-discriminant weights also rise far less than the gate's weights (0.21–0.46 → 0.40–0.57 vs 0.05–0.11 → 0.71–0.90). So the story has a real conflict, but the introduction never sets it up. It states a hypothesis, then a few paragraphs later says the hypothesis is wrong, without explaining why the gate works anyway. A stronger framing would be: "the obvious reading is reliability; we show instead the gain comes from calibrating structure against text across candidates of different degree". That is the paper's most interesting finding, and right now it reads like a hedge. A reviewer will also ask what "cross-degree calibration" means beyond "partly a popularity prior". The introduction should say in one sentence how this differs from popularity: it beats fixed $w$ + prior under matched negatives, 6 wins and 4 ties.

#### 3. The novelty of the gate is not positioned against prior work
- $w = d/(d+\tau_0)$ is the classic count-based shrinkage form: Bayesian averaging, shrinkage of item-item similarities by support count, and hybrid recommenders that blend content and collaborative scores by interaction count. The introduction cites no such prior work and presents the rule as new. Reviewers from recommender systems will raise this right away. The paper should cite this lineage and argue why it is still a contribution here, for example the controls and the cross-degree finding.
- DEAL already scores a new node's attributes against an existing node's structure. That is exactly the insight in paragraph 2 ("The new node has no edges, but the existing node often has many"). The introduction mentions DEAL only as a "source" of structural scores (paragraph 3). It should say up front that the existing-node-structure idea is not new, and that the contribution is how much to trust it.

#### 4. Paragraphs 3–4 give most of the introduction's space to the part the paper says matters least
The paper says the gate is the main contribution and "We do not claim that the JEPA structural encoder outperforms supervised link learning". Yet paragraphs 3 and 4, about 300 words, cover the Platonic Representation Hypothesis, good vs bad views, the DGI/BGRL/GraphMAE/MaskGAE list, "uniform-node Epps-Pulley regularization", "GCV… no manual whitening switches", "Spectral-PPR decomposition", $P_S$ and three theorems. Several of these are method details for §3, not introduction material ("uniform-node Epps-Pulley regularization", "no manual whitening switches", "fit by ridge regression with Generalized Cross-Validation (GCV)").

The good-view/bad-view framing is also undercut by the paper's own results: "view design alone has no consistent effect on real graphs" (paragraph 6), and §4.6 says the results "do not show the practical bad-view penalty predicted by Theorem 2(b)". Presenting good views as a requirement in paragraph 3 ("This requires each modality to use good views…") and then reporting that they make no measurable difference leaves the reader asking why the JEPA framing is there at all. Suggestion: cut paragraph 3 to two sentences on why a label-free structural score is wanted, and why topology and text can share a space. Move the encoder, regularizer and GCV specifics to §3.

#### 5. Claims in the findings paragraphs that the tables do not quite support
- "popularity alone beats gated \method with random negatives" (paragraph 4, arXiv sentence). The score that beats PGJ is **text + degree prior** (0.675, Table 15), not popularity alone. Degree-only ranking is not reported for arXiv. The abstract gets this right ("a text-plus-popularity score"). Fix the introduction to match.
- "with the same gate the two-tower model and DEAL score higher than \method on PubMed, WikiCS and BookHis". Not true for both PGJ variants: on WikiCS LLM2Vec, fused Spectral-PPR (0.564) beats the gated two-tower (0.557, Table 6), and with matched negatives on WikiCS, Spectral (0.599) ties or edges DEAL + gate (0.598, Table 12). Write "mostly score higher" or name SIGReg-JEPA.
- "On a chronological split of ogbn-arxiv the gate still beats a constant weight once its $\tau_0$ grid is widened". The grid was widened after the default grid failed. That is a protocol change decided after seeing test-split behaviour (or at least after the default failed), and the baselines' gates on arXiv kept the narrow grid (Table 15 caption). The introduction presents this as a success. Either flag it ("only after widening the grid, which we did for PGJ but not for DEAL or the two-tower") or drop it from the headline.
- The introduction also leaves out that on arXiv the gate no longer helps the two-tower model, and that SIGReg-JEPA trains slower than the tower and DEAL there (297 s vs 70 s / 190 s). Without that, "trains 4 to 20 times faster" reads as a general cost advantage of label-free training. §4.3 itself concludes "label-free training as such is not cheaper". Say "training-free Spectral-PPR" is the fast part, and note SIGReg-JEPA is not.
- "structure alone carries almost no signal below a few observed edges" (paragraph 5). Table 8 shows near-zero only at $d_u=0$ on Cora/CiteSeer/PubMed (Cora $d_u=1$ is already 0.138). On WikiCS it stays near zero up to $d_u$ 8–15 (0.071). Write "at $d_u = 0$, and on WikiCS up to about 15 edges".
- "0.006 to 0.057 Mean Reciprocal Rank" checks out (Table 13 gives +0.006 for BookHis Spectral matched; Table 10 rounds to 0.007). The 4–20×, 43–59×, 8/10 DEAL, 2/10 LEAP, 7/7 two-tower, 16/16 text-cosine and 6 wins/4 ties claims all check out against Tables 1, 6, 7, 10, 12 and 14.

#### 6. The last paragraph presents a negative result as a positive one, and mixes protocols without saying so
- "one orthogonal map transfers zero-shot across disjoint graphs with up to 98.7\% retention". §4.9 calls this "a negative result": raw target text cosine beats $Q_{\mathrm{src}}$ on all six pairs, and $Q_{\mathrm{src}}$ is about as good as source-text PCA, which uses no edges. Quoting the best-case retention in the introduction without the negative baseline is the kind of claim reviewers flag as spin. (Table 3 also shows 99%, not 98.7%; make the numbers consistent.) Either drop the claim or say "retains up to 99% of a target-fitted map but never beats text cosine".
- "3.1\% paired anchors suffice to beat text cosine on WikiCS" uses a different, simpler aligner (§4.8), not PGJ's GCV-Ridge-Polar. The introduction does not say so.
- "Pearson $r = 0.926$ across 60 configurations" comes from the sweep run "with the earlier aligner" and includes Platonic-Wiki-BERT. The introduction does not say this either.
- "lifts MRR by 39\% to 69\% over the structure-only scores of an earlier, unregularized version of the pipeline" compares against the authors' own earlier ablation, changing both alignment and scoring. The reader cannot interpret it. The natural comparison is against text cosine (for example 0.304 vs 0.121 on Wisconsin), or the signed-vs-unsigned control of Table 11, which isolates $P_S$. Use one of those.

#### 7. The findings paragraphs are too dense to read
Paragraph 4 alone is about 330 words and holds roughly 20 numbers, several conditions (random/matched/full/exact-degree negatives) and five methods. A reader cannot get the take-home message from it. There is no contribution list and no one-sentence result. Suggested structure: (i) a 3-item contribution list (gate plus controls; label-free PGJ score; theory), (ii) 2–3 headline numbers each, (iii) one sentence of honest limitations (link-supervised structure is the stronger input; arXiv). Move the per-baseline counts (8 of 10, 2 of 10, 6 wins/4 ties) to §4. Paragraphs 5 and 6 then read as a list of minor results that a reviewer will skim. Cut them to one sentence each, or move them to a "further findings" sentence.

The introduction also repeats much of the abstract (gate formula, 16 configurations, 4–20×, arXiv caveat) and the conclusion almost word for word. Some repetition is normal, but three copies of the same numbers is too much.

#### 8. Framing of the gap in paragraph 1
"Standard graph neural networks… rely on local neighborhoods or common-neighbor sketches, which vanish when a query node has degree zero." GraphSAGE and GCN with self-loops still use the new node's own features, so they turn into a feature MLP rather than vanishing. The paper's own GraphSAGE-ColdStart baseline produces a score. Write "lose their structural signal" or "reduce to a feature-only model". Also, the introduction cites `wang2025generalization` for applications ("citation discovery, recommendation, and knowledge organization"). That is a benchmark paper, so add an application citation or rephrase.

#### 9. Smaller points
- "Experiments across 285 synthetic worlds and five Text-Attributed Graphs (TAGs) support three main findings". None of the three findings uses the synthetic worlds. Mention them with the theory instead.
- "Platonic Graph Alignment (\method), our label-free structural score (its encoder and map use no link labels or negative edges; the gate's $\tau_0$ is still chosen on validation links)". The long parenthetical breaks up the defining sentence. Make it a separate sentence. Also, the acronym PGJ does not match "Platonic Graph Alignment" (it matches the repo name "platonic-graph-jepa"). Reviewers notice mismatched acronyms.
- "(Figure~\ref{fig:teaser})" is attached to the heterophily/$P_S$ sentence, but the teaser does not show heterophily. Move the reference to paragraph 2, where the gate is introduced.
- MRR is first spelled out inside a parenthetical in paragraph 4 ("0.006 to 0.057 Mean Reciprocal Rank, MRR"). Define it earlier or more cleanly.
- "Mutual-10NN alignment… ranks the best text encoder first in sample". Good that it is hedged, but say how many cases (10 of 10) and that it uses the earlier aligner.
- The introduction says "seven configurations" for the two-tower model and does not say that those comparisons have no bootstrap test (the Cora gain is 0.014 MRR). Gate vs fixed-$w$ claims elsewhere do have intervals.

#### Teaser figure (fig0_teaser)
- Good: clean two-panel layout, consistent colours (structure purple, text blue), the formula is in the figure, and panel (b) makes the gate's shape obvious.
- The caption is overloaded with method jargon a first-page reader cannot parse yet: "good-view JEPA over distinct PPR node pairs trained with uniform-node SIGReg", "$Q Q^\top = I_k$", "calibrated on random observed pairs". The teaser should carry the gate idea. Move encoder details to Algorithm 1 / §3.
- The caption's last sentence overclaims (see Weakness 1).
- Panel (b) shows $\tau_0 \in \{1.5, 3, 8\}$, but the paper never says which $\tau_0$ values validation picks on the five graphs. arXiv picks 50, and LEAP saturates at 20. If typical values are larger, the "hubs: mostly structure" picture is misleading. State the selected range in the caption or the text, or plot the selected values.
- Panel (a): "Frozen Text LM" is not accurate for the FastText and bag-of-words inputs used on Amazon/WebKB, which is minor. The arrow from "$t_u, t_v$" into Q blurs the difference between fitting Q on observed anchors ($t_u$) and applying it to $t_v$. A dashed "fit on anchors" arrow would make the train/test separation visible, and that separation is a key leakage guarantee.
- The structure score is drawn as $\langle P_S s_u, Q t_v\rangle$, while the method centers and normalizes both. That is fine for a schematic.

### Strengths (most important first)

1. **Unusually honest scoping for an introduction.** It states plainly that label-free structure is not the strongest input ("Label-free structure is not the strongest input to the gate"), that the gate fails for LEAP, and that the arXiv chronological split reverses the ranking against link-trained baselines. That builds trust, and it matches what the experiments show.
2. **A clear, simple, testable central idea.** The question "how much should a cold-start scorer trust it, and when?" plus a one-parameter answer is easy to state and remember. The title matches it. The asymmetry it starts from (the new node has no edges, the existing endpoint does) is intuitive.
3. **The headline claims rest on well-designed controls.** Holding component scores fixed, degree-matched negatives, the popularity prior, full ranking and exact-degree candidates. The introduction reports these controls instead of just the main table, which gets ahead of the obvious "it's just popularity" objection.
4. **The numbers check out.** Almost every quantitative claim in the introduction matches the tables (exceptions listed in Weakness 5).
5. **Paragraph 1 states the problem crisply.** Strict zero-edge cold start, and why text-only scorers are the default fallback.
6. **A good teaser figure.** It makes the gate's shape and the two-branch pipeline understandable at a glance.


## Phase 4 section review: Theoretical Analysis (Section 2, Theorems 1–3, Figure `fig:theory`)

Scope: `\section{Theoretical Analysis}` (main.tex lines 93–164), the proofs in Appendix A (lines 414–481), and `figs/fig2_theory_verification.pdf`. I also checked how the rest of the paper uses the section: the intro, Method, Empirical Studies, Related Work and Limitations.

### Weaknesses, most important first

#### 1. The theory does not touch the paper's main claim, the degree gate, yet it sits in the main body before Method
- The abstract, intro, Figure 1 caption ("The gate is the paper's main contribution") and Conclusion all present the degree gate $w = d/(d+\tau_0)$ as the contribution. Section 2 never mentions degree, $w$ or $\tau_0$. Limitations admits this ("it does not derive the degree gate"). Theorem 2(a) averages over $u \sim p$, so it hides exactly the per-degree differences that motivate the gate.
- The theorems cover the label-free PGJ score. The paper's own results say this part is secondary: "We do not claim that the JEPA structural encoder outperforms supervised link learning", and DEAL or the two-tower model with the gate beat PGJ on the larger graphs and on arXiv.
- Effect: a reviewer reads about a page of spectral theory before reaching the method, and then learns that the result being sold does not depend on it. Recommendation: either (i) move Section 2 to an appendix and keep one paragraph plus one informal proposition in Method, or (ii) add an analysis of the gate itself. For example, $d/(d+\tau_0)$ is the posterior-mean shrinkage weight when a structural estimate's noise variance scales as $1/d$. Note, though, that the paper's own finding that the gate is "a cross-degree calibration … not … a per-node reliability estimate" argues against a naive reliability derivation. A useful analysis would have to model base rates that depend on degree. Option (i) is cheaper and would also free page budget in a very long paper.

#### 2. The assumptions do not hold for the deployed pipeline, and several are left implicit in the theorem statements
- **Frozen text encoders are not JEPA minimizers on $\Pi_T$.** Theorem 1 needs "$f_T^\star$ … population minimizers of the whitened identity-predictor JEPA objective on … $\Pi_T$". The deployed text encoders (SBERT, LLM2Vec, OpenAI emb-3, RoBERTa) are pretrained and frozen, and were never trained on semantic view pairs over this graph's latent states. The paper never says what $\Pi_T$ ("positive semantic view pairs $(x,x')$") is for a citation graph.
- **Shared marginal.** $K_S$ and $K_T$ are both normalized by the same $D = \mathrm{diag}(p)$, and the eigenvalues lie in $[-1,1]$ with trivial eigenvector $D^{1/2}\mathbf 1$ only if both pair distributions have marginal $p$. This is the main assumption, and it appears in neither theorem statement. It shows up only in Limitations ("share one marginal").
- **"directly motivates our uniform-node regularization" overstates the link.** In the proof, $\mathbb E\|h(z)-h(z')\|^2 = 2k - 2\,\mathrm{tr}(F^\top K F)$ holds only when the whitening measure equals the pair marginal. The uniform-node SIGReg in Section 3.2 whitens under the uniform node measure while the invariance term stays on degree-weighted PPR pairs. That objective is no longer the one Theorem 1 analyzes under either measure. The fix is a reasonable heuristic, but the theory does not justify it; the sentence should say "suggests".
- **Deployed estimators differ from the analyzed ones.**
  - The deployed $Q$ is a $k \times d$ row-orthonormal ridge-then-polar map on raw text. The theorems use $Q \in O(k)$ on $k$-dimensional $f_T^\star$.
  - Spectral-PPR uses $A_\tau = (D+\tau I)^{-1/2}A(D+\tau I)^{-1/2}$ with a PPR transform, not $D^{-1/2}\Pi D^{-1/2}$.
  - SIGReg pushes toward a Gaussian distribution rather than imposing the hard constraint $F^\top F = I$, and it is followed by a propagation step.
  - The heterophily $P_S$ is "a symmetric ridge structural link operator … fit on $E_{\mathrm{obs}}$" or a symmetrized batch ridge that is explicitly a "heuristic", not $P^\star(F) = F^\top K_S F$.
  Limitations names some of these gaps. Section 2 should list them in one assumptions paragraph so readers do not take the theorems as guarantees for PGJ.
- **Related Work overclaims as a result.** "a single global orthogonal map $Q$ backed by spectral error bounds" is not accurate, because the bounds do not cover the $Q$ that is deployed.

#### 3. Theorem 2(b): the bad-view operator is asserted, not derived, and it seems to contradict its own setup
- The statement says a bad-view objective "pairing two corruptions of the same node … induces the product operator $K_{\mathrm{bad}} = K_S \otimes K_\nu$". Two corruptions of the *same* node share $z$, so the world factor should be the identity (or an augmentation kernel), not the link kernel $K_S$. The proof never derives why $K_S$ appears ("Under bad-view same-node augmentation, the Kronecker product eigenvalues are $\lambda_i^{(S)}$ for pure world modes…").
- If the intended model is "edge-drop message passing diffuses along $K_S$", that needs to be stated as an assumption.
- The floor argument compares $V_S$ on $\mathcal Z \times \mathcal N$ with $V_T$ on $\mathcal Z$. The text factor must be lifted ($V_T \otimes \sqrt{\pi_\nu}$) before $\|V_S - V_T Q^\top\|_F$ makes sense. This is not stated.
- Empirically, Section 4.6 finds "view design shows no consistent effect" and that results "do not show the practical bad-view penalty predicted by Theorem 2(b)". A main-body theorem with no real-data support, about a baseline the paper itself calls not informative, is a strong candidate to move to the appendix.

#### 4. Statement–proof mismatches and small errors in the proofs
- **Theorem 1, wrong formula for $Q^\star$.** The proof says "$F_S^\star = F_T^\star Q^{\star\top}$ with $Q^\star = R_S R_T^\top$". With $F_S = V R_S$ and $F_T = V R_T$, the correct formula is $Q^\star = R_S^\top R_T$: $F_T Q^\top = V R_T R_T^\top R_S = V R_S$. With the printed $Q^\star$, $F_T Q^{\star\top} = V R_T R_T R_S^\top \neq F_S$ in general.
- **Theorem 2(a), rotation silently set to the identity.** The proof writes "$\Delta_{\mathrm{mat}} = D^{1/2}(H_T Q^\top - H_S) = V_T Q^\top - V_S$". This sets $F_m = V_m$ without saying so. Theorem 1 only gives $F_m = V_m R_m$, so for a given $Q$ the identity in terms of $V_S, V_T$ holds only after $Q$ and $P_S$ absorb the $R$'s. Either define $f^\star$ with $F^\star = V$, or state (a) in terms of $F_S, F_T$.
- **Theorem 3 Part 1.**
  - The statement says "at least $k$ positive modes", but the proof says "at least $k$ non-negative modes".
  - "strictly increases the loss above $2k$" is imprecise. A negative mode raises the loss relative to the optimum, not necessarily above $2k$.
  - The bound $(\sum_{\lambda_i<0}\lambda_i^2)^{1/2}$ is the distance from $K_S$ to the PSD cone (Higham-type projection), not Eckart–Young.
  - This bound holds for *any* PSD matrix regardless of training, so "Any positive-semidefinite link decoder *then* incurs" wrongly suggests it follows from identity-predictor training.
  - "link-kernel error" and "positive-semidefinite link decoder" are not defined in the statement.
- **Theorem 3, trivial mode.** "$K_S$ be a general symmetric graphon kernel" with ordering by $|\lambda|$: if $K_S = D^{-1/2}\Pi D^{-1/2}$, the trivial eigenvalue 1 (and $-1$ on bipartite components) always has the largest magnitude and would be selected. Theorem 1 removes $v_0$ by centering; Theorem 3 should state the same centering constraint.
- **Theorem 1, redundant gap conditions.** "Suppose $\delta_k > 0$. If $\Pi_S=\Pi_T$ and $\gamma_k>0$" is redundant: when $\Pi_S = \Pi_T$, $\delta_k = \gamma_k$. Also, "two-sided spectral gap" is a misnomer for a cross gap between two matrices.
- **Theorem 1, uniqueness of $Q^\star$.** "there exists a unique orthogonal matrix $Q^\star$": unique only for a fixed pair of minimizers, since the minimizers are themselves defined only up to $O(k)$. Say so.

#### 5. Notation clashes and undefined terms make the section hard to follow
- **One symbol, several meanings:**
  - $D$: $\mathrm{diag}(p)$ in Section 2, the degree matrix in $A_\tau = (D+\tau I)^{-1/2}\ldots$ (Section 3.2), and $D_S, D_T$ marginals.
  - $d$: degree $d_u$ and text dimension ($f_T(x_u) \in \mathbb R^d$, "$d = 1703$").
  - $M$: number of latent states and number of SIGReg directions.
  - $\lambda$: eigenvalue, ridge penalty and SIGReg weight.
  - $\beta$: nuisance retention $\beta_\nu$ and the popularity-prior coefficient $\beta\log(1+d_u)$.
  - $\rho$: "world-explained fraction" and Spearman $\rho$.
  - $m$: modality index ($m \in \{S,T\}$), anchor count and means $m_S, m_T$.
  - $\tau$ (spectral regularizer) next to $\tau_0$ (gate).
- **Objects mixed across levels:** node $u$, text $x$ and state $z$ are used interchangeably. Examples: "$Q^\star f_T^\star(x) = f_S^\star(u)$ for every node rendering state $z$", and $f_S^\star(v)$ for $h_m:\mathcal Z\to\mathbb R^k$. The map from nodes to states ($u \mapsto z_u$, $x_u \sim$ text given $z_u$) should be written once, and $f$, $h$, $F$, $H$ should be reduced to two symbols.
- **Undefined or nonstandard terms:** "algebraic eigenvectors" (meaning ordered by signed value, as opposed to magnitude), "node rendering state", "nuisance-bearing modes", $k_{\mathrm{nuis}}$, "world-explained fraction $\rho$" (used in the Figure caption and text, never defined), and "link-kernel error".
- **The predictor has many names:** $P$, $P_S$, $P^\star(F)$, $P^\star(Z)$, $\tilde P(Z)$. Theorem 2 uses "$P_S$ … any structural link operator" while Theorem 3's heading calls the learned predictor $P_S$. Saying once that the link score $\langle P_S s_u, s_v\rangle$ uses the predictor from Theorem 3 would connect the two.

#### 6. "Graphon" is the wrong name for the model
- The model is a *finite* set of $M$ latent states with a pair distribution, i.e. a block or Markov-kernel model, not a graphon ($W:[0,1]^2\to[0,1]$).
- "Latent-Position Graphons" and "general symmetric graphon kernel" will draw objections from theory reviewers. Use "finite latent-state model" or "stochastic block model", or justify the term, e.g. as a step-function graphon.
- The intro sentence "Under a latent-position graphon model, we prove…" has the same problem.

#### 7. Figure `fig:theory` and its text verify proven inequalities rather than test the assumptions
- **Panel (a) and the Theorem 2(a) check.** "Zero violations … across 285 random finite graphon worlds" checks a proven inequality, so it only shows the code agrees with the proof. A median empirical-to-bound ratio of 0.042 shows the Theorem 1 bound is about 24× loose, and this is not discussed. Theorem 2(a) is an exact identity followed by an operator-norm step, so "0/285 violations" there is expected by construction.
- **What would be more useful:** measuring on real graphs whether the assumptions hold or whether the bound tracks MRR. Examples: estimate $\delta_k$ for Spectral-PPR, or relate $\|V_S - V_TQ^\top\|_F$ on anchors to MRR.
- **Panel (b) possible mismatch.** The orange bad-view curve visibly drops at $\beta \approx 0.10$, *left* of the dotted threshold $\beta = \lambda_k = 0.135$. Taken literally, this contradicts the theorem; it is probably a `steps-pre` drawing artifact on a grid with spacing 0.05. Check this and redraw with `where='post'` or with markers.
- **Panel (b) unexplained second drop.** The second drop ($\rho$ from 0.75 to 0.25 at $\beta \approx 0.75$) is not explained in the caption or text.
- **Panel (c) names and missing details.**
  - Legend names ("Signed Spectral JEPA + $P_S$", "Bilevel SIGReg + $P^\star(Z)$") differ from the caption and text ("signed spectral JEPA", "neural bilevel SIGReg + $P^\star(Z)$ JEPA", "our neural bilevel predictor JEPA").
  - The text never says how synthetic "text" is generated, which is needed to read "text cosine scores below random".
- **"285 synthetic worlds" in the intro.** "Experiments across 285 synthetic worlds and five TAGs support three main findings" credits the synthetic worlds with findings that are all about real graphs and the gate.

#### 8. Little intuition or roadmap for a reader without theory background
- The section opens straight into definitions, with no sentence on what the three results are for or which method choice each one motivates:
  - Theorem 1: why aligning topology to text with an orthogonal map is reasonable.
  - Theorem 2(a): why alignment quality matters for scores.
  - Theorem 3: why to select modes by $|\lambda|$ and use a signed $P_S$.
- Add a short lead-in paragraph and a one-line plain-language summary after each theorem. The good caveat paragraph after Theorem 2 is the only one of its kind.
- "Appendix A contains full proofs of all three theorems" is buried at the end of a definitions paragraph. Put it in the lead-in.
- Section 2 refers forward to Method for $P_S$, uniform-node SIGReg and "the symmetric operators used in Section 3". Readers meet these before they are defined.

#### 9. Later sections claim the theory is tested when it is not
- "Platonic-Wiki-BERT … tests Theorem 1 under deliberate view-kernel mismatch" and "Two empirical negative controls delineate the theoretical boundary of Theorem 1" (Roman-empire). Neither measures $\|K_S - K_T\|_F$ or $\delta_k$, and the proof itself notes that Mutual-10NN is a proxy "and we do not prove a bound connecting the two".
- Reword both to "is consistent with" or "illustrates".

#### 10. The novelty of the theorems is modest; say what is new
- Theorem 1 is Davis–Kahan applied to the whitened-JEPA spectral result of Balestriero & LeCun.
- Theorem 2(a) is a two-line identity.
- Theorem 2(b) restates the good-view/bad-view nuisance argument from the same source.
- Theorem 3 Part 2 is the most original piece: the closed-form inner predictor reduces the problem to $\max\|F^\top K_S F\|_F^2$, with invariant-subspace optimality.
- Related Work says the prior work left "learned non-identity predictors open". Make that the one main-text theorem and label the others as adaptations, so reviewers do not judge the whole section as repackaging.

### Strengths, most important first

1. **Clear about scope.** The paragraph after Theorem 2 ("It is not a ranking guarantee…", "it treats the nuisance as independent of the latent state, which need not hold for degree") and the fifth Limitations item say what the theory does not cover. Theory reviewers value this, and it heads off the most obvious objections.
2. **Theorem 3 drives a design choice that is tested.** It predicts that selecting modes by magnitude needs a signed predictor. Table 11 confirms this on WebKB: "Keeping magnitude modes without $P_S$ is the worst variant on every graph", and the signed encoder raises fused MRR on all three graphs. This is the clearest link between theory and method.
3. **Theorem 3 Part 2 is a useful and correct result.** The closed-form $P^\star(F) = F^\top K_S F$, the reduced objective $k - \|F^\top K_S F\|_F^2$, and the two-step equality argument (Ky Fan on $K_S^2$ plus invariance) are sound. The tie case and rotational equivariance are handled carefully ("When magnitudes tie at the cutoff, this subspace need not be unique").
4. **Theorem 2(a) is an exact identity, not only a bound.** That makes it usable as a diagnostic, and the result is honestly scoped as error against a structural oracle.
5. **The proofs are short, complete and mostly correct.** They are easy to check. The errors found ($Q^\star$ formula, implicit $R = I$, Eckart–Young attribution) are local and quick to fix.
6. **The numerical check and real-data controls report negative results.** Panel (c) shows the identity predictor at chance and text below chance under strong heterophily, which makes the heterophily motivation concrete. Section 4.6 openly reports that Theorem 2(b)'s penalty does not appear on real graphs instead of hiding it.
7. **Theorem 2(a) states the symmetric-$P_S$ case and the proof keeps a general $P_S$,** so the result covers both the identity and the signed operators.


## Phase 4 review: Section 3 "Method" (with Algorithm 1 and Appendix B)

Scope: `\section{Method}` (main.tex lines 166–233): the intro paragraph, §3.1 "How Much to Trust Structure: Degree-Adaptive Fusion", §3.2 "Topology-Only Structural Encoders", §3.3 "Aligning Structure to Text", and Algorithm 1. I checked it against Appendix B "Implementation Details and Hyperparameters" and against how §4 uses the method. I read the whole paper for context.

### Weaknesses (most important first)

#### 1. The degree gate, the claimed main contribution, is under-specified in the Method section
§3.1 is one motivation paragraph, one equation and one paragraph. Everything a reader needs to apply or judge the gate is either missing or scattered across §4 and Appendix B:
- **The τ0 grid and range are not in the Method section.** It says only "the single scalar $\tau_0$ is chosen on validation cold-start nodes" (and Algorithm 1: "select $\tau_0$ on $V_{\mathrm{val}}$"). The grid `$\tau_0 \in \{0.1, 0.5, 1.5, 3.0, 8.0, 20.0\}$` appears only in Appendix B. The grid matters to the results: on arXiv, validation picks 20, the top of the grid, on every seed, and the gate then loses to a constant weight. The paper widens the grid to 500 for PGJ only (§4 "Chronological arrival", Table 15 caption: "DEAL's gate and the two-tower's use the grid $[0.1, 20]$"). For LEAP, τ0 also sits at the top of the grid on every split. So the grid upper bound is effectively a second hyperparameter. The Method section should state the grid, say that it was widened for arXiv, and say how a practitioner should pick the range (e.g., relative to the mean or median observed degree). The abstract's "once $\tau_0$ may exceed 20" points readers to a definition the Method section does not give.
- **The selection criterion is incomplete.** Appendix B says "selected strictly on validation cold-start MRR". The paper never says which candidate set the validation MRR uses (500 random or 100 degree-matched negatives), or whether τ0 is re-chosen for the degree-matched and full-ranking evaluations (Table 10 caption: "validation edges ... held fixed"). It also does not say whether τ0 is chosen per seed, per encoder or per text encoder.
- **Selected τ0 values are never reported** for the five main graphs, only for arXiv (50) and LEAP (20). Readers will want to know whether τ0 tracks graph density (WikiCS mean degree 25 vs. Cora ~2). That would also back up the "cross-degree calibration" reading.
- **The calibration is ambiguous.** "The scalar calibration moments $(\mu_S, \sigma_S, \mu_T, \sigma_T)$ are estimated strictly on random non-isolated pairs inside $V_{\mathrm{obs}}$." For two observed nodes, which structural score is computed: $\langle P_S s_u, s_{u'}\rangle$ (structure–structure) or $\langle P_S s_u, Q\,t_{u'}\rangle$ (structure–mapped text, the form used at test time)? The two have different distributions, and the z-scoring decides the relative scale that τ0 then trades off. Appendix B ("LEAP port") also says "LEAP is z-scored on random **validation** pairs before fusion, like \method's scores", which contradicts §3.1's "inside $V_{\mathrm{obs}}$". One of the two is wrong, or the protocols differ between methods.
- **No general form.** The intro says the rule "applies to any structural score", but Eq. (fused) is written only with PGJ's $\langle P_S s_u, \hat{s}_v\rangle$. The gate is applied to two-tower, DEAL and LEAP scores in §4, so a generic statement would make it reusable: $w(d_u)\,z(s_{\text{struct}}(u,v)) + (1-w(d_u))\,z(\cos(t_u,t_v))$ with $z(\cdot)$ the calibration.
- **New-to-new links are undefined for fusion.** §3.3 defines a structure-only new-to-new score $\langle P_S \hat{s}_{v_1}, \hat{s}_{v_2}\rangle$, but the fused score needs $d_u$. With $d=0$ the gate reduces to text, which makes Q irrelevant for new-to-new fusion. Say this, or say that fusion is only used for new-to-existing links.

#### 2. The motivation in §3.1 frames the gate as a reliability estimate, which §4 later rejects
§3.1 motivates the gate with per-node variance: "observed structural vectors $s_u$ have low variance" on WikiCS, and "low-degree nodes carry higher structural variance". The title says "How Much to Trust Structure". But §4 ("Where the gate's gain comes from") concludes "We therefore read $w(d_u)$ as a degree-dependent calibration of structure against text across candidates, not as an estimate of how reliable each node's structure is". The Conclusion says the same. The Method section should give the motivation the paper ends up supporting, or at least say that the variance story is the original intuition and §4 revises it. The variance claims also have no evidence or reference anywhere in the paper; no table reports per-degree structural variance.

The functional form $d/(d+\tau_0)$ is never motivated either. It has a natural reading as a shrinkage or credibility weight (like $n/(n+k)$ in empirical-Bayes or Bühlmann credibility, with τ0 as a pseudo-count). One sentence on that, or on why this form was chosen over e.g. a logistic in $\log d$, would help. §4 compares against per-degree logistic fits, but the Method section does not say that the form was fixed in advance.

#### 3. Key parts cannot be reimplemented from the Method section plus Appendix B
- **The embedding dimension $k$ is never stated as a hyperparameter.** It appears only inside the motivation sentence "Evaluating text similarity only inside a $k = 128$ subspace". The heterophilic section implies $k=32$ on WebKB ("top 32 adjacency eigenvalues"), and the cross-graph section uses 64 ("a 64-dimensional text subspace"). Appendix B gives no $k$ per dataset.
- **"one regularized degree-smoothed propagation step on $G_{\mathrm{obs}}$"** appears in §3.2, Algorithm 1, Appendix B and the factorial control, but is never defined: no formula, no regularizer, no self-loop weight. The factorial section shows it carries real signal ("its score comes entirely from the post-training propagation step (0.126 on Cora ...)"). It is part of the method and needs an equation.
- **The SIGReg-JEPA objective is not written out for the homophilic case.** The invariance term (MSE between $f_S(u)$ and $f_S(v)$?) and its weighting with SIGReg are given only for the bilevel variant ("We minimize $\mathbb{E}\|P^\star(Z) z_u - z_v\|_2^2 + \lambda \, \mathcal{L}_{\mathrm{SIGReg}}(Z_{\mathrm{unif}}) / B$"). The scaling is confusing: Eq. (SIGReg) multiplies by $B$, the bilevel loss divides by $B$ again, and Appendix B gives "SIGReg weight $0.05$" for one variant and "$2.0 / B$" for the other. The sentence "Scaling the integral by batch size $B$ maintains full effective rank against mean squared error (MSE) invariance" is hard to parse and unsupported.
- **What $P_S$ is on homophilic graphs is never stated.** §3.2 defines $P_S$ only "On heterophilic graphs ... fit a symmetric ridge structural link operator $P_S$ strictly on $E_{\mathrm{obs}}$". Yet Eq. (fused), §3.3 and Algorithm 1 ("Compute structural embeddings ... and operator $P_S$") use $P_S$ everywhere. The cross-graph section implies $P_S = I$ ("With an identity link operator"). State $P_S = I$ for the homophilic encoders. Also specify the ridge objective and penalty for the heterophilic $P_S$, and which $P_S$ the bilevel encoder uses at inference (the last batch's $P^\star(Z)$? a full-data refit?).
- **Spectral-PPR formula.** In "$s_u = \sqrt{|V_{\mathrm{obs}}|} \, V_{u,k} \odot |\tilde{\lambda}_k|^{1/2}$" the subscript $k$ reads as the $k$-th mode, not modes $1..k$. Write $V_{u,1:k} \odot |\tilde{\boldsymbol\lambda}_{1:k}|^{1/2}$. It is also not stated whether the leading (trivial or near-trivial) eigenvector of $A_\tau$ is dropped, which the theory requires ("top-$k$ non-trivial").
- **Default anchor set.** Algorithm 1 takes "anchors $\mathcal{A} \subseteq V_{\mathrm{obs}}$" as input, but neither §3.3 nor Appendix B says which anchors the main results use. Presumably all non-isolated observed nodes, given "$m = \mathrm{All}$" in Figure 3.
- **"Epoch"** for a random-walk pair sampler is undefined (Appendix B: "120 epochs on Cora ..."; §4: "a capped number of PPR-walk steps"). Give the number of steps or pairs per epoch, and the embedding initialization for the main runs (only the factorial control gives std 1.0).

#### 4. Ordering and forward references make §3.1 hard to read first
Putting the main contribution first is reasonable, but §3.1 uses $s_u$, $P_S$, $\hat{s}_v$ and $\bar t$ before they are defined ("where $\hat{s}_v$ is the new node's text mapped into the structural space (Section~\ref{sec:alignment})"). The split notation $V_{\mathrm{val}}, V_{\mathrm{test}}$ is used in §3.3 and Algorithm 1 but defined only in §4.1. The first paragraph of §3.1 is mostly results with forward references ("outperforms text cosine and the Sup-MLP baseline, though not a tuned two-tower text model (Section~\ref{sec:two_tower})"), not method. Two options:
(a) Open the section with a short problem-setup paragraph (split, $d_u$, a generic structural score $s(u,v)$, text cosine) so §3.1 is self-contained and generic. Then §3.2–3.3 are "PGJ: one label-free structural score".
(b) Keep §3.1 first but write it entirely in terms of a generic score.
Either one also fixes the issue in Weakness 1 that the gate is written only in PGJ's terms.

#### 5. Terminology and notation are inconsistent and overloaded
- **"Gate" never appears in the Method section**, while the abstract, intro, §4 and Conclusion call it "the degree gate". The Method section uses "degree-adaptive fusion", "mixing rule" and "fusion". Introduce "degree gate" in §3.1, since it is the paper's term for the main contribution.
- **The acronym does not match the name**: "Platonic Graph Alignment (\method)" with `\method` = PGJ (intro and Algorithm 1 caption). Readers will look for the "J".
- **"Regularized Spectral-PPR oracle"** (§3.2 paragraph title): "oracle" is wrong here. This is an ordinary, deployable encoder, and Theorem 2 already uses "structural oracle" for $L^\star$, which sees the unseen node's edges. Elsewhere it is just "Spectral-PPR".
- **Encoder names vary**: "Uniform-marginal neural SIGReg-JEPA", "uniform-marginal SIGReg-JEPA", "SIGReg-JEPA", "neural SIGReg-JEPA", "symmetric bilevel SIGReg + $P^\star(Z)$", "symmetric neural bilevel", "neural bilevel SIGReg + $P^\star(Z)$ JEPA". Pick one name per encoder.
- **Overloaded symbols**:
  - $d$: text dimension ("$f_T(x_u) \in \mathbb{R}^d$", "$d = 300$") vs. degree ($d_u$; and the intro and abstract write "$w = d/(d+\tau_0)$" with bare $d$ = degree).
  - $M$: latent states (§2) vs. SIGReg slices (§3.2).
  - $\lambda$: eigenvalues vs. ridge penalty ($W_\lambda$) vs. SIGReg weight ($\lambda\,\mathcal{L}_{\mathrm{SIGReg}}$).
  - $D$: $\mathrm{diag}(p)$ (§2) vs. degree matrix in $A_\tau = (D+\tau I)^{-1/2}\ldots$; plus $D_S, D_T$ as marginals.
  - $m$: anchor count vs. means $m_S, m_T$ vs. modality index $m$ in §2.
  - $\tau$ (spectral regularizer) vs. $\tau_0$ (gate).
  - $\epsilon$: bilevel ridge vs. entropic GW.
  - $k$: dimension vs. "$k$-NN" and $k_{\mathrm{nuis}}$.
  The $d$ and $\lambda$ clashes matter most, because they sit in the gate and alignment equations.

#### 6. Unsupported or loosely stated claims in the motivation
- "Unregularized Stiefel Procrustes ... assumes isotropic text covariance and sufficient anchors $m \gg d$." Procrustes does not assume isotropy. It simply ignores the covariance. A sharper and more useful motivation is available: the polar factor of $W_\lambda$ interpolates between orthogonal Procrustes (polar of $S^\top T$, the $\lambda\to\infty$ limit) and whitened Procrustes (as $\lambda\to 0$), so GCV picks where to sit on that path. That explains why no "whitening toggle" is needed better than the current wording does.
- "On heterophilic graphs ..., alternating updates of encoder and predictor stall at the $P = 0$ saddle point." This has no evidence, reference or ablation.
- "8\% to 20\% of observed nodes become isolated" and "mean degree 1.7 to 3.1" are given with no table. The first may be right, but it should point to a table, or to the appendix with per-graph numbers.
- "Evaluating text similarity only inside a $k = 128$ subspace also discards fine-grained lexical detail" is a reasonable intuition, but it is stated as fact with no pointer to evidence (e.g., the cross-graph PCA comparison in §4).
- "We resolve this marginal mismatch" overclaims. Uniform-node SIGReg regularizes a uniform marginal for the anti-collapse term, but the invariance term still uses degree-weighted PPR pairs, so the learned geometry is not the uniform-marginal operator of the theory. "Reduce" or "address" is safer. §5 Limitations ("the theory assumes whitened population encoders that share one marginal") already concedes this.

#### 7. Implementation trivia in the main text, missing essentials
The Method section spends space on details a reader does not need to understand or reproduce the method, while omitting items from Weakness 3:
- "Because the integrand is even in $t$, quadrature over half-domain knots $t \ge 0$ halves compute with exact numerical equivalence." This is repeated in Appendix B.
- The GCV complexity sentence "$O(\min(m, d)^2 \max(m, d))$ ... scales to 4096-dimensional embeddings in seconds".
Move both to Appendix B and use the space for the τ0 protocol, $k$, the propagation step and the full SIGReg-JEPA loss.

The word "strictly" ("estimated strictly on", "strictly on observed anchors (zero validation or test leakage)", "strictly on $E_{\mathrm{obs}}$") is used as an intensifier 3 times in the section and many times elsewhere. One clear leakage statement in §4.1 is enough.

#### 8. Algorithm 1 mixes the general gate with PGJ-specific steps and omits outputs
- The caption is "Platonic Graph Alignment (\method)", yet the algorithm contains the gate (Stage 3), which the paper presents as score-agnostic.
- Stage 3 does not give the τ0 grid or metric.
- Stage 1 lists three encoder options but not which one produces a non-identity $P_S$.
- There is no RETURN or output line.
- The cold-start step says "set $s_u \leftarrow \mathrm{normalize}(s_u - m_S)$ for observed candidates". That normalization must also happen *before* Stage 3 calibration and before computing $m_S$-centered anchors, but the ordering in the algorithm puts it after calibration.
- It is unclear whether the calibration moments are computed on centered and normalized embeddings, which they must be for the z-scores to match test-time scores.

#### 9. Text-score preprocessing is inconsistent between fusion and alignment
The fused text term uses $\langle \bar{t}_u, \bar{t}_v\rangle$ with "$\bar{t}_u$ ... the $\ell_2$-normalized full-dimensional text embedding", which is uncentered. Alignment centers text by $m_T$ first. §4 "Cross-Graph Hub Transfer" mentions "centered text cosine" as a separate variant. State whether the text-cosine baseline and the fused text term are centered. On anisotropic encoders (FastText, RoBERTa) centering changes cosine a lot, so this affects the baseline comparison.

#### 10. Minor
- "$Q Q^\top = I_k$" plus "$Q$ is row-orthonormal: it is an isometry on its $k$-dimensional row space" is correct and useful. But "project $W_{\lambda^\star}$ onto the Stiefel manifold" should say which Stiefel manifold ($\mathrm{St}(k,d)$, i.e., $k\times d$ row-orthonormal).
- The GCV numerator is missing the $1/m$ of the standard form. This is harmless for the argmin, but add it or note it.
- The bilevel ridge $\tilde{P}(Z) = (\frac{1}{B} Z_u^\top Z_u + \epsilon I)^{-1} (\frac{1}{B} Z_u^\top Z_v)$ solves $Z_u P \approx Z_v$ (row convention), whereas the loss applies $P^\star(Z) z_u$ (column convention). This is irrelevant after symmetrization but worth a word, or define $Z_u, Z_v$ explicitly (they are never defined).
- "$\tau$ set to the mean positive observed degree": "positive" should be "nonzero".
- §3.2's heading "Topology-Only Structural Encoders" plus the sentence "trained on $G_{\mathrm{obs}}$" is inaccurate for Spectral-PPR, which is not trained. Say "computed or trained".
- The method name "JEPA" is defended by the theory, but the deployed neural encoder is an embedding table with an MSE invariance term and SIGReg, with no predictor network in the homophilic case. One sentence saying that this is the identity-predictor JEPA of Theorem 1 would prevent confusion.

### Strengths (most important first)

1. **The core rule is simple and cheap.** One scalar τ0, a closed-form weight $d_u/(d_u+\tau_0)$, and a clean fallback ("When $d_u = 0$, $w(0) = 0$ falls back to calibrated text similarity"). It is easy to state, easy to apply to other scorers (which §4 does with two-tower, DEAL and LEAP), and the Method intro says plainly that the rule, not the encoder, is the contribution.
2. **Leakage control is explicit.** Calibration on observed pairs, GCV on observed anchors only, τ0 on validation nodes, and encoders built on $G_{\mathrm{obs}}$ without text or negatives. Each statistic says what data it uses.
3. **The alignment step is closed-form and tuning-free.** Ridge with GCV-selected λ, then a polar projection, with the GCV formula given explicitly. The text honestly notes its limits: "GCV optimizes the prediction error of the pre-polar ridge map, so the quality of the final $Q$ is an empirical finding ..., not a whitening guarantee", and "$Q$ is row-orthonormal: it is an isometry on its $k$-dimensional row space, not on the full text space".
4. **Honest caveats inside the Method section.** For example, "This symmetrized batch ridge solution is a heuristic: it generally differs from the exact symmetry-constrained ridge minimizer". This is the right tone for an ICML reviewer.
5. **Choices are tied to the theory where possible.** The uniform-node SIGReg is motivated by the marginal mismatch flagged in §2. The signed / magnitude mode selection and $P_S$ follow Theorem 3. The PPR eigenvalue transform $\tilde\lambda = (1-\alpha)\lambda/(1-\alpha\lambda)$ is given explicitly.
6. **A training-free variant (Spectral-PPR)** next to the neural encoder gives a strong, reproducible baseline inside the method and supports the cost claims in §4.
7. **Algorithm 1 gives a usable stage-by-stage overview** (encoder → map → calibration → inference), including the exact centering and normalization of $\hat s_v$.


## Phase 4 review: Experimental Setup and Main Results

Scope: `\subsection{Experimental Setup}` and `\subsection{Main Results}` in `\section{Empirical Studies}` of `paper/main.tex` (lines 238–263), with Table 1 (`tables/tab1_main.tex`) and Figure 4 (`figs/fig4_main_comparison`). I read the rest of the paper for context. I checked every number in the two subsections against Table 1.

### Weaknesses (most important first)

#### 1. Some results in the text are in no table, and one omitted row is a loss
- "GraphSAGE-ColdStart collapses to 0.110 MRR on SBERT (and Text-kNN-Struct lags on sparse Cora at 0.289)". Both baselines appear in the Setup's list of baselines ("Baselines include raw text cosine, Sup-MLP-Link …, GraphSAGE-ColdStart …, Text-kNN-Struct …"), but neither has a column in Table 1 or any other table. A reader cannot check these numbers. The second claim also does not say which encoder it uses or what Text-kNN-Struct "lags" behind. If this is Cora SBERT, 0.289 is *above* SIGReg structure-only (0.284) and Spectral-PPR structure-only (0.255), so "lags" would be misleading. Either add both baselines to Table 1 or an appendix table on all rows, or drop them from the list of baselines.
- "In the extended 20-pair sweep, run with the earlier aligner and also covering Platonic-Wiki-BERT on CiteSeer and PubMed, CiteSeer Platonic-Wiki-BERT is the sole configuration where Sup-MLP-Link edges ahead (0.224 versus 0.218)." Table 1 includes Platonic-Wiki-BERT rows for WikiCS and Cora, but not for CiteSeer and PubMed. The one omitted row it mentions is the only loss. A reviewer will read this as selective reporting, even though the text admits it. Either put all four Platonic-Wiki-BERT rows in Table 1, or move them all to an appendix table.
- "its Mutual-10NN alignment drops to 0.074 to 0.168": no table gives this, and nothing gives Mutual-10NN values for the other encoders to compare against. "Drops" from what?
- "Fusion raises WikiCS LLM2Vec further to 0.564 MRR (0.962 ROC-AUC)": the Setup says MRR, Hits@10 and ROC-AUC are reported, but Table 1 shows only MRR. The Hits@10 and ROC-AUC for the main table are not in the paper.

#### 2. No statistical uncertainty for the main table, and claims rest on ties within noise
- Table 1 says "3 seeds" but gives no std or interval. Figure 4(a) has no error bars, while panels (b) and (c) do. Table 6 shows seed stds of roughly 0.003–0.01 MRR on these same splits. Many claims in Main Results rest on smaller margins:
  - "neural SIGReg-JEPA matches or exceeds Spectral-PPR … in fused MRR on 8 of 16 rows". Several of these 8 rows are exact ties or 0.001 apart (Cora RoBERTa 0.416/0.416, CiteSeer RoBERTa 0.496/0.496, CiteSeer LLM2Vec 0.485/0.484). The count of 8 is correct, but it means little.
  - "It leads … in fused MRR on both BookHis rows (0.511 versus 0.503 …, 0.461 versus 0.450)": no uncertainty is given.
  - The bold marks in Table 1 separate values that differ by 0.001 (CiteSeer LLM2Vec 0.485 vs 0.484; Cora SBERT 0.402 vs 0.401).
- The same SIGReg-JEPA configurations get slightly different numbers in Table 1 and Table 6 (Cora SBERT fused 0.401 vs 0.397, structure-only 0.284 vs 0.287; CiteSeer SBERT structure-only 0.322 vs 0.310; WikiCS SBERT 0.432/0.458 vs 0.428/0.456). That shows rerun variance of about 0.004–0.012 MRR. It is larger than many of the Table 1 margins and is not discussed in Main Results.
- Recommendation: report mean ± std (or 95% CIs) in Table 1, add error bars to Fig. 4(a), and phrase the encoder comparisons as "comparable" where the gaps are inside the noise.

#### 3. The evaluation protocol leaves out details a reviewer will need
- **Candidate pool.** "ranked against 500 strictly filtered non-neighbor candidates": the text does not say where the candidates come from (V_obs only? all nodes?), what they are filtered against (the full graph's edges, or only E_obs plus test edges?), or whether candidates are sampled per edge or per query node. The paper later says negatives are uniform over observed nodes (in effect, since the LEAP appendix says "negatives … drawn from observed nodes only"). Uniform negatives are mostly low-degree, so a degree-dependent score gains from popularity. The paper deals with this later (Tables 9, 10, 13), but the Setup should state it, and it should say that Table 1 uses random negatives.
- **Which links are evaluated.** Table 1 covers only new-to-existing links. Section 3 also defines a new-to-new score. The Setup should say whether test-to-test and test-to-validation edges are dropped, and whether validation nodes ever appear as candidates.
- **Edge caps.** "at most 3,000 new-to-existing test edges … per split". For WikiCS (about 216k edges) and BookHis this is a small sample. Uniform sampling is fine, but say how many test edges Cora and CiteSeer actually have, and whether the same sampled edges are used across all methods. Per the Table 1 caption, the matching text cosine scores suggest they are.
- **"matched 1:1 ROC-AUC"** is not defined. One random negative per positive? The same negatives as the MRR candidates?
- **Tuning of the structural encoder.** In the Setup and Appendix B, the number of epochs differs by dataset (120/140/100), and the training-cost paragraph says "SIGReg-JEPA's settings were tuned earlier in development". The paper never says whether that tuning used validation or test MRR. Only τ0 is stated to be chosen on validation. This is the most likely leakage question a reviewer will ask. State that every tuned setting (epochs, k = 128, SIGReg weight, α, τ grid) was chosen on validation, or admit that it was not.
- **Per-row best on test.** "The better fused score beats …" and the Fig. 4(a) choice of "the strongest text encoder per graph" both pick a winner on test results. The caption says each variant alone also beats text cosine, which limits the harm. But Fig. 4(a)'s encoder choice is not text cosine's best encoder on PubMed (SBERT 0.382 > RoBERTa 0.377). The rule seems to be "strongest fused result", which is chosen on test. State the rule.

#### 4. Baselines are weak or come from another run
- Sup-MLP-Link is untuned ("fixed settings", as Section 4.3 admits) and scores *below* text cosine on Cora SBERT (0.326 vs 0.341), Cora RoBERTa, all CiteSeer rows and PubMed SBERT. A supervised link model that loses to raw cosine on the text it is trained on suggests it is under-tuned. Its input is not described either: concatenated pair text? A Hadamard product? With 3:1 negatives it may simply fail to learn a ranking. So the claim that the fused score "beats … Sup-MLP-Link … on every row" carries little weight. Since the tuned two-tower model exists, Table 1 could show it in place of, or next to, Sup-MLP, at least for the 7 rows where it was run.
- BadView-SSL (0.02–0.13 MRR) is a strawman as the main table shows it. Section 4.6 shows the gap comes from anonymous features, not views. Table 1 still presents it as a main baseline, and the Introduction says PGJ "beats … bad-view SSL on every row". Either drop it from the main comparison or label it as an anonymous-feature encoder in the table.
- "Sup-MLP and BadView-SSL come from an earlier run on the same splits; identical text cosine scores across the two runs confirm identical splits and negatives." Matching text cosine confirms the test edges and negatives, but not that everything else (calibration pairs, validation edges) matched. Mixing runs in the main table is a reproducibility smell. Rerunning them would be cheap.
- GraphSAGE-ColdStart: the paper never explains how a zero-edge node is embedded (features only? a self-loop?). Without that, "collapses to 0.110" cannot be interpreted.
- DEAL, LEAP and the tuned two-tower model, the strongest baselines, are missing from Table 1 and Figure 4(a). Someone who reads only the main table and its figure gets a much more favorable picture than the paper's own conclusions ("link-supervised structure scores higher … on the larger graphs"). The figure guide says a reader should get the core claims from the key figures and tables. Here those would give the wrong claim. Consider adding the gated two-tower and DEAL columns to Table 1, at least for the SBERT rows.

#### 5. Text and captions that do not match the data
- Fig. 4 caption (a): "structure alone trails text cosine on the sparse citation graphs". PubMed is a citation graph, and in panel (a) PubMed RoBERTa structure-only (0.391) is *above* text cosine (0.377). Say "on Cora and CiteSeer".
- Table 1 caption: "structure-only scores trail text cosine on every public Cora and CiteSeer row and on PubMed SBERT". Spectral-PPR structure-only also trails text on PubMed RoBERTa (0.338 vs 0.377). Add it, or say "SIGReg-JEPA structure-only".
- "On dense WikiCS, structure alone already beats both text cosine and Sup-MLP-Link". This is false for the WikiCS Platonic-Wiki-BERT row: SIGReg structure-only 0.150 < Sup-MLP 0.208. Restrict it to the four public encoders.
- Fig. 4 caption (b): "so the gain comes from the fusion rule". A two-tower model doing about as well as SIGReg-JEPA under the same gate does not show that the gain comes from the rule. It shows that the structural source can be swapped. The evidence that the gain comes from the rule is the fixed-weight ablation (Table 10), which the figure does not show. Rephrase, or show gate vs. fixed-w in panel (b).
- Fig. 4 caption (b): "comes within 0.014 MRR … on the three Cora and CiteSeer configurations". Against Table 6's SIGReg numbers the largest gap is 0.013 (0.397 vs 0.384). Against Table 1's numbers for the same configuration it is 0.017 (0.401 vs 0.384). Two tables give the same configuration's numbers, so which one a claim uses changes whether it holds. Say which table each claim uses.

#### 6. Organization and redundancy
- Main Results holds only four short paragraphs. Its first paragraph repeats the Table 1 caption almost word for word ("The better fused score beats text cosine, Sup-MLP-Link and BadView-SSL on every row"). The Table 1 caption is about 120 words and does the subsection's job. Shorten one of them.
- Figure 4 sits in Main Results, but panels (b) and (c) are discussed in Sections 4.3 and 4.8. Readers meet two-tower and heterophilic results before their setup. Either split the figure or move it.
- The Setup mentions heterophilic datasets and "100 on WebKB" negatives, but not how many negatives Amazon-ratings and Roman-empire use, or their splits and seeds (5 seeds on WebKB appears only in the Appendix and the Fig. 4 caption).
- The Setup lists text encoders without saying why the encoder sets differ by graph (no OpenAI emb-3 on PubMed or BookHis, no LLM2Vec on Cora or BookHis). Presumably the released embeddings of wang2025generalization only cover some encoders. Say so in one sentence, since "16 configurations" is a headline number.
- "LLM2Vec … (4096-dim primary encoder)" is called "primary", yet the gate ablations, the degree analyses and most later tables use SBERT. Pick one.
- Small inconsistency: "5,278 undirected edges" for Cora and "179,287 undirected edges" for BookHis, but plain "edges" for the others. "Mean observed degree 25.1" is given only for WikiCS.
- The Platonic-Wiki-BERT paragraph says it "tests Theorem 1 under deliberate view-kernel mismatch". But these rows use the *earlier* aligner (dagger), so they confound mismatch with the aligner. Its sentence "Trained to match short Wikipedia sentences against visual photographs" is an informal description of the encoder's training. Check it against the cited release.

#### 7. Questions a reviewer would ask that the sections do not answer
- How sensitive are the results to k = 128, the 500-negative count and the 70/15/15 split ratio?
- What is the distribution of τ0 chosen on validation per graph? Is it stable across seeds? Section 4.3 reveals it often hits the grid ceiling of 20 for LEAP and arXiv, but the Setup never shows PGJ's own choices.
- Why 3 seeds on graphs where a single run takes seconds (Table 7)? More seeds would cost little and would settle the ties in Weakness 2.
- Does "strict zero-edge" also hold for validation nodes at test time? Are validation nodes' edges ever added back before scoring test nodes?

### Strengths (most important first)

1. **Leakage control is explicit and sound in design.** All val/test-incident edges are removed before structural encoding, GCV alignment and calibration. GCV runs only on observed anchors. τ0 is the only fusion setting chosen on validation. Table 1 states that identical text cosine scores across runs confirm identical splits and negatives, a good sanity check.
2. **The numbers I checked match.** The counts "14 of 16" (structure-only) and "8 of 16" (fused), "all five PubMed and BookHis configurations", the BookHis fused pairs, "0.369 and 0.307 versus 0.461", and the caption's "smallest margin 0.045, CiteSeer SBERT" all agree with Table 1. Each fused variant beats text cosine on every row, so the headline claim does not depend on choosing the better variant.
3. **Honest framing of where structure alone fails.** Main Results and the Table 1 caption state plainly that structure-only trails text cosine on Cora and CiteSeer and that the gains come from fusion. Figure 4(b), shown next to the main results, puts a supervised tower above PGJ on 4 of 7 rows. That candor is unusual and helps credibility.
4. **Broad coverage.** Five TAGs that range from sparse (degree 1.7–3.1) to dense (25.1) and up to about 42k nodes, five frozen encoders from RoBERTa to 4096-dim LLM2Vec, and heterophilic and negative-control graphs set out in the Setup.
5. **A deliberate negative control.** Using Platonic-Wiki-BERT as a mismatched-view encoder is a good idea that ties the experiments to Theorem 1, though the confound with the earlier aligner weakens it (Weakness 6).
6. **Figure 4 is clean.** It uses sans-serif fonts at a readable size, consistent colors across panels (gray for text cosine, purple for SIGReg), a y-axis starting at zero, and error bars in (b) and (c). Panel titles state the question each panel answers.
7. **Two structural encoders** (trained SIGReg-JEPA and training-free Spectral-PPR) are compared on every row, so the conclusions do not hinge on one encoder.


## Phase 4 section review: "The Gate across Structural Scores" (Sec. `sec:two_tower`)

Scope: main.tex lines 265–306 (two-tower paragraph, "Is the degree gate needed?", "Where the gate's gain comes from.", "Comparison with DEAL.", "Comparison with LEAP.", "Chronological arrival on ogbn-arxiv.", "Training cost.") and tables tab6, tab7, tab10, tab12, tab13, tab14, tab15. I read the whole paper for context and checked about 70 numbers in the text against the tables. Except for the items listed under W4 and W9, the text matches the tables.

Size: about 2,200 words of text in 13 paragraphs, plus 7 tables (5 of them `table*`). This one subsection is about a third of the main body's experiments.

---

### Weaknesses (most important first)

#### W1. The hyperparameter grids are not the same for all methods, and several selections land on the edge of the grid. This affects the comparison that carries the main claim.

- **The τ0 grid was widened for PGJ on arXiv after a test result, and not for every method.** "Chronological arrival" paragraph: "\method's gate does not beat a constant weight with degree-matched negatives ($-0.003$ for SIGReg-JEPA, $-0.020$ for Spectral-PPR), so here we widen the grid to 500". As written, a test-set failure triggered the change. Validation choosing the grid edge (τ0 = 20 on every seed) is a valid reason to widen, but the sentence should give that reason, and the same rule should then apply everywhere. It does not:
  - LEAP gets `gate_wide` on arXiv.
  - DEAL keeps [0.1, 20] on arXiv even though "DEAL chooses 20 on every seed" (tab15 caption).
  - The two-tower also keeps [0.1, 20], and the paper does not report which τ0 it chose. The finding "for the two-tower model it no longer beats a constant weight (0.584 versus 0.586)" therefore comes from the narrow grid.
  - The arXiv comparisons "DEAL with the gate (0.685, 0.642) both beat gated \method" and "the gate … helps DEAL" both mix grids.
- **PGJ's own τ0 probably also reaches the grid edge on the random splits.** The appendix grid is {0.1, 0.5, 1.5, 3, 8, 20}. The text says the gate's weight at degree 1 is "between 0.05 and 0.11". The value 1/(1+20) = 0.048 rounds to 0.05, and 1/(1+8) = 0.11. So some configurations choose τ0 = 20, the edge, on the random splits too. The paper never reports the chosen τ0 per graph and method. Tab10, the central table, uses the narrow grid. Report the chosen τ0 values, and either rerun tab10 and tab6 with [0.1, 500] or state that the edge was hit.
- **Training-length caps hit for the baselines.**
  - DEAL: "DEAL's selected training length was the longest in the grid on most splits" (tab12 caption). DEAL trains in 6 to 58 s (tab7), so extending its grid is cheap, and the paper does not say why it was left as is.
  - LEAP: in tab7, "LEAP epochs trained" is 10,000 on PubMed for every split and up to 10,000 on WikiCS and BookHis. LEAP stops 1,000 epochs after its best checkpoint, so it had not converged.
  - Both captions admit the numbers "may understate" the baselines. The abstract still says, without that qualifier, "\method beats … LEAP on all five graphs".
- **Grids that are never given.** The paper never gives the grid for the fixed weight w or for the prior weight β, or the two-tower's 8 settings. "Gate vs. best constant weight" is only fair if w has at least as fine a grid as τ0 (6 values). Two signs that the w grid may be coarse or may exclude w = 1:
  - "DEAL + fixed w" is below DEAL alone on CiteSeer (0.458 vs 0.471).
  - The two-tower's "Fused (fixed w)" is below the tower alone on WikiCS SBERT (0.438 vs 0.440).

#### W2. The arXiv result weakens the headline claim more than the text admits, and the closing comparison there is a rescue.

- **On arXiv, the gate's advantage disappears once a popularity term is allowed.**
  - "A constant weight plus the prior beats the gate on every candidate set but exact-degree".
  - "Text cosine plus a $\log(1+d_u)$ prior alone" (no structure at all) beats both gated PGJ variants with random negatives (0.675 vs 0.658 and 0.603) and under full ranking (0.119 vs 0.105 and 0.088; tab15).
  - Under full ranking, the most realistic protocol, even gate + prior loses to fixed w + prior (0.109 vs 0.120; 0.114 vs 0.119).
- **The pattern matches the random splits.** In tab10 the fixed weight plus prior ties or beats the gate on the dense graphs: WikiCS and BookHis with random negatives, Spectral-PPR on WikiCS under full ranking (tab13), and 3 of the 4 matched "ties", where fixed + prior is numerically higher. So the gate's advantage over a popularity-aware constant is concentrated on the sparse graphs under random splits. Neither the subsection nor the conclusion says this plainly. The conclusion says "the gate still beats one constant weight", which is true only against a constant without the prior.
- **On arXiv the gate helps 2 of 4 scorers (PGJ with the widened grid, and DEAL) and does not help the two-tower or LEAP.** The second "main finding" in the introduction, that the gate carries over to other scorers, rests on random splits only. The abstract says "On random node splits", but the introduction's "Second, …" does not.
- **The rescue sentence.** "Chronological" paragraph 3: "though not \method with the gate and the prior, which the baselines were not given." The comparison is one-sided by construction. The margins are also small:
  - random: 0.689 vs DEAL + gate 0.685 (+0.004);
  - matched: Spectral + gate + prior 0.661 vs LEAP + fixed w 0.661 (a tie).
  Either give the baselines the prior or drop the clause.
- **What the method is changes between sections.** In tab10, gate + prior is the best entry in 18 of 20 cells, but the text decides "so we keep the prior-free gate". It justifies this with the WikiCS gain (0.466 → 0.506 random, 0.599 → 0.602 matched) and passes over the BookHis gains: random +0.045 for Spectral-PPR (0.450 → 0.495), matched +0.011. On arXiv the paper then reports gate + prior as "\method's best scores". The paper should choose one definition of the method and use it throughout.

#### W3. The analysis in this subsection contradicts the paper's motivation and title, and the paper does not reconcile the two.

- **The motivation.** The title "How Much to Trust Topology", the introduction ("what its neighborhood says is more reliable the more edges it has") and Sec. 3.1 ("low-degree nodes carry higher structural variance") all motivate the gate as a measure of how reliable each node's structure is.
- **The analysis.** The subsection then concludes: "We therefore read $w(d_u)$ as a degree-dependent calibration of structure against text across candidates, not as an estimate of how reliable each node's structure is." The evidence supports that reading:
  - exact-degree candidates mostly tie (7 of 10);
  - the weight that best separates positives within a bucket is almost flat (0.21–0.46 → 0.40–0.57), while the gate is steep (0.05–0.11 → 0.71–0.90).
- **The two-tower is a text model.** Its score for an existing node comes from that node's text, not its topology, yet the gate improves it on every row. So the gate helps even when there is no topology to "trust". The subsection title and the introduction still call it a "structural score" ("carries over to another scorer"). This finding is the best evidence for the calibration reading, and the paper should say so explicitly. It suggests the gate works as a degree-dependent re-weighting or popularity adjustment of any edge-trained score.
- **The framing that follows.** The title, abstract and introduction should present the gate as a cross-degree calibration, not as a measure of trust in topology. Otherwise a reviewer will point out that the paper's own mechanism analysis contradicts its title.

#### W4. The statistical reporting is uneven, and rerun noise is about as large as the claimed margins.

- **Tab10 resamples edges, tab13 resamples queries.** Tab10's "95% paired bootstrap interval over test edges" resamples edges. Edges that share a new node are correlated, so this understates the variance. Tab13, tab14 and tab15 resample whole queries. Tab10 carries the headline "excludes zero in all 20 cases", so it should use the query bootstrap.
- **Tab6 (two-tower) shows no standard deviations or intervals.** The text still says "within one to two seed standard deviations", and the introduction claims the gate improves the tower "on all seven configurations" with no test. The smallest margin is CiteSeer SBERT, 0.478 vs 0.471.
- **Rerun drift.**
  - Tab6 reruns SIGReg-JEPA. Its numbers differ from tab1 by up to 0.012 structure-only (CiteSeer SBERT 0.310 vs 0.322) and 0.004 fused (Cora 0.397 vs 0.401).
  - The text says "Fused SIGReg-JEPA stays ahead on Cora and CiteSeer by 0.005 to 0.014". These margins are no larger than the drift, so that comparison is a tie, and the text should call it one.
- **One cell, three values.** Spectral-PPR fused MRR on CiteSeer SBERT with random negatives is 0.483 in tab1, tab6 and tab10, 0.478 in tab12 and 0.482 in tab14. The matched cell is 0.667 in tab10 and tab14 and 0.665 in tab12. The DEAL paragraph's "Spectral-PPR ties it on CiteSeer" relies on the 0.478 value. With 0.483 the margin would be 0.012, about the size of other margins the paper counts as wins. Make the copies consistent or explain the difference.
- **Only SBERT.** The gate ablation (tab10 and tab13) uses SBERT only. The two-tower comparison is the only one with a second encoder.

#### W5. The subsection is long, its order is hard to follow, and it is redundant.

- **Order.** The subsection opens with a comparison of supervised baselines (the two-tower) before the ablation that carries the main claim. The ablation has to begin by explaining itself: "The two-tower comparison shows that the gate carries over …, but not what it adds". A clearer order:
  1. Is the gate needed (tab10).
  2. Why (tab13).
  3. Does it transfer to other scorers (two-tower, DEAL, LEAP). Consider merging tab6, tab12 and tab14 into one table with columns {alone, + fixed w, + gate}.
  4. Chronological split (tab15).
- **"Training cost" does not belong here.** It is about PGJ's efficiency, not about the gate. Move it to its own short subsection, or put the table in the appendix and keep one sentence.
- **Misplaced and duplicated material.**
  - The sentence "A fixed weight with the popularity prior ties the gate on BookHis … beats it for Spectral-PPR on WikiCS (by 0.007)" sits in the "score distributions agree" paragraph. It belongs with the full-ranking or prior discussion.
  - The "per-degree logistic" control appears both here (tab13) and in Sec. 4.4 ("A logistic regression on the two calibrated scores per degree bucket"). The two are reported separately with different conclusions about scope.
- **Repetition.**
  - "within 0.014 MRR" appears in the Fig. 4 caption, the tab6 caption, Related Work, Limitations and the conclusion.
  - The tab10 and tab13 captions restate the text's conclusions nearly word for word ("The gate beats a fixed weight on all 20 …"; "Most of its gain is in ranking existing nodes of different degrees against each other").
- **Paragraph length.** "Is the degree gate needed?" (272 words) and "Comparison with DEAL." (258 words) each make 4 or 5 separate points and should be split. The DEAL paragraph covers PGJ vs DEAL, DEAL + gate vs DEAL, gate vs constant, and DEAL + gate vs PGJ. This is guide rule S.1, one point per paragraph.
- **Tab15 is hard to read.** It has 17 rows, mixes grids, and leaves cells empty with "--". Grouping rows by scorer, with fixed / gate / + prior as columns, would make the comparison readable.

#### W6. Several numbers in the text appear in no table or figure.

- "the share of existing nodes with 16 or more observed edges is never more than 0.3 percentage points above their share among the true neighbors (for example, 2.1% versus 8.9% on Cora and 85.9% versus 85.6% on WikiCS)".
- "rises only from between 0.21 and 0.46 at degree 1 to between 0.40 and 0.57 at degree 16 or more, while the gate's weight rises from between 0.05 and 0.11 to between 0.71 and 0.90".
  - The gate's weight in the "16 or more" bucket must be an average over the bucket. No single τ0 gives both 0.05–0.11 at d = 1 and 0.90 at d = 16, so the text should say it is a bucket mean.
  - The comparison of weights would make a good small figure: weight against degree for the per-bucket LDA weight and for the gate. It is the clearest picture of the "cross-degree calibration" finding.
- "69.3 versus 93.3 on WikiCS" (mean degree of matched negatives versus positives).
- Put these in an appendix table so reviewers can check them.

#### W7. Some conclusions about the baselines are weaker than the data, while others are stronger.

- **Weaker than the data.** The DEAL paragraph ends: "a structure embedding trained with link supervision is a stronger input to it than \method's label-free structure on the larger graphs". But the paragraph's own count is "DEAL with the gate beats both \method variants in 17 of 20 … and ties in the other 3", and that includes Cora and CiteSeer (CiteSeer random: 0.504 vs 0.483 and 0.478). The restriction to "on the larger graphs" understates the result. The same applies to the abstract ("Link-supervised structure scores higher there") and to Related Work ("DEAL beats \method on the two densest graphs"), which mentions only DEAL without the gate.
- **Stronger than the data.**
  - Two-tower paragraph: "Most of \method's gain over text-only baselines therefore comes from degree-adaptive fusion". Tab6 shows that the structural source can be swapped for another; it is tab10 that attributes the gain to the gate. The "therefore" should point to tab10.
  - The Fig. 4(b) caption says "so the gain comes from the fusion rule". This has the same problem.

#### W8. The LEAP baseline depends on a modified reimplementation, and the paper gives no check that the reimplementation is faithful.

- LEAP scores far below text cosine on the sparse graphs (CiteSeer 0.171 vs 0.438; Cora 0.206 vs 0.341).
- The port trains the connector, which the released code leaves untrained, and changes how negatives are sampled.
- No experiment shows that the port reproduces LEAP's published numbers in LEAP's own setting.
- The abstract's "beats … LEAP on all five graphs" and the "43 to 59 times faster than LEAP" claim (a reimplementation without PyTorch Geometric that runs a validation check every 25 epochs) both rest on this port.
- The paper says "we have not established what separates them" about why the gate fails for LEAP. One obvious hypothesis can be tested: LEAP connects new nodes to high-PageRank anchors, so its score may already contain degree, and the gate then counts degree twice. Correlate each scorer's z-scored output with log(1 + d_u), for the two-tower, DEAL, LEAP and PGJ.

#### W9. Smaller issues

- **Rounding mismatches.** Some differences quoted in the text differ by 0.001 from the difference of the rounded table entries:
  - "0.005 to 0.014": the largest difference in tab6 is 0.013;
  - "0.013 to 0.031": CiteSeer SIGReg is 0.012;
  - "0.016 to 0.046": the BookHis Spectral difference is 0.045;
  - "by 0.015 to 0.047": the matched BookHis difference is 0.014;
  - "+0.058 random": 0.658 − 0.601 = 0.057.
  These probably come from unrounded values, but readers compute from the tables. Either quote differences of the rounded entries or add a footnote.
- **An ambiguous "it" in the tab10 caption.** "adding the same prior to the gate beats it in 18 of 20". "It" is meant to be "the fixed weight with the prior", but the sentence can also be read as "the gate".
- **"Best constant mixing weight".** The abstract and introduction use this phrase. The weight is chosen on validation, not the best on test. Write "a validation-tuned constant weight".
- **Fixed w + prior has two tuned parameters (w and β) while the gate has one.** A reader may ask whether the gate + prior row is compared at equal tuning budget.
- **Exact-degree coverage.** The exact-degree test covers only the edges with 100 same-degree candidates (12% on WikiCS, 44% on BookHis). That subset has lower degrees than the rest, so the comparison "ties with exact-degree, wins with random" mixes a change of candidate set with a change of edge population. Report gate minus fixed with random negatives on the same covered edges.
- **The training-cost comparison is uneven.**
  - The PGJ times include choosing τ0, but the two-tower times exclude choosing its fusion weight.
  - SIGReg-JEPA's settings "were tuned earlier in development", so they have no timed search. The paper says this honestly.
  - "Spectral-PPR … comes within 0.009 MRR of the degree-fused tower or exceeds it" combines a loss on SBERT with a win on LLM2Vec into one claim.

---

### Questions a reviewer would ask next

1. What τ0 is chosen on each graph, encoder and scorer? Does tab10 change with τ0 ∈ [0.1, 500]? Use the same grid for every scorer on arXiv.
2. What are the grids for the fixed weight w and for β? Does the fixed-w grid include w = 0 and w = 1?
3. Can tab10 be redone with the query-level bootstrap, and can tab6 show standard deviations or intervals?
4. Why does the gate help a text-only two-tower? Does each scorer's correlation with log-degree predict whether the gate helps (and explain LEAP)?
5. What happens on a second chronological or temporal dataset? With one arXiv split, the paper cannot tell whether the result is specific to arXiv.
6. How does a two-parameter degree-dependent baseline, such as w = σ(a + b·log(1 + d)), compare with the one-parameter gate, now that the gate's value is described as calibration?
7. Can the LEAP port be checked against LEAP's published setting?
8. What happens with DEAL's epoch grid extended, and with LEAP converged?

---

### Strengths (most important first)

1. **The ablation is well controlled.** Tab10 holds the calibrated scores, calibration, validation edges and candidates fixed and changes only the fusion rule. It tests random and degree-matched negatives, includes an explicit popularity prior and a degree-only ranker, and checks that the gate rows reproduce tab1 to within 0.004. This is the right experiment for a claim that a fusion rule matters.
2. **The mechanism analysis is real and modest.** Tab13 adds full ranking, exact-degree candidates, a check that the gate does not fill the top of the list with hubs, and a more flexible per-degree logistic. From these, the paper revises its own story to "cross-degree calibration, not per-node reliability". Few papers test their motivating intuition this directly and accept a less flattering reading.
3. **The paper reports its negative results.** It reports the gate failing for LEAP ("the gate is not a general-purpose fusion rule … we have not established what separates them"), the tuned two-tower beating PGJ, DEAL with the gate beating PGJ in 17 of 20, and the arXiv results. It also includes the explicit disclaimer "We do not claim that the JEPA structural encoder outperforms supervised link learning" and carries these results into the abstract and the Limitations.
4. **The baselines are strong and tuned on the same splits.** They include a tuned two-tower (loss, width, learning rate and stopping epoch chosen on validation), DEAL, and LEAP with every change to the port listed, including the untrained-connector bug in the released code. Every baseline is also given text fusion at a constant weight and through the gate, which is the fair way to test whether the gate carries over.
5. **The paper adds a chronological split** and widens its evaluation beyond random node splits, even though the result is unfavorable.
6. **The candidate protocols complement each other:** random, degree-matched, exact-degree and full ranking. The paper also says where degree matching is incomplete ("69.3 versus 93.3 on WikiCS").
7. **The cost section is careful and honest:** wall-clock time with standard deviations, single-setting and full-search times, parameter counts, and the admission that "label-free training as such is not cheaper than link-supervised training on the largest graph."
8. **The text and tables agree closely.** Apart from the items in W4 and W9, every number I checked in the text matches the tables.


## Phase 4 review: Empirical Studies after "The Gate across Structural Scores"

Scope: §"Where Structure Helps: Degree Breakdown" (Tables 8, 9), §"Choosing a Text Encoder without Labels" (Fig. 1), §"Capacity Versus View Control" (Table 4), §"Few-Shot Anchor Scaling" (Fig. 3), §"Heterophilic Graphs" (Tables 2, 11), §"Cross-Graph Hub Transfer" (Table 3). I recomputed the numbers quoted in the prose against the `.tex` tables.

### Weaknesses (most important first)

#### 1. Five of the six subsections do not test the paper's main claim, and several still run the older pipeline or no gate at all
The title, abstract and Figure 0 present the degree gate as "the paper's main contribution". Of the subsections reviewed, only *Degree Breakdown* tests the gate.
- *Choosing a Text Encoder*: "run with the earlier aligner" (Fig. 1 caption and prose), and it uses **structure-only** MRR, not the fused score that is deployed.
- *Capacity Versus View Control*: structure-only, two graphs, a 480-step budget (see W4).
- *Few-Shot Anchor Scaling*: "uses a simpler low-anchor aligner instead of GCV-Ridge-Polar", structure-only, with no gate.
- *Cross-Graph Hub Transfer*: New-to-New links, $k=64$, with no gate. It ends "We do not use cross-graph transfer in \method's scores."
- *Heterophilic Graphs*: compares fused with structure-only scores, but never asks whether the gate beats a constant weight there.

A reviewer will read these as left over from an earlier framing (Platonic alignment as the contribution). They take about 1.5 columns plus 3 tables and 2 figures. **Suggestion:** keep *Degree Breakdown* in the main text and merge it with "Where the gate's gain comes from" (W2). Shorten *Heterophilic Graphs* to one paragraph. Move alignment-law, capacity/view, anchor scaling and cross-graph to an appendix "Analyses of the label-free structural score". Use the freed space for the gate's evidence (Tables 10, 13–15).

#### 2. Ordering and redundancy with the gate section
- The gate section (§sec:two_tower) already uses degree-matched negatives and states "ranking by degree alone reaches only 0.043 to 0.095 MRR". That number comes from Table 9, which only appears later, in *Degree Breakdown*. The reader meets degree-matched negatives before they are defined.
- The same experiment appears twice with different framing. *Degree Breakdown* says: "A logistic regression on the two calibrated scores per degree bucket, fit on validation edges, changes overall MRR by $-0.019$ to $+0.014$…". The gate section says: "A more flexible fusion that fits a separate logistic regression in each of six degree buckets on validation does not beat the one-parameter gate under full ranking". Two descriptions of near-identical controls in different places invite the question of whether they are the same run.
- The mixing explanation in *Degree Breakdown*, "so one ranking compares differently mixed scores", is the same finding as the gate section's "cross-degree calibration … not a better weight among nodes of one degree". The two passages should be one argument.
- The incomplete-matching caveat appears twice: "Degree matching is also incomplete at the top … 69.3 versus 93.3 on WikiCS" in the gate section, and "On Cora and CiteSeer too few observed nodes have degree close to the largest hubs" here.

**Suggestion:** put *Degree Breakdown* (Tables 8–9) right after the main results or before the gate ablation, define degree-matched negatives there once, and merge the two logistic-regression controls.

#### 3. Cross-graph transfer: the intro calls it a positive result, the section calls it a negative one, and "retention" says little
- The intro says: "one orthogonal map transfers zero-shot across disjoint graphs with up to 98.7\% retention". The section says: "simpler baselines make this a negative result. Raw target text cosine beats $Q_{\mathrm{src}}$ on all six pairs". The intro framing should change to match.
- Retention ($Q_{src}/Q_{tgt}$) is not informative here. A **random** 64-dimensional subspace nearly matches or beats $Q_{src}$: Cora→WikiCS random 0.172 vs $Q_{src}$ 0.171, and Cora→CiteSeer random 0.368 vs 0.409. The 99% headline pair, Cora→CiteSeer, has $Q_{src}$ 0.409 against source-text PCA 0.408. If retention is reported at all, it should be relative to random or PCA.
- The title "Cross-Graph **Hub** Transfer" does not fit: nothing in the section is about hubs, and the links are New-to-New.
- Small issue: "$Q_{\mathrm{tgt}}$ on five (by 0.031 to 0.053 …)". Recomputed from Table 3, the smallest margin is 0.030 (Cora→CiteSeer OpenAI, 0.470 − 0.440). This may be rounding of unrounded values. Similarly, "below them by 0.038 from WikiCS to Cora" is 0.039 in the table (0.337 − 0.298).

#### 4. The capacity/view control runs at a budget well below the main model, so its conclusion is weaker than stated
- Table 4's best good-view cell reaches 0.291 MRR on WikiCS SBERT. The main SIGReg-JEPA structure-only score is 0.432 (Table 1). On Cora it is 0.254 vs 0.284. So "reproduces the full SIGReg-JEPA trainer (0.254 versus 0.255 MRR on Cora, 0.291 versus 0.299 on WikiCS)" refers to some other reference run.
  - 0.255 equals Table 1's **Spectral-PPR** Cora SBERT value, not SIGReg-JEPA's 0.284.
  - 0.299 matches no Table 1 entry.
  - The section should say which run "full SIGReg-JEPA trainer" means, and admit that every cell is about one-third below the deployed encoder on WikiCS.
- The text itself says the result can flip: "the view effect was sensitive to the initialization scale (with std 0.5, EmbGCN + BadView led EmbGCN + GoodView on WikiCS, 0.275 versus 0.221)". With two graphs, one setting and a sign flip under one hyperparameter, the honest reading is "inconclusive". The section's wording, "view design shows no consistent effect", and the intro's "view design alone has no consistent effect on real graphs" are acceptable. But the conclusion's "the empirical case for good views over bad views on real graphs remains open" is the right level, and the intro should match it.
- "in repeated runs these cells varied by about 0.01 MRR": vague. Which runs, and how many?
- Knock-on: the section shows that BadView-SSL in Table 1 is mostly an anonymous-feature baseline ("most of the gap … reflects anonymous inputs rather than view design"). Yet the abstract/intro still claims "\method beats … bad-view SSL on every row" as a result. A reviewer will call that baseline a strawman, and this section supplies the argument. Either drop it from the headline claims or replace it in Table 1 with EmbGCN + BadView.

#### 5. Heterophilic section: mismatched comparisons, numbers that disagree across tables, and ROC-AUC results left unstated
- **Fused new vs structure-only old.** "lifts five-seed MRR by 39\% to 69\% over the earlier pipeline's structure-only scores" compares a fused score with a structure-only one. The text admits this ("This comparison changes alignment and scoring together"). Even so, the 39–69% number leads the paragraph, the Table 2 caption and the intro, while the like-for-like 19–34% is secondary. Lead with the like-for-like number. The percentages themselves recompute correctly.
- **The same configuration gets different numbers in different tables.** Signed + $P_S$ fused is 0.304 / 0.232 / 0.322 in Table 2 but 0.306 / 0.226 / 0.322 in Table 11. Structure-only is 0.263 / 0.198 / 0.255 in Table 5 but 0.263 / 0.195 / 0.249 in Table 11. The prose quotes both sets in one paragraph ("reaching … 0.232 on Cornell" and "0.189 to 0.226 on Cornell"). Either use one run or explain why they differ.
- **ROC-AUC results that cut against the story go unmentioned.** On Cornell, text cosine has the best ROC-AUC of all methods (0.871 ± 0.185, bold in Table 2). Yet the prose says the pipeline is "recovering Cornell ROC-AUC to 0.819". On Wisconsin, the earlier structure-only score has a higher ROC-AUC (0.758) than the current fused one (0.739). Both should be stated.
- **Variance and sample size.** WebKB graphs have about 180–250 nodes, use 100 negatives, and the stds are ±0.08–0.11 MRR on means around 0.2–0.3. Signed vs unsigned on Wisconsin, 0.306 ± 0.107 vs 0.249 ± 0.073, is well inside one std. "11 of 15 seed-level comparisons" is a good honest statistic, but "raises fused MRR … on all three graphs" reads stronger than 11/15 supports. Give the number of test edges per seed.
- **Missing baselines.** The only baselines are text cosine and the authors' earlier pipeline. There is no Sup-MLP, two-tower, DEAL or LEAP on heterophilic graphs, and no gate-vs-constant ablation there. A reviewer will ask whether link-supervised structure wins here too, as it does on the homophilic graphs.
- **Amazon-ratings.** "raises structure-only MRR by 44.3\% over unwhitened Procrustes (0.167 to 0.241)" does not match Table 5, which gives unwhitened Stiefel Amazon = **0.169** (that would be 42.6%). Also, "reaches the ROC-AUC of manual FastText whitening (0.815 structure-only versus 0.814 for manual whitening with fusion)" compares structure-only with fused. The fused MRR is lower than the earlier manual-whitening pipeline (0.275 vs 0.293). That is stated, which is good, but it means the earlier pipeline beats the current one on Amazon MRR.
- "evaluates Theorem~\ref{thm:heterophily} on four real heterophilic graphs": Amazon uses PPR without the signed operator, so it tests the aligner, not Theorem 3.
- Roman-empire is listed in the setup as a negative control, but its numbers appear only in the Conclusion, with no table.
- Grammar: "(0.263, 0.198, and 0.255; Table~\ref{tab:alignment_ablation}), Table~\ref{tab:webkb_signed} isolates the signed operator" is a comma splice; it needs a full stop.

#### 6. Alignment law / encoder selection: the claim is stronger than the evidence
- **Earlier pipeline.** It was measured "with the earlier aligner". The appendix reports that the current pipeline changes structure-only MRR by up to +0.141. So whether Mutual-10NN still ranks encoders correctly under the deployed pipeline is untested. Rerun it, or say so in the intro and abstract-level claims.
- **"10 of 10 cases" is weaker than it sounds.** PubMed has three candidate encoders and BookHis two, so a random pick is right 1/3 and 1/2 of the time. The within-graph correlation on those graphs is "absent" ($-0.175$, $0.065$), yet selection is still "correct", which shows how little 10/10 discriminates. Report the chance rate, or the regret (MRR lost by the chosen encoder).
- **Selection uses the wrong score.** It is evaluated on structure-only MRR, but the method deploys the fused score. Does the top-Mutual-10NN encoder also give the best *fused* MRR?
- **The figure contradicts the caption.** Fig. 1 prints "$p = 3.3\times10^{-26}$" while the caption and prose say "the coefficients are descriptive" and "rather than as significance tests". Remove the p-value from the figure.
- **The pooled $r$ is dominated by group differences.** Between-graph density (WikiCS high on both axes) and the bad-view cluster drive it. The within-graph numbers are the relevant ones and should lead. Consider partial correlation with dataset fixed effects.

#### 7. Degree breakdown: claims not visible in any table, and small inconsistencies
- "Under matching, fused scoring matches or beats text cosine in every degree bucket except two small WikiCS buckets ($d_u = 1$ and 2 to 3, by at most 0.004)" and "drops below text for $d_u$ from 8 to 15 (0.527 versus 0.569)". Table 9 shows only overall matched MRR, so neither claim can be checked. Add the matched per-bucket rows to Table 8, or put them in the appendix.
- "for example, 0.139 to 0.225 MRR for WikiCS edges with $d_u$ from 8 to 15". Table 8 gives fused = **0.133** for that bucket. Say which run gives 0.139.
- **Table 8 Overall vs Table 1 (same setting: SBERT, SIGReg-JEPA, 500 random negatives, same splits).**
  - PubMed fused is 0.455 vs 0.472, and structure is 0.352 vs 0.362.
  - Cora, CiteSeer and WikiCS agree within 0.009. Pooling cannot explain the PubMed gap, since every seed has 3,000 edges.
  - Check this, or explain it in the caption.
- **Missing graph and changed negatives.** BookHis is missing from Tables 8 and 9 without explanation; it is one of the five main graphs. Table 9 also switches to 100 negatives ("so values exceed Table~\ref{tab:degree_breakdown}"). The caption notes this, but random and matched values in Table 9 are therefore not on the scale of Table 1.
- **The fallback description is misleading.** The main text says "Isolated nodes fall back to text cosine". Table 8 shows that at $d_u=0$ the fused score is still below text (Cora 0.443 vs 0.452, WikiCS 0.259 vs 0.377), because negatives are scored partly by structure. The section explains the mechanism well, but the Method section's line "When $d_u = 0$, $w(0) = 0$ falls back to calibrated text similarity" is true per candidate and misleading per ranking. Add a pointer.
- **Hidden cost of the gate.** The low-degree loss is large on WikiCS: fused 0.133 vs text 0.245 at $d_u$ 8–15, and 0.145 vs 0.242 at 4–7. Those buckets are 14% of edges together, and Cora/CiteSeer d≤1 buckets are 27–43% of edges. A practitioner who cares about new-to-niche links loses accuracy. The Limitations do say this ("this costs MRR on low-degree endpoints of every graph"), which is good. A one-line per-bucket summary in the abstract or intro would make the trade-off explicit.

#### 8. Few-shot anchors: the motivation is unclear and the figure claims more than the text
- **Why few anchors matter.** In this setting every observed node has text, so anchors are free (all of $V_{obs}$). The section never says when anchors would be scarce, for example separately collected modalities. Without that, a reviewer will ask why the experiment exists.
- **Different setup from the deployed method.** It uses a different aligner, is structure-only, and has no gate. The encoder (SIGReg-JEPA or Spectral-PPR) is not stated. The m = All endpoints (about 0.48 LLM2Vec, about 0.39 SBERT) do not match Table 1 structure-only (0.495/0.505 and 0.432/0.412).
- **Overclaim in the panel title.** Fig. 3b is titled "16 Anchors Lock In Rotation $Q$", but the text rightly says "not that the full $k$-dimensional map is identified". Rename it, for example "16 anchors break the sign/reflection ambiguity".
- **The headline margin is thin.** "256 paired anchors (3.1\% of observed nodes) beat text cosine on both LLM2Vec and SBERT". SBERT at 256 is about 0.242 vs text 0.233, a small margin. It holds only on WikiCS, the one graph where structure-only already beats text with all anchors. "3.1% paired anchors suffice to beat text cosine on WikiCS" in the intro should keep "on WikiCS" and say it is structure-only.
- **Unverifiable claims.** "unpaired GW achieves up to 4$\times$ higher Hits@10 than random rotation on Cora OpenAI emb-3": Hits@10 is not plotted or tabulated. The caption's "exhibits rotational symmetry ambiguity" is an interpretation the plotted ROC-AUC cannot show by itself. GW at m = 0 is about 0.53–0.56, slightly above chance.

#### 9. Minor
- *Capacity Versus View Control* opens with "SIGReg-JEPA outperforms anonymous BadView-SSL by 2.9 to 13.1$\times$". The ratios recompute correctly (BookHis SBERT 2.9×, Cora OpenAI 13.1×). But the ratio of a near-floor baseline (0.024 MRR) inflates the effect; absolute differences would read more honestly.
- *Heterophilic*: "where half of the top 32 adjacency eigenvalues are negative": say for which graph, or give a range.
- The section title "Choosing a Text Encoder without Labels" promises a selection method, but the body says "Encoder selection on held-out graphs remains future work". "Label-free alignment predicts structure-only accuracy" would be more accurate.

### Strengths (most important first)

1. **Negative and mixed results are reported plainly.** The cross-graph section calls itself "a negative result" and adds the PCA and random-subspace controls that undercut its own retention metric. The view control states that it does not reproduce Theorem 2(b) ("These results do not show the practical bad-view penalty predicted by Theorem~\ref{thm:coldstart}(b)"). The degree section reports that fusion loses in low-degree buckets on every graph, plus two failed recalibrations. This is rare, and it builds trust.
2. **The degree breakdown is the most useful evidence in this part for the gate's mechanism.** Table 8 shows text and structure crossing over with degree: structure overtakes text at about 4 / 4 / 8 / 16 edges, all verified against the table. It links the per-graph degree mix (60% / 70% of Cora / CiteSeer edges at $d_u\le3$, 86% of WikiCS at 16+) to the per-graph results in Table 1, which explains why the gate helps more on dense graphs.
3. **The popularity control is well designed.** Degree-matched negatives cut popularity to 0.043–0.095 MRR while fused stays above text on all four graphs (Table 9). The text candidly separates what survives matching (WikiCS structure 0.512 vs text 0.377) from what does not (PubMed structure falls 0.522 → 0.409). The unmatchable Cora/CiteSeer hub bucket is flagged and left uninterpreted.
4. **The capacity × view factorial is a careful control.** All six cells share one trainer and its settings, and the EmbTable + BadView cell is correctly called uninformative. It honestly re-attributes the large Table 1 gap to anonymous inputs.
5. **The signed-operator ablation (Table 11) is clean.** It holds alignment and fusion fixed and crosses mode selection with link score. The result matches Theorem 3's specific prediction that magnitude modes without $P_S$ are worst ("Keeping magnitude modes without $P_S$ is the worst variant on every graph"), and seed-level win counts are reported.
6. **Caveats are scoped where they belong.** Fig. 1 notes that the points share datasets and splits. The alignment-law section says it is "consistent with" Theorem 2(a) "but they do not test it directly". The anchor section separates subspace recovery from full identification. The cross-graph table uses identical centering, projection and normalization for every column.
7. **Most quoted numbers recompute correctly** against Tables 3, 4, 8 and 11 (ratios, shares, margins). The exceptions are listed in W3, W4, W5 and W7.


## Phase 4 section review: Related Work (`\section{Related Work}`, main.tex lines 376–388)

Reviewed in the context of the full paper (abstract through Limitations). Four `\paragraph{}` blocks: "Inductive cold-start link prediction" (~343 words without citations), "Structural embeddings and text-attributed graphs" (~71), "Graph self-supervised learning" (~87), "JEPAs and Platonic alignment" (~100). Placement before the Conclusion follows S.8.

### Weaknesses (most important first)

#### 1. The paper's main contribution, the degree gate, has no related work of its own
Since the revision, the paper presents the gate as its main contribution ("The gate is the paper's main contribution", Fig. 1 caption; "the mixing rule, our main contribution", Sec. 3). But no paragraph places it against prior work on **combining two scorers with weights that depend on per-item support or degree**. The only mention is one clause in paragraph 1: "and weights structure per candidate by the existing node's degree". A reviewer will ask whether $w = d/(d+\tau_0)$ is new, and will see it as a well-known form:
- **Shrinkage / Bayesian-average weighting by support count.** $d/(d+\tau_0)$ is the standard credibility/shrinkage weight (empirical-Bayes shrinkage toward a prior with pseudo-count $\tau_0$). It is used throughout collaborative filtering for item and user baselines and in neighborhood-similarity shrinkage, e.g. Koren's factorization/neighborhood work from the Netflix Prize era.
- **Feature-weighted linear stacking** (Sill, Takács, Mackey & Lin, 2009, arXiv:0911.0460) blends models with weights that are linear functions of meta-features such as a user's number of ratings. It is the closest named precedent for a support-dependent blend weight.
- **Hybrid / cold-start recommender blending**: content-based for low-interaction items, collaborative for high-interaction items. DropoutNet and PinSage are cited, but only as "content features trained to stand in for missing interactions". They are not presented as the switching/weighted-hybrid line that the gate belongs to.
- **Gating / mixture-of-experts for link prediction.** Link-MoE ("Mixture of Link Predictors on Graphs", Ma et al., NeurIPS 2024) learns a gate over heuristic and GNN link predictors from pairwise features. It is the most direct modern comparison for "a gate that decides how much to trust each scorer per pair".

Suggested fix: add a short paragraph (or replace the SSL paragraph; see #5) titled e.g. "Score fusion and degree-aware weighting". It should cite the above and say what is new here. As far as the paper shows, that is not the functional form. It is (i) applying it to cold-start new-to-existing link scoring, with the degree of the *existing* endpoint, and (ii) the controls showing that it acts as cross-degree calibration ("Where the gate's gain comes from"). Without such a paragraph a reviewer may treat the main contribution as a known heuristic that was never credited.

#### 2. Degree / popularity bias and degree-aware GNNs are missing, though the paper's central analysis is about degree
Sections 4.3–4.4 depend on degree (popularity prior $\beta\log(1+d_u)$, degree-matched negatives, exact-degree candidates, degree buckets). Related Work covers this with one sentence: "Link-prediction scores also depend on how negatives are drawn, and random negatives can make the task easy \citep{li2023evaluating}". Missing:
- **Popularity / preferential-attachment baselines** for link prediction. Preferential attachment is a classical heuristic (Liben-Nowell & Kleinberg, 2007, "The link-prediction problem for social networks"). The paper's "text cosine plus a $\log(1+d_u)$ prior" is essentially text + preferential attachment, and on arXiv it beats PGJ. That makes the citation necessary.
- **Popularity bias in recommendation evaluation** (e.g., Abdollahpouri et al. on popularity bias), a direct analogue of the "Part of the gate's advantage is popularity" discussion.
- **Degree-related bias / low-degree (tail) nodes in GNNs**: e.g. Tail-GNN (Liu et al., KDD 2021), degree-specific GNNs such as DEMO-Net (Wu et al., KDD 2019), and Tang et al. (CIKM 2020), "Investigating and mitigating degree-related biases in graph convolutional networks". These study the same fact the gate uses: structural signal is unreliable at low degree.
- `li2023evaluating` (HeaRT) is the right citation for hard negatives, but the sentence presents degree-matched negatives as following from it. HeaRT's negatives are heuristic-based per-positive negatives, not degree-matched. Say that degree matching is the paper's own variant, or cite its source.

#### 3. Paragraph 1 repeats experimental results and is too long (S.9)
"Inductive cold-start link prediction" is a single ~343-word paragraph (more than the guide's whole-section budget of 6–8 lines per paragraph). About a third of it restates results from Sec. 4:
- "Trained and tuned on our splits, DEAL beats \method on the two densest graphs, and our degree gate improves DEAL over its best constant weight on every graph with random negatives (Section~\ref{sec:two_tower})."
- "on our five random splits \method beats it on every graph, with or without text fusion, and the degree gate does not improve it over a constant weight."
- "We find a tuned two-tower text model to be a strong baseline: given the same degree-adaptive fusion with text cosine, it comes within 0.014 MRR of our fused structural scores on Cora and CiteSeer and beats them on PubMed, WikiCS and BookHis, so we attribute most of our gain to the fusion rule rather than to the structural encoder"

These already appear in the abstract, intro, Sec. 4.3, Conclusion and Limitations (the two-tower 0.014 figure appears at least five times in the paper). Related Work should say how methods differ, not report MRR. Also, the paragraph covers four topics: neighborhood GNNs, feature-imputation/alignment cold-start (Cold-Brew, DEAL, LEAP), recommender cold-start, and text-only/two-tower plus evaluation. Split it into two paragraphs (e.g., "Cold-start and inductive link prediction" and "Score fusion and evaluation"; see #1/#2) and cut the numbers.

#### 4. Selective result reporting in paragraph 1 omits the chronological arXiv result
"LEAP ... on our five random splits \method beats it on every graph, with or without text fusion". The qualifier is accurate, but on chronological ogbn-arxiv LEAP fused with text (0.670/0.661) and DEAL with the gate beat gated PGJ (Sec. 4.3, Limitations). Likewise "our degree gate improves DEAL ... on every graph with random negatives" says nothing about the two-tower model, for which the gate "no longer beats a constant weight (0.584 versus 0.586)" on arXiv. If results stay in Related Work, the arXiv reversal must be included, since a reader of this section alone gets a more favourable picture than the Limitations give. Removing the results (#3) fixes this too.

#### 5. "backed by spectral error bounds" overstates what the theory covers
Paragraph 1: "We replace local imputation with a single global orthogonal map $Q$ backed by spectral error bounds and requiring no supervised teacher GNN or negative edge sampling". Limitations say: "the theory ... does not cover the rectangular ridge-then-polar estimator we deploy, and does not predict MRR", and Sec. 2 says Thm 2(a) "is not a ranking guarantee". The deployed $Q$ is therefore not backed by the bounds. Rephrase, e.g. "motivated by a population-level spectral bound". Also, "requiring no ... negative edge sampling" is true of the encoder and map, but $\tau_0$ is still tuned on validation links (stated in the intro). Keep the qualifier consistent with the intro's parenthetical.

#### 6. Paragraph 1 overstates the failure of neighborhood GNNs: "all collapse on degree-zero queries"
"GCN ..., GraphSAGE ..., SEAL ..., and BUDDY ... generalize to unseen edges when local neighborhoods exist, while heterophilic GNNs such as H2GCN ... separate ego and neighbor embeddings under observed connectivity; all collapse on degree-zero queries." GCN and GraphSAGE with node features still produce an embedding for an isolated node from its own features (self-loop/ego term). H2GCN's ego/neighbor separation explicitly keeps the ego embedding. In the paper's own results GraphSAGE-ColdStart degrades (0.110 MRR on WikiCS SBERT) but does not reach chance. SEAL/BUDDY subgraph heuristics do degenerate. Suggested: "lose their neighborhood signal and reduce to feature-only scoring on degree-zero queries". The H2GCN clause also fits awkwardly in a cold-start paragraph. It belongs with the heterophily discussion, which has no related work at all (see #7).

#### 7. Other missing lines a reviewer would expect
- **Heterophilic link prediction / signed spectral methods.** Theorem 3 and Sec. 4.8 claim "signed spectral recovery", but the only heterophily citation is H2GCN (a node-classification model). Expected: heterophily-aware link prediction and the signed/negative-eigenvalue line of work. Examples I am confident exist: GPR-GNN (Chien et al., ICLR 2021), which learns signed polynomial filters, and Platonov et al. (cited in Setup as a dataset source only). Also the Platonov paper's critique applies to the WebKB results the paper relies on.
- **Cross-space alignment by Procrustes / Gromov-Wasserstein.** The map (Procrustes, GCV-ridge, polar) and the unpaired $m=0$ experiment come from cross-lingual word-embedding alignment: Mikolov et al. 2013 ("Exploiting similarities among languages for machine translation"), Xing et al. 2015 (orthogonal transform), Conneau et al. 2018 (MUSE, "Word translation without parallel data"), Alvarez-Melis & Jaakkola 2018 ("Gromov-Wasserstein alignment of word embedding spaces"). Also relevant: model stitching / relative representations (Moschella et al., ICLR 2023). None are cited, and Related Work does not discuss the alignment step at all except as a claim of the paper's own contribution.
- **LLM-based and LM+GNN methods for TAG link prediction.** Paragraph 2 cites GIANT, GLEM, TAPE, OFA, but no work that targets *link prediction* on TAGs or frozen-LM embeddings with simple decoders (e.g., SimTeG, Duan et al. 2023, "SimTeG: a frustratingly simple approach improves textual graph learning"; and LLM-as-graph-reasoner work such as GraphGPT or LLaGA). Since the paper's method keeps the text encoder frozen and its strongest baseline is a text tower, the claim "We instead keep the text encoder frozen" needs this context.
- **Text-based inductive link prediction in knowledge graphs**, where unseen entities come with only descriptions: e.g. BLP (Daza, Cochez & Groth, WWW 2021, "Inductive entity representations from text via link prediction") and KG-BERT. This is the same "new entity with text, no edges" setting and is directly comparable. The paper's own "future directions" mention multi-relational KGs.
- **Inductive feature-based node embeddings**: e.g. Graph2Gauss (Bojchevski & Günnemann, ICLR 2018) embeds unseen nodes from attributes alone. Optional, but it is an early cold-start inductive baseline.
- Distillation-based link prediction without neighborhoods (e.g., LLP, "Linkless link prediction via relational distillation", Guo et al., ICML 2023) is an MLP-on-features scorer similar to Cold-Brew. Optional.

With 51 bib entries (C.3 suggests 60+, 90+ for mainstream topics), adding 8–12 of the above would also fix the reference count.

#### 8. The SSL paragraph is weakly tied to the contribution and contains an unclear claim
- "Image SSL objectives, contrastive \citep{chen2020simclr} or free of negatives \citep{grill2020byol,zbontar2021barlow,bardes2022vicreg}, and spectral contrastive analysis of augmentation graphs \citep{haochen2021spectral} do not separate cross-modal topology and text." It is unclear what "separate" means, and nobody expected image SSL to do so. The real link is that HaoChen et al.'s spectral contrastive loss is the closest prior spectral analysis of SSL, which the paper's operator view ($K_S$, eigenvectors) builds on. Say so ("our analysis follows the augmentation-graph spectral view of HaoChen et al., applied to two modalities").
- "Graph-JEPA \citep{skenderi2024graphjepa} targets graph-level classification on a 2D hyperbola": wording is odd (it predicts subgraph latent coordinates on a hyperbola; the task is graph-level classification/regression). Suggested: "predicts subgraph embeddings on a 2D hyperbola for graph-level tasks". The bib key says 2024 but the entry says TMLR 2025. Check the year.
- Since the paper now treats the gate as the main contribution and finds "view design alone has no consistent effect on real graphs", this paragraph can shrink to two sentences. That frees room for #1/#2 within the S.9 budget of 4 paragraphs.

#### 9. "JEPAs and Platonic alignment" paragraph: attribution and framing issues
- "\citet{balestriero2026prh} proved this for whitened good-view JEPAs, introduced Epps-Pulley SIGReg". Method Sec. 3.2 calls it "LeJEPA's Epps-Pulley SIGReg anti-collapse loss" but cites `balestriero2026prh` (titled "Proving and Improving the Platonic Representation Hypothesis with JEPAs"). SIGReg was introduced in LeJEPA (Balestriero & LeCun, 2025, "LeJEPA: Provable and Scalable Self-Supervised Learning Without the Heuristics"). Attribute SIGReg to LeJEPA, and add that bib entry, unless the PRH paper really introduced it. Check against the paper (C.2).
- The two Balestriero 2026 entries have arXiv IDs `2610.39302` and `2611.41696`. Five-digit suffixes are valid for 2026 arXiv IDs, but the phase-3 reference check should confirm that both exist with these titles. Much of the framing rests on them.
- "leaving learned non-identity predictors open" is a claim about what prior work did not do, with no quote or section reference. Make sure it is accurate.
- "We extend this theory to attributed graphs, bound cold-start link error, prove signed spectral recovery ..., and automate cross-modal regularization via closed-form GCV-Ridge-Polar alignment." This is a contribution list rather than positioning, and "automate cross-modal regularization" is not something the theory covers (see #5). The last sentence ("Empirically, the aligned structural score is most useful as a degree-weighted complement ...") is again results, and it repeats the Conclusion.
- "\citet{huh2024platonic} conjectured that representations across modalities converge with scale." Fine, but Huh et al. also *measured* cross-modal kernel alignment with mutual k-NN. That is precisely the paper's Mutual-10NN diagnostic (Sec. 4.5), and the connection should be credited here (C.1). As written, a reader may think Mutual-10NN is original.

#### 10. Ordering and emphasis do not match the revised story
The section reads in the paper's older order (structural encoder → SSL views → Platonic theory), while the abstract/intro now lead with the gate and treat PGJ as one of several structural scores. Suggested order: (1) cold-start/inductive link prediction including DEAL/LEAP/Cold-Brew/recsys cold-start; (2) score fusion, gating and degree/popularity effects (new, #1–#2); (3) TAGs, frozen encoders and cross-space alignment; (4) JEPA/Platonic theory and graph SSL merged. That is four paragraphs, within S.9.

#### 11. Minor
- "Text-only scorers, from raw cosine over frozen embeddings to a two-tower model trained on observed edges \citep{huang2013dssm,yi2019sampling}". DSSM and Yi et al. are appropriate two-tower citations, but a sentence on dual-encoder retrieval (e.g., DPR, Karpukhin et al. 2020) would make the "two-tower" baseline's lineage clearer. Optional.
- Citation density is uneven (C.4): paragraph 1 carries most citations; the alignment step and the gate (the two methodological components) have none.
- "\method instead decouples a label-free structural encoder from a closed-form alignment" then, three sentences later, "We replace local imputation with a single global orthogonal map $Q$ ...". Two contrast statements in one paragraph, partly redundant. Merge them.

### Strengths (most important first)

1. **Honest positioning against the closest baselines.** DEAL is named as "closest to our setting" with an accurate one-line description of how it differs, and the section openly says a tuned two-tower and DEAL are stronger structural inputs on larger graphs, and that the gate "does not improve" LEAP. This candour matches the Limitations and the user's accuracy-first stance. It just belongs in fewer places (#3).
2. **The right cold-start baselines are cited and described in terms of mechanism**: Cold-Brew (teacher distillation into $k$-NN imputation), DEAL (joint structure/attribute alignment), LEAP (learned anchor connections), and recommender cold-start (DropoutNet, PinSage). A reader can see how each handles a zero-edge node.
3. **The evaluation-sensitivity caveat is present**: citing HeaRT for "random negatives can make the task easy" and pointing to the degree-matched controls shows awareness of a common reviewer criticism.
4. **Placement and format follow S.8/S.9**: before the Conclusion, four `\paragraph{}` topics, no subsections.
5. **Each paragraph ends with a contrast sentence** ("We instead keep the text encoder frozen and align a separate structural encoder to it"; "test view design under matched encoder capacity, where we find no consistent effect"), which is good practice and is accurate about the paper's own findings.
6. **Theory lineage is clearly attributed**: the Platonic Representation Hypothesis and the good-view/bad-view nuisance framework are credited to their sources rather than presented as new.


## Phase 4 section review: Conclusion and Discussion (incl. Limitations and future directions)

Scope: `\section{Conclusion and Discussion}` in `paper/main.tex` (lines 390–401): the opening summary paragraph (P1, about 253 words), the Roman-empire / unpaired paragraph (P2, about 97 words), the "Two architectural limits" paragraph (P3, about 92 words), `\paragraph{Limitations.}` (P4, about 303 words) and the future-directions paragraph (P5, about 51 words). I checked the claims against §4.3 (gate, DEAL, LEAP, arXiv, cost), §4.4 (degree), Table 15 (`tab15_chrono_arxiv.tex`) and Table 2 (`tab2_heterophilic.tex`).

---

### Weaknesses (most important first)

#### 1. P1 states two of the gate's results without their conditions, and the arXiv table contradicts one of them as written (G.5)

- **"The gate also improves a supervised two-tower model over its best constant weight"** (P1). This is stated without a condition. On the chronological arXiv split the paper itself reports that *"for the two-tower model it no longer beats a constant weight (0.584 versus 0.586)"* (§4.3, arXiv paragraph; Table 15). The abstract keeps the condition ("On random node splits the gate also improves a supervised two-tower model and DEAL"), but the conclusion drops it. The conclusion goes on to say that "the case for label-free structure rests on random node splits". That fixes the claim about PGJ, not the claim about the two-tower model. Fix: "On random node splits the gate also improves …", or add "but not on the chronological arXiv split".
- **"Under chronological arrival on ogbn-arxiv the gate still beats one constant weight"** (P1). On arXiv the gate wins only after the τ₀ grid is widened from [0.1, 20] to [0.1, 500]. With the original grid it loses with degree-matched negatives (−0.003 and −0.020). The abstract keeps this condition ("once τ₀ may exceed 20") and the conclusion drops it. The widening is also asymmetric: Table 15 gives DEAL and the two-tower only the narrow grid, and DEAL "chooses 20 on every seed, so its gated score may be understated". The conclusion should say "once τ₀ may exceed 20". The Limitations paragraph should say that the arXiv grid was widened after the narrow grid failed, and that the baselines did not get the same widening (see W3).
- **"and does the same for DEAL on every graph with random negatives"** is accurate (8 wins, 2 ties, both ties with matched negatives). It is fine as written.

#### 2. "The structural score matters less than how much it is trusted" is not supported, and the next clause argues against it (G.5)

P1: *"The structural score matters less than how much it is trusted: with the same gate, link-supervised structure scores higher than our label-free \method on the larger graphs …"*. The evidence given after the colon shows that the *choice of structural score* changes results under a fixed gate. With the gate fixed, DEAL beats PGJ in 17 of 20 comparisons, the tower beats it by up to 0.035 MRR, and PGJ beats every LEAP fusion by 0.011 to 0.086. The gate's own margin over a constant weight is 0.006 to 0.057. These ranges overlap, so the paper cannot say which factor matters more. The sentence also conflicts with the fact that the gate does not help LEAP at all. Suggested rewrite: "Given the gate, which structural score is used still matters: link-supervised structure scores higher than label-free PGJ on the larger graphs, …". The intro has a similar line, "we find that it, rather than the structural encoder, is what makes structure useful in cold start", which is outside this section but should be weakened to match.

#### 3. The Limitations paragraph leaves out several limits that the experiments report (S.7)

These are documented in the body but are missing from P4:
- **The τ₀ grid boundary and post-hoc widening.** Validation picks the top of the grid (τ₀ = 20) for LEAP on every split, for PGJ on arXiv and for DEAL on arXiv. The grid was widened only for PGJ (and for LEAP as a check). This is a protocol limit. It belongs next to the arXiv sentence in "Third".
- **Degree matching is incomplete on every graph, not only on Cora and CiteSeer.** "Finally, on Cora and CiteSeer the highest-degree endpoints cannot be degree-matched" understates §4.3: *"the matched negatives' mean degree stays below that of the positives' existing endpoints on every graph (for example, 69.3 versus 93.3 on WikiCS)"*. The "survives degree-matched negatives" claims in P1 depend on this control, so the limit should be stated for all graphs.
- **Several supporting results use older or different aligners.** The Mutual-10NN alignment law and the 20-pair sweep use "the earlier aligner", and anchor scaling uses "a simpler low-anchor aligner". The "Fourth" limit (in-sample encoder selection) should also say the evidence comes from the earlier aligner.
- **SIGReg-JEPA hyperparameters were "tuned earlier in development"** (Training cost paragraph), while the baselines were tuned per seed on validation. Readers will ask on which graphs or splits that tuning happened. If it was on the evaluation graphs, it gives PGJ an unmeasured tuning advantage, and the paper should say so.
- **Three seeds** on the main graphs, with several key margins "within one to two seed standard deviations" (Cora and CiteSeer against the tower). The bootstrap intervals cover test edges, not seeds or splits.
- **Cross-graph transfer is a negative result** (raw target text cosine beats Q_src on all six pairs), but the intro still advertises "up to 98.7% retention". Neither the conclusion nor the Limitations paragraph mentions it. One clause would settle this. Without it, a reader of the intro and conclusion alone gets the wrong impression.
- **Missing baseline families.** There are no fine-tuned or LM-graph TAG methods (GIANT, GLEM, TAPE, OFA are cited in Related Work but not run). The text encoders are frozen throughout. This is a reasonable scope choice, but it should be stated.

#### 4. Limitations are spread over three paragraphs, and two are mislabeled

P2 ("Two empirical negative controls delineate the theoretical boundary of Theorem~\ref{thm:align}"), P3 ("Two architectural limits define practical scope") and P4 ("Our evidence has six limits") are all limitations, so the section has about ten limits in three places. Specific problems:
- In P2, only Roman-empire is a negative control. The unpaired m = 0 result is a limit of the alignment procedure, not of Theorem 1. "delineate the theoretical boundary" overstates a single dataset at chance level.
- P3's "First" item (anonymous features rather than views explain the bad-view gap, so "the empirical case for good views over bad views on real graphs remains open") is not an *architectural* limit. It says that Theorem 2(b) has no support on real graphs, and it belongs with "Fifth" (theory scope) in P4.
- **New results first appear in the conclusion.** The Roman-empire numbers (0.527 ROC-AUC; 0.057 versus 0.054 MRR) appear nowhere else. Table 2 has no Roman-empire row, and the setup paragraph only names it "as a negative control". Either add it to Table 2 and §4.9 or drop the numbers here.
- **Untested claim.** P3: "on warm-start node pairs where pairwise encoders such as BUDDY remain stronger". No warm-start experiment is run, so this needs hedging ("likely remain stronger").
- Suggested structure: keep P4 as the single list and fold P2 and P3 into it as one-line items. That shortens the section by about 100 words and removes the "six limits" count, which is already off.

#### 5. P4 is long, its items are uneven, and the count does not match the content

"Our evidence has six limits." "First" holds two separate limits (label-free structure trails supervised structure, and the gate fails for LEAP). "Third" holds four (domain and language, small WebKB, chronological split, baselines not ranked over all candidates). At about 303 words, each limit should get a short lead clause so readers can scan the list. Either drop the count or make each numbered item a single limit. Bold or italic lead-ins would help ("*Structural input.* …", "*Generality of the gate.* …", "*Splits.* …").

#### 6. P1 mostly paraphrases the abstract and adds little interpretation (S.10)

Almost every sentence in P1 matches an abstract or intro sentence: gate beats the best constant weight, survives matched negatives and full ranking, cross-degree ranking, helps the two-tower and DEAL but not LEAP, arXiv, link-supervised structure scores higher, Spectral-PPR is cheap, Mutual-10NN. The new content is the framing sentence ("does not have to choose between text and structure"), "the case for label-free structure rests on random node splits", and the "cross-degree calibration rather than a measure of each node's reliability" reading, which is already in the intro and §4.3. Missing:
- **Practical guidance.** When should a practitioner use the gate and with what? For example: tune τ₀ on a wide grid; on temporal graphs add a popularity prior, since Table 15's best PGJ scores are gate + prior; a link-supervised structural score is a better input when labels exist.
- **An interpretation of the LEAP failure.** §4.3 says "we have not established what separates them". The conclusion is the place for a hypothesis. For example, LEAP's anchoring to high-PageRank nodes may already encode degree, so a degree-based gate adds nothing. That would tie directly into a future-work item.
- **What the arXiv result means.** Popularity dominates under temporal arrival, which suggests that random-split cold-start benchmarks understate the popularity baseline. This is a broader point for the community, and the paper has the data to make it.

#### 7. The future directions do not follow from the limits just listed

P5 begins "These boundaries point to three open directions" and then lists incremental spectral updates, warm-start initialization and multi-relational P_r. None of the three addresses the main open issues the paper itself names: why the gate fails for LEAP, whether label-free structure can compete under chronological arrival, validating Mutual-10NN on held-out graphs (P1 mentions this, but P5 does not), and closing the cross-degree mixing cost (Limitations "Second"). Either reword the opener ("Beyond these limits, …") or replace one or two items with directions that address the listed limits.

#### 8. Smaller points

- "training-free Spectral-PPR offers **most of the benefit** at a fraction of the training cost" (P1). "Most of the benefit" is undefined: of what, compared with what? On arXiv, gated Spectral-PPR (0.603) trails gated SIGReg-JEPA (0.658) by more than the gate's own gain. Give the condition ("on the five random-split graphs") or a number.
- "weighting a structural score by that node's observed degree improves on text alone across five text-attributed graphs" (P1). A constant weight also improves on text, so this sentence does not credit the *gate* specifically. The next sentence fixes this, but the opening claim could say "on random node splits" for consistency with W1.
- "trails it by 1.2×" (P3). This ratio is phrased backwards; §4.6 says "our EmbTable + GoodView encoder leads EmbGCN + BadView by 1.2×". "is 1.2× lower on Cora" reads more clearly.
- "Stage 1 is transductive over G_obs" (P3). Say what this costs in practice: new edges require refitting the encoder and Q. P5's first direction assumes the reader already knows this.
- "with almost no shared latent states between K_S and K_T" (P2) is an interpretation stated as fact. "plausibly sharing few latent states" would be more accurate.

---

### Strengths (most important first)

1. **Negative results are reported plainly.** The conclusion says outright that the gate "does not improve LEAP, so it is not a fusion rule for every structural score", that "popularity and link-trained baselines fused with text score higher than \method" on arXiv, and that "the case for label-free structure rests on random node splits". Limitations "First" says "we make no claim that self-supervised structure beats supervised link learning". Few papers concede this much, and it builds trust.
2. **It interprets the main mechanism, not just the numbers.** "a cross-degree calibration of structure against text rather than a measure of each node's reliability" is a real interpretation, backed by the exact-degree and full-ranking controls (Table 13) and the per-bucket discriminant analysis. It tells readers what the gate does and does not do.
3. **The limits are concrete and quantified.** They give the 0.014 MRR margin, cite "our own port of the released code" for LEAP, admit that baselines were not ranked over all candidates, and note that the theory "does not derive the degree gate, does not cover the rectangular ridge-then-polar estimator we deploy, and does not predict MRR". That last sentence states the gap between the theory and the method honestly.
4. **Most claims carry their conditions.** "with random negatives" for DEAL, "in sample" for Mutual-10NN, "on the larger graphs" for link-supervised structure, and "needs validation on held-out graphs". The exceptions are listed in W1.
5. **Negative controls are included at all.** Roman-empire as a near-chance control and the failure modes of unpaired alignment show that the authors looked for cases where the method should fail. W4 says they belong in the results and the Limitations paragraph, but the content is useful.
6. **The future directions are concrete and testable** (incremental spectral updates, initializing warm-start predictors with ŝ_v for nodes with one to three edges, relation-specific P_r), even if they are not the most pressing ones (W7).


## Phase 4 section review: Appendix (A proofs, B implementation details, C alignment ablation)

Reviewer scope: everything after `\appendix` in `paper/main.tex` (lines 412-513), read against the full paper and tables. Guides AP.1-AP.8 are used as a minimum. Read-only review; no source files changed.

---

### Cross-cutting summary (most important first)

1. **Several main-text experiments have no appendix entry, so they cannot be reproduced from the paper.** The chronological ogbn-arxiv split, the tuned two-tower model, DEAL, the gate-ablation machinery (fixed-w grid, β prior grid, degree-matched and exact-degree negative sampling, bootstrap, the six degree buckets), the synthetic theory-verification worlds (Figure 2), cross-graph transfer, the few-shot paired aligner's anchor sampling, the Sup-MLP / GraphSAGE-ColdStart / Text-kNN-Struct baselines, and the timing setup are all missing. The two-tower model and DEAL carry the paper's central claim that "the gate carries over to another scorer". LEAP is the only baseline that gets a port description.
2. **Appendix B contradicts the main text in places (AP.4).** "All experiments use strict zero-leakage 70\% / 15\% / 15\% node splits across 3 random seeds" does not hold for the chronological arXiv split. The only τ0 grid given, "$\tau_0 \in \{0.1, 0.5, 1.5, 3.0, 8.0, 20.0\}$", leaves out the widened grid "to 500" used for LEAP (gate$_{\text{wide}}$) and for every PGJ arXiv result. "LEAP is z-scored on random validation pairs before fusion, like \method's scores" conflicts with the main text, where PGJ's moments are "estimated strictly on random non-isolated pairs inside $V_{\mathrm{obs}}$".
3. **The proofs are mostly sound, but they rest on an unstated assumption and contain a few concrete slips.** The unstated assumption is that both marginals of $\Pi_S$ and $\Pi_T$ equal $p$. The slips are a wrong formula for $Q^\star$, an identification of $F$ with $V$ in Theorem 2(a), a misattributed Eckart–Young step, and an underived $K_{\mathrm{bad}} = K_S \otimes K_\nu$. Details below.

---

### Appendix A: Complete Proofs of Theorems 1, 2, and 3

#### A.1 Proof of Theorem 1 (Graph Platonic Alignment)

**Weaknesses (ranked)**

1. **Unstated assumption that both marginals of $\Pi_m$ equal $p$ (and that $\Pi_m$ is symmetric).** The first expansion, "$= 2\,\mathrm{tr}(H_m^\top D H_m) - 2\,\mathrm{tr}(H_m^\top \Pi_m H_m)$", holds only if $z$ and $z'$ are each distributed as $p$. The same assumption is behind the claims that $v_0 = D^{1/2}\mathbf{1}$ is an eigenvector of both $K_S$ and $K_T$ with eigenvalue 1, and that the spectrum lies in $[-1,1]$. Section 2 itself says random-walk marginals differ from $D$ on real graphs ("this gap between idealized $D$ and walk marginals"). The assumption should therefore be stated in the theorem, not left implicit. The Theorem 3 proof needs it too ("equivalently $\mathbb{E}_u[f_S(u)f_S(u)^\top] = \mathbb{E}_v[f_S(v)f_S(v)^\top] = I_k$").
2. **The formula for $Q^\star$ has its transposes in the wrong places.** The proof writes "$F_S^\star = F_T^\star Q^{\star \top}$ with $Q^\star = R_S R_T^\top$". With $F_S^\star = V R_S$ and $F_T^\star = V R_T$, solving $V R_T Q^\top = V R_S$ gives $Q^\star = R_S^\top R_T$. The proof also never shows uniqueness, which the theorem claims. It is one line: $Q^{\star\top} = F_T^{\star\top} F_S^\star$ because $F_T^\top F_T = I_k$.
3. **The eigenvectors may not be well defined in the general case.** The theorem says $f_S^\star, f_T^\star$ "span the top-$k$ ... eigenvectors $V_S, V_T$", but when $\Pi_S \ne \Pi_T$ only the mixed gap $\delta_k$ is assumed. Without $\lambda_k^{(S)} > \lambda_{k+1}^{(S)}$ and $\lambda_k^{(T)} > \lambda_{k+1}^{(T)}$, "the" top-$k$ subspace is not unique. The bound still holds for any valid choice, and the proof should say so. The Ky Fan "if and only if" also needs that gap.
4. **"lie in $[\lambda_k^{(S)}, 1)$" uses a half-open interval.** A disconnected latent graph has eigenvalue 1 with multiplicity above 1, which the main text itself raises ("trivial eigenvalue-1 modes"). The interval should be $[\lambda_k^{(S)}, 1]$, or the proof should assume connectivity.
5. **The proof does not say which Davis–Kahan variant it uses.** It is the one-sided (mixed-gap) sinΘ theorem applied to the residual $K_T V_S - V_S\Lambda_S$ within $v_0^\perp$. The $\sqrt{2}$ step from $\|\sin\Theta\|_F$ to Procrustes distance is standard but has no citation (e.g., Yu, Wang & Samworth 2015 or Cai & Zhang 2018).
6. Minor: the theorem statement mixes "$Q^\star f_T^\star(x) = f_S^\star(u)$" (text $x$, node $u$) with the latent-state formulation, while the proof concludes "$h_S^\star(z) = Q^\star h_T^\star(z)$". Using one notation would help. The section title hardcodes "Theorems 1, 2, and 3" instead of using `\ref`.

**Strengths**
- It is short and self-contained, and the variational reduction to Ky Fan is easy to follow.
- The closing remark, "we do not prove a bound connecting the two" (kernel discrepancy versus Mutual-10NN), is honest and keeps the empirical section from overclaiming.

#### A.2 Proof of Theorem 2 (Cold-Start Link Error and Nuisance Leakage)

**Weaknesses (ranked)**

1. **Part (b) asserts the bad-view operator instead of deriving it.** The text says "A bad-view SSL objective pairing two corruptions of the same node ... induces the product operator $K_{\mathrm{bad}} = K_S \otimes K_\nu$", and the proof takes this as given. If two views come from the *same* node, the world factor of the pair kernel should be the identity (the same $z$), not $K_S$. A $K_S$ factor needs extra modelling, such as message passing over edges in the encoder. The main text does call this a "constructed product model", but the appendix should state the model as a definition or assumption and explain why the world factor is $K_S$. As written, a careful reader will treat this as a gap.
2. **Part (a) identifies $F_m$ with $V_m$ without saying so.** The proof writes "$\Delta_{\mathrm{mat}} = D^{1/2}(H_T Q^\top - H_S) = V_T Q^\top - V_S$". From A.1, $F_m^\star = V_m R_m$, so the right side is $V_T R_T Q^\top - V_S R_S$. The identity holds only after fixing the bases with $R_S = R_T = I$, or after absorbing $R_m$ into $Q$. One sentence would fix this.
3. **The meaning of $k_{\mathrm{nuis}}$ is unclear, and $|\mathcal{N}| \ge 2$ is implicit.** "at least one pure nuisance mode enters the top-$k$ eigenspace" needs at least two nuisance states. $k_{\mathrm{nuis}}$ is never defined as a count; it would be $\min(|\mathcal{N}|-1, \#\{i \le k : \lambda_i^{(S)} < \beta_\nu\})$ plus any mixed modes $\lambda_i\beta_\nu$ above $\lambda_k$. The proof does not mention those mixed modes either, though they also enter the top $k$ when $\lambda_1^{(S)}\beta_\nu > \lambda_k^{(S)}$.
4. **The floor argument works column by column, but the bound is over all of $Q$.** "each displaced unit-norm eigenvector contributes $\sqrt{2}$" is a per-column argument. The cleaner statement is $\|V_S - V_T Q^\top\|_F^2 = 2k - 2\,\mathrm{tr}(V_S^\top V_T Q^\top) \ge 2k - 2(k - k_{\mathrm{nuis}})$, since $V_S^\top V_T$ has rank at most $k - k_{\mathrm{nuis}}$. That covers every $Q$ and every basis of $V_S$. The proof also needs to say that $V_T$ is lifted to the product space as a function of $z$ only.
5. **The floor applies to alignment, not to the score error.** Part (b) bounds alignment error, but part (a)'s RMSE is bounded *above* by $\|P_S\|_{\mathrm{op}}\cdot$ alignment. So a floor on alignment does not give a floor on cold-start RMSE without a lower bound on $P_S$'s singular values. The theorem's title, "Cold-Start Link Error and ... Nuisance", invites that reading. A sentence would keep readers from over-interpreting it.

**Strengths**
- The part (a) identity is exact and correct, and its use of whitening ($\mathbb{E}_u[s_u s_u^\top] = I_k$) is clear.
- The good-view eigen-analysis ($K_S \otimes \sqrt{\pi_\nu}\sqrt{\pi_\nu}^\top$, zero nuisance eigenvalues) is correct, and the boundary case is handled honestly: "If $\lambda_k^{(S)} \le 0$ ... the conclusion does not follow."
- The check $\mathbb{E}_\nu[f_{\mathrm{nuis}}(z,\nu)\mid z] = 0$ is correct.

#### A.3 Proof of Theorem 3 (Learned Linear Predictor)

**Weaknesses (ranked)**

1. **The PSD floor is attributed to the wrong result.** The proof says "By the Eckart-Young theorem, any rank-$k$ positive-semidefinite approximation of $K_S$ incurs Frobenius error at least $(\sum_{\lambda_i < 0} \lambda_i^2)^{1/2}$." Eckart–Young concerns the rank constraint. The bound actually comes from the distance of a symmetric matrix to the PSD cone, $\|K - \Pi_{\succeq 0}(K)\|_F = \|K_-\|_F$ (Higham 1988), and it holds for any rank. The theorem statement also uses "link-kernel error" without defining which matrix (e.g., $F P F^\top$) approximates $K_S$.
2. **The statement and proof disagree.** The theorem says "retains only positive homophilic modes whenever at least $k$ positive modes exist", but the proof says "whenever at least $k$ non-negative modes exist". Zero modes should be handled one way in both.
3. **The proof never removes the trivial mode.** Part 2 picks the $k$ largest $|\lambda_i|$ of a "general symmetric graphon kernel". For a normalized kernel, the largest is the trivial $\lambda_0 = 1$ on $D^{1/2}\mathbf{1}$, which A.1 removes by centering. The proof should say that centering also applies here, or that $K_S$ is taken on $v_0^\perp$.
4. Part 1's caveat, "it does not constrain every decoder built on identity-trained embeddings", is good. It also means the "collapse" claim is weaker than the main-text heading "Identity-predictor collapse" suggests, and a cross-reference in the main text would help.
5. Minor: the gradient step "$2P - 2(F^\top K_S F)^\top$" is correct, but "(for symmetric $K_S$)" sits after the conclusion. The proof should assume symmetry at the start, as the theorem does.

**Strengths**
- Parts 2 and 3 are correct and clean. The inner quadratic, the value $k - \|F^\top K_S F\|_F^2$, the two-step inequality with equality conditions ($K_S$-invariance plus top-$k$ of $K_S^2$) and the equivariance check $P^\star(V Q^\top) = Q P^\star(V) Q^\top$ all hold.
- The proof handles ties honestly ("When $|\lambda_k| = |\lambda_{k+1}|$, several such subspaces exist") and opposite-sign equal magnitudes.

#### Appendix A, organization
- There is no opening sentence on what the proofs assume in common (finite world, shared marginal $p$, symmetric $\Pi$, centering). One assumptions paragraph would remove items 1 in A.1 and 3 in A.3 at once.
- The proofs do not mention the deployed estimator gaps: rectangular ridge-then-polar $Q$, row normalization of $s_u$ (which breaks the whitening part (a) uses), and the symmetrized batch ridge $P^\star(Z)$. The Limitations paragraph covers them ("does not cover the rectangular ridge-then-polar estimator"); a pointer at the end of A.2 and A.3 would help.
- The main-text method claims that need derivations have none in the appendix: the PPR eigenvalue map "$\tilde{\lambda}_i = (1-\alpha)\lambda_i / (1 - \alpha \lambda_i)$", "Scaling the integral by batch size $B$ maintains full effective rank", and the "exact numerical equivalence" of half-domain quadrature. The last one is easy: the integrand is even because $\hat\phi(-t) = \overline{\hat\phi(t)}$ and $\phi$ is real. These are short and would fit as remarks.

---

### Appendix B: Implementation Details and Hyperparameters

#### Weaknesses (ranked)

1. **Missing entries for experiments the headline claims rely on.**
   - **Two-tower**: none of the "8 settings" are given (losses, widths, learning rates, epochs, InfoNCE temperature, batch size, tower depth, optimizer), nor how "stopping epoch" is chosen. Table 7 gives 525K parameters, but the architecture is not described.
   - **DEAL**: no port description. Missing are the learning-rate and epoch grids (Table 12 says only "100 to 800 epochs"), the embedding dimension, negative sampling, whether the released code was used, and the exact "cross score". Table 12 says the longest training length was selected on most splits, so the grid matters.
   - **Chronological ogbn-arxiv**: no entry. Missing are the SBERT model and how title and abstract were truncated, the treatment of directed citations, what happens to edges between 2018 or post-2019 papers and to edges into the 2018 validation set, the number of validation edges, what changes across the "3 seeds" when the split is fixed, and the widened τ0 grid values.
   - **Gate ablations** (Tables 10, 13): missing are the fixed-w grid, the β grid for "+ prior", how degree-matched negatives are drawn ("closest degree", with what tie-breaking), how exact-degree candidates are built, the number of bootstrap resamples, the six degree-bucket edges for "per-degree logistic", and the linear discriminant in Section 4.3.
   - **Synthetic verification** (Figure 2, the "285 worlds", the "800-node 4-block cyclic SBM"): no generation details. Missing are how worlds are sampled, what "half clustered" means, how the text modality and $\Pi_T$ are built, and the neural bilevel settings.
   - **Other baselines**: Sup-MLP-Link (width, epochs, lr), GraphSAGE-ColdStart (how a zero-edge node is embedded), and Text-kNN-Struct ($k$, teacher).
   - **Cross-graph transfer** ($k=64$, how $Q_{\mathrm{src}}$ is fit and applied, new-to-new edge sampling) and **few-shot anchors** (which values of $m$, how anchors are sampled, seeds).
   - **Timing**: only Table 7's caption gives "one NVIDIA L4 GPU after warm-up". Missing are the CPU, software versions, whether the Spectral-PPR eigendecomposition runs on GPU or CPU, and what "warm-up" means.
2. **Statements that contradict the main text (AP.4).**
   - "All experiments use strict zero-leakage 70\% / 15\% / 15\% node splits across 3 random seeds (5 seeds on WebKB)". This is false for the chronological arXiv split. Amazon-ratings and Roman-empire seeds are not stated (Table 5 says 3 for Amazon).
   - "$\tau_0 \in \{0.1, 0.5, 1.5, 3.0, 8.0, 20.0\}$" is the only grid. The main text and Tables 14–15 use a grid widened "to 500" ("$\tau_0 \in [0.1, 500]$", "selected: 50"), whose values are never listed. Since validation hits the top of the narrow grid on LEAP and arXiv every time, the wide grid's exact points matter.
   - "LEAP is z-scored on random validation pairs before fusion, like \method's scores" conflicts with Section 3.1 and Algorithm 1, where PGJ's moments are estimated "on random non-isolated pairs inside $V_{\mathrm{obs}}$". Either the LEAP sentence or the "like" is wrong. If LEAP really is calibrated on validation-node pairs, the comparison is not matched.
   - "All 16 public TAG encoder pairs come from the HuggingFace `Graph-COM/Text-Attributed-Graphs` release" conflicts with the preceding sentence, which says the Platonic-Wiki-BERT embeddings were extracted by the authors, and Table 1's 16 rows include two Platonic-Wiki-BERT rows. The sentence should say which pairs come from the release. The appendix also never says that those rows use "the earlier, unregularized aligner" (Table 1 dagger).
3. **Core method settings are missing or ambiguous.**
   - **$k$ is never stated in the appendix.** It is 128 in Table 1, 256 on Amazon-ratings in Table 2, apparently 32 on WebKB ("top 32 adjacency eigenvalues"), and 64 for cross-graph transfer.
   - **"one regularized degree-smoothed propagation step" is never defined**, in the appendix or the main text: no formula and no regularization constant. This matters because the matched control attributes EmbTable + BadView's whole score to this step.
   - **"epochs" for PPR-walk training are undefined.** BookHis gets fewer epochs (100) than Cora (120), yet "SIGReg-JEPA trains longer on PubMed and BookHis". The matched control uses "120 epochs of 4 steps", which suggests a fixed number of steps per epoch, but the main trainer's steps per epoch, and the "capped number of PPR-walk steps" mentioned in the cost paragraph, are not given.
   - **The SIGReg weight scaling is ambiguous.** The main-text loss already multiplies by $B$ ("$\frac{B}{M}\sum$") and the bilevel objective divides by $B$ ("$\lambda\,\mathcal{L}_{\mathrm{SIGReg}}(Z_{\mathrm{unif}})/B$"). The appendix then says "set the SIGReg weight to $2.0 / B$". It is unclear whether $\lambda = 2.0$ or $\lambda = 2.0/B$ is then divided by $B$ again. For the main trainer it is unclear whether "0.05" multiplies the $B$-scaled loss.
   - The embedding initialization scale of the main SIGReg-JEPA trainer is not given, although the matched control shows results depend on it ("with std 0.5, EmbGCN + BadView led").
   - **Spectral-PPR** lacks the eigensolver and tolerance. For the heterophilic "symmetric ridge structural link operator $P_S$ fit strictly on $E_{\mathrm{obs}}$", the ridge penalty and regression target are not given.
   - The bilevel encoder's learning rate, epochs and batch size are not given.
   - "SIGReg-JEPA's settings were tuned earlier in development" (main text, cost paragraph) is not explained here: on which splits, with what metric, and whether test edges were ever used. A reviewer will ask.
4. **The LEAP port has one sentence that does not parse and some unstated sizes.** "0.0005 times the cross-entropy between the anchor-edge logits and $1/\sigma(\text{shortest-path length})$": if $\sigma$ is the sigmoid, $1/\sigma(\cdot) \in (1, 2)$, which is not a valid cross-entropy target. The $\sigma$ symbol also clashes with $\sigma_S, \sigma_T$ and the singular values. The encoder's hidden and latent dimensions and the optimizer are not given. The third change ("chosen on validation") doubles the evaluation configurations to 12 × 2, while Table 7 says the search "covers 12". Saying "12 trained settings, each evaluated with two message graphs" would be clearer. The appendix should also say whether using the *next* $K$ highest-PageRank nodes as pseudo-new nodes is the released behaviour. These are hubs, unlike real cold-start nodes, and readers will want to know whether this is the authors' choice.
5. **Notation clash.** "$M = 128$ slices" reuses $M$, which Section 2 defines as the number of latent states. "$(M = 128$ slices)" also appears three times in one sentence, once per dataset group. A single "$M = 128$ slices throughout" would do.
6. **Organization and paragraph length (AP.1, AP.6).**
   - The section is four dense run-on paragraphs with no hyperparameter table. A per-dataset table (k, epochs, steps, lr, SIGReg weight, τ0 selected, test and validation edge caps, seeds) plus a per-baseline grid table would be easier to check and to reproduce.
   - "View controls and unpaired alignment" joins two unrelated experiments (the factorial control and GW). They should be separate paragraphs.
   - The LEAP port is a `\paragraph` carrying `\label{app:leap}`, so the main text's "Appendix~\ref{app:leap}" resolves to the whole of Appendix B. Making it `\subsection{LEAP port}`, and adding subsections for DEAL, two-tower and arXiv, would fix the reference and fill the gaps in item 1.
   - Per AP.8, there is no "Appendix" heading. Per AP.7, the appendix is about 2–3 pages, so a table of contents is not required.

#### Strengths (ranked)
1. **The LEAP port is a model of baseline reporting.** It lists exactly three deviations from released code and justifies each, including the finding that "the released script leaves [the connector] out of the optimizer". It gives the full validation grid ($2\times2\times3 = 12$, matching Table 7), the early-stopping rule (40 checkpoints × 25 epochs = 1,000 epochs, matching Table 7's caption) and the fusion calibration.
2. **The GCV-Ridge-Polar settings are fully specified** (49 log-spaced penalties on a scale tied to $\bar\sigma^2$, the primal/dual Gram choice, polar factor), as is the calibration sample size (5,000 pairs).
3. **The matched factorial control is specified well enough to rerun** (480 steps = 120 × 4, init std, uniform SIGReg batch, propagation step), and it states the EmbTable bad-view caveat.
4. The Platonic-Wiki-BERT extraction is specific (checkpoint name, `[CLS]`, 64 tokens, no pooler), and the unpaired GW settings are complete (ε, iterations, restarts, sample size).

---

### Appendix C: Alignment-Regularizer Ablation

#### Weaknesses (ranked)
1. **Neither the table nor the text says which structural encoder is used.** The text says "identical structural embeddings". The values match Spectral-PPR structure-only scores in Table 1 (Cora SBERT 0.255, WikiCS SBERT 0.412) and "PPR (structure)" on Amazon-ratings in Table 2 (0.241). Elsewhere the paper's default is SIGReg-JEPA, and the factorial control reports "full SIGReg-JEPA ... 0.255 ... on Cora". A reader can easily attribute the Cora 0.255 to the wrong encoder. The text should name the encoder and $k$, and say whether fusion is off (it says "structure only" only in the table header).
2. **"compares five alignment regularizers" does not match Table 5, which has four rows** (Unwhitened Stiefel, AutoShrink, GCV-Ridge, GCV-Ridge-Polar).
3. **The headline earlier-pipeline comparison has no table.** "Across all 16 public configurations, it raises both structure-only and fused MRR ... (64 of 64 comparisons)" gives specific numbers ("0.261 to 0.402", "0.542 to 0.564", "0.645 to 0.783"), but no earlier-pipeline table exists anywhere. The main text leans on this comparison repeatedly ("an earlier, unregularized version of the pipeline"). The appendix should include that 16-row before/after table and describe the earlier pipeline beyond "used degree-weighted SIGReg and unregularized alignment". For example: was it Procrustes with manual whitening toggles, and with which $k$?
4. **Amazon-ratings numbers do not agree across the paper.** The main text says "raises structure-only MRR by 44.3\% over unwhitened Procrustes (0.167 to 0.241)", but Table 5's "Unwhitened Stiefel" on Amazon is **0.169**, which gives 42.6\%. Either the two baselines differ (then name the 0.167 one) or one number is stale.
5. **Causal explanations are stated as fact without a test.** Two examples: "degrades WebKB MRR below unwhitened Stiefel because low-variance vocabulary dimensions carry role signal", and "unprojected GCV-Ridge drops on Amazon-ratings ... because it breaks exact orthogonality". Neither is checked by an experiment, such as a variance-binned feature ablation or measuring how far $W$ is from orthogonal. "We attribute ... to" or "consistent with" would be safer. Calling Cora/WikiCS SBERT embeddings "isotropic transformer embeddings" is also questionable, since sentence-transformer embeddings are generally anisotropic. It is better described as "dense".
6. **The table has no uncertainty.** WebKB has large seed variance (Table 2 std up to ±0.11), yet the text ranks methods on differences of 0.001–0.011 ("within 0.011 of the best"). Reporting std, or saying that differences on WebKB lie within seed noise, would be accurate. GCV-Ridge-Polar is best in only 3 of 6 columns, and the unprojected variant leads on 2 of the 3 WebKB graphs. That weakens "avoids both failure modes", since GCV-Ridge-Polar is below unprojected GCV-Ridge on Wisconsin and Cornell.
7. Naming: Table 5's "AutoShrink (hard PCA cap)" versus the text's "Hard PCA subspace truncation ($r = \lfloor m/2\rfloor$)", and "Unwhitened Stiefel" versus the main text's "unwhitened Procrustes". One name per method would help.

#### Strengths (ranked)
1. It reports results honestly against its own method: it says plainly where GCV-Ridge-Polar is *not* best ("unprojected GCV-Ridge leads on Wisconsin and Cornell, and hard PCA leads on Amazon-ratings"). The "within 0.011" claim checks out against the table (0.001, 0.011, 0.004).
2. The benchmark choice is well motivated: it covers sparse bag-of-words, anisotropic FastText and transformer embeddings, the regimes the method section claims the regularizer handles.
3. The section has descriptive text and a table, as AP.5 asks. The main-text references to it (Section 3.3, Section 4.9) resolve correctly, and the WebKB 19–34\% gains check out against Table 2's earlier-pipeline values (0.217/0.167/0.191) and Table 5 (0.263/0.198/0.255).

---

### Checks that passed
- All `\ref`s into the appendix (`app:proofs`, `app:details`, `app:leap`, `app:ablation`, `tab:alignment_ablation`) point to existing labels.
- The LEAP grid size (12), early-stopping window (1,000 epochs) and epoch cap (10,000) agree between Appendix B, Table 7 and Table 14.
- The quadrature knots ("9 knots on $[0,5]$ ... 17 knots on $[-5,5]$") are consistent with the even-integrand claim in Section 3.2.
- The calibration sample size and τ0 narrow grid agree with the main text (LEAP's "selected τ0 is 20, the top of our grid").
- SIGReg-JEPA parameter counts in Table 7 equal 128 × |V_obs| (e.g., Cora 243K ≈ 0.7 × 2,708 × 128; arXiv 11.64M = 90,941 × 128), consistent with $k = 128$, which the appendix should still state.


# Phase 5: Reference verification

## Phase 5 bibliography check: R1

Counts: 🟢 3 · 🟡 3 · 🔴 1

---

### balestriero2026prh: 🔴 FAIL (the bib entry is correct, but the paper is cited for something it does not contain)

- **Checked:** arXiv abstract and HTML pages. The title "Proving and Improving the Platonic Representation Hypothesis with JEPAs" matches. The authors are Randall Balestriero and Yann LeCun, in that order. v1 was posted on 29 Oct 2026. No journal or conference is listed, so the arXiv entry is current.
- **Cited for (main.tex):**
  - Line 388 says the paper "proved this for whitened good-view JEPAs". This is supported: Theorem 1 assumes good views and minimizers unique up to rotation, and Proposition 1 derives that uniqueness under whitening.
  - Line 388 says the paper leaves "learned non-identity predictors open". This is supported: the paper says a learned predictor is something "our analysis does not cover."
  - **Mismatch:** line 388 also says the paper "introduced Epps-Pulley SIGReg". It did not. The paper uses "LeJEPA's SIGReg" and cites LeJEPA for it. SIGReg with the Epps-Pulley test was introduced in LeJEPA (Balestriero & LeCun, arXiv:2511.08544, Nov 2025).
  - Line 194 cites `balestriero2026prh` for "LeJEPA's Epps-Pulley SIGReg anti-collapse loss". It should cite LeJEPA, either in place of or alongside this paper.
- **Fix:** add a LeJEPA entry, cite it on lines 194 and 388, and reword line 388 (e.g. "...proved this for whitened good-view JEPAs trained with SIGReg \citep{balestriero2025lejepa}..."). Suggested entry:
```bibtex
@article{balestriero2025lejepa,
  title   = {{LeJEPA}: Provable and Scalable Self-Supervised Learning Without the Heuristics},
  author  = {Balestriero, Randall and LeCun, Yann},
  journal = {arXiv preprint arXiv:2511.08544},
  year    = {2025}
}
```
  Before adding the entry, check whether LeJEPA has since appeared at a venue. I verified only the arXiv page: https://arxiv.org/abs/2511.08544
- **Verification URL:** https://arxiv.org/abs/2610.39302

### balestriero2026platonicreasoning: 🟡 WARN (the bib entry is correct, but the paper's text describes the model inaccurately)

- **Checked:** arXiv abstract and HTML pages, plus the model card on Hugging Face. The title "Platonic Reasoning: Open-World Multimodal Reasoning Without Training on Paired Data" matches. The authors are Randall Balestriero and Yann LeCun. v1 was posted on 30 Nov 2026. No venue is listed, so the arXiv entry is current.
- **Model card:** `galilai-group/platonic-jepa-wiki-bert-l` exists. It is a BERT-L model with 335M parameters, trained with LeJEPA on 10M English Wikipedia sentences, and it cites this paper. This supports citing the paper for Platonic-Wiki-BERT (lines 246, 263, 487). The paper also supports "aligned vision encoders with visual-view text JEPAs" (line 388), since the text JEPA aligns with DINOv2.
- **Mismatch:** line 263 says the model was "trained to match short Wikipedia sentences against visual photographs". The positive views are actually two *text descriptions of photographs imagined by Qwen2.5-7B-Instruct* from each sentence. No real photographs are involved. Suggested rewording: "trained to match short Wikipedia sentences against LLM-imagined descriptions of photographs."
- **Note:** the paper's headline model is BERT-B with 109M parameters. Our paper uses the BERT-L checkpoint (`-bert-l`). That is fine, but the paper could state that it uses BERT-L.
- **Verification URLs:** https://arxiv.org/abs/2611.41696 · https://huggingface.co/galilai-group/platonic-jepa-wiki-bert-l

### huh2024platonic: 🟢 PASS

- **Checked:** the PMLR page. The title "Position: The Platonic Representation Hypothesis" matches. The authors are Minyoung Huh, Brian Cheung, Tongzhou Wang and Phillip Isola, in that order. Published at ICML 2024 (PMLR 235), with arXiv ID 2405.07987.
- **Support:** the paper conjectures that representations converge across models and modalities. This supports lines 76 and 388.
- **Verification URL:** https://proceedings.mlr.press/v235/huh24a.html

### lecun2022path: 🟡 WARN (formatting)

- **Checked:** web search found the OpenReview PDF (id `BZ5a1r-kVsf`) and secondary sources from 2022 describing a position paper by Yann LeCun titled "A Path Towards Autonomous Machine Intelligence". The OpenReview page itself sits behind a bot check, so I could not read its version or date metadata. The paper was never published at a conference or journal.
- **Support:** the paper is the origin of the JEPA proposal. Line 76 cites it for JEPAs, which is appropriate.
- **Discrepancy:** `journal = {OpenReview Preprint}` on an `@article` is non-standard. Suggested entry:
```bibtex
@misc{lecun2022path,
  title        = {A Path Towards Autonomous Machine Intelligence},
  author       = {LeCun, Yann},
  howpublished = {OpenReview preprint, \url{https://openreview.net/forum?id=BZ5a1r-kVsf}},
  year         = {2022}
}
```
  An `@article` with `journal = {OpenReview}` is also acceptable if the style requires it.
- **Verification URL:** https://openreview.net/forum?id=BZ5a1r-kVsf

### assran2023ijepa: 🟢 PASS

- **Checked:** the CVF Open Access page. The title matches. The 8 authors are Assran, Duval, Misra, Bojanowski, Vincent, Rabbat, LeCun and Ballas, in that order. Published at CVPR 2023, with arXiv ID 2301.08243.
- **Support:** I-JEPA is the canonical image JEPA, which suits the JEPA citation on line 76.
- **Verification URL:** https://openaccess.thecvf.com/content/CVPR2023/html/Assran_Self-Supervised_Learning_From_Images_With_a_Joint-Embedding_Predictive_Architecture_CVPR_2023_paper.html

### skenderi2024graphjepa: 🟡 WARN (the key's year does not match the entry)

- **Checked:** mlanthology and arXiv (2309.16014). The title "Graph-level Representation Learning with Joint-Embedding Predictive Architectures" matches. The authors are Geri Skenderi, Hang Li, Jiliang Tang and Marco Cristani, in that order. Published in TMLR in January 2025, so the entry's `year = {2025}` and `journal = {TMLR}` are correct.
- **Support:** the paper does graph-level classification and regression, and it maps subgraph encodings onto a 2D unit hyperbola. This supports line 385. That line mentions only classification, which is a slight understatement but not wrong.
- **Discrepancy:** the key says 2024 but the year is 2025. The key is cosmetic and invisible in the PDF; renaming it to `skenderi2025graphjepa` is optional. Any change is cosmetic.
- **Verification URL:** https://mlanthology.org/tmlr/2025/skenderi2025tmlr-graphlevel

### wang2025generalization: 🟢 PASS

- **Checked:** the PMLR page. The title "Generalization Principles for Inference over Text-Attributed Graphs with Large Language Models" matches. The authors are Haoyu Peter Wang, Shikun Liu, Rongzhe Wei and Pan Li; PMLR lists the first author as "Haoyu Peter Wang", so the entry is correct. Published at ICML 2025 (PMLR 267). The arXiv version (2502.11836) carried an earlier title.
- **Support:**
  - The paper's 11 TAGs include Cora, CiteSeer, PubMed, WikiCS, History (BookHis) and the four WebKB graphs, and its embeddings are released through Graph-COM on Hugging Face. This supports lines 242 and 487.
  - Line 72 cites the paper for applications ("citation discovery, recommendation, knowledge organization"). This is only loosely supported: the paper mentions recommendation and academic graphs, but not citation discovery.
  - Line 242 attributes WikiCS to both this paper and Mernyei; this paper does use WikiCS.
- **Verification URL:** https://proceedings.mlr.press/v267/wang25bq.html


## Phase 5 — Reference verification, batch R2

Method: each title was checked against its arXiv abstract page (title, author order, venue from comments/journal-ref). DBLP's API blocked automated access (Anubis bot check), so the venue comes from arXiv's comments/journal-ref fields, which state the published venue for all seven papers.

### kipf2017gcn — 🟢 PASS
- Title, authors (Thomas N. Kipf, Max Welling), ICLR 2017: all match. The arXiv page says "Published as a conference paper at ICLR 2017."
- Support: cited as a standard GNN that relies on local neighborhoods (main.tex l.72). Correct.
- URL: https://arxiv.org/abs/1609.02907

### hamilton2017graphsage — 🟢 PASS
- Title, authors (William L. Hamilton, Rex Ying, Jure Leskovec), NeurIPS (then NIPS) 2017: all match. The arXiv page says "Published in NIPS 2017."
- Support: cited as a neighborhood-aggregating GNN (l.72) and as the basis of the GraphSAGE-ColdStart baseline (l.246). Correct.
- URL: https://arxiv.org/abs/1706.02216

### velickovic2019dgi — 🟢 PASS
- Title and all six authors in order (Veličković, Fedus, Hamilton, Liò, Bengio, Hjelm) match. ICLR 2019: the arXiv page says "To appear at ICLR 2019." The LaTeX accents are correct.
- Support: cited as graph self-supervised learning that contrasts a graph with a corrupted version of it (l.76). Correct: DGI contrasts real and corrupted (shuffled-feature) graphs.
- URL: https://arxiv.org/abs/1809.10341

### zhu2020h2gcn — 🟢 PASS
- Title and all six authors in order (Zhu, Yan, Zhao, Heimann, Akoglu, Koutra) match. NeurIPS 2020: the arXiv page says "Accepted to NeurIPS 2020."
- Support: cited for separating ego and neighbor embeddings under heterophily (l.379). Correct: this is H2GCN's design D1.
- URL: https://arxiv.org/abs/2006.11468

### zheng2022coldbrew — 🟢 PASS
- Title and all six authors in order (Zheng, Huang, Rao, Katariya, Wang, Subbian) match. ICLR 2022: the arXiv page says "Published as a conference paper in ICLR 2022."
- Support: cited for distilling a teacher GNN and imputing structure for nodes with missing neighborhoods (l.246, l.379). Broadly correct. A minor simplification: Cold Brew distills into an MLP student and finds "virtual neighbors" by nearest neighbors in the student's embedding space, not strictly in raw feature space. Calling it "feature-space k-NN imputation" is loose but acceptable.
- URL: https://arxiv.org/abs/2111.04840

### zhang2018seal — 🟢 PASS
- Title, authors (Muhan Zhang, Yixin Chen), NeurIPS (then NIPS) 2018: all match. The arXiv page says "Accepted by NIPS 2018."
- Support: cited as link prediction that relies on local neighborhoods (enclosing subgraphs) (l.72). Correct.
- URL: https://arxiv.org/abs/1802.09691

### chamberlain2023buddy — 🟢 PASS
- Title and all eight authors in order (Chamberlain, Shirobokov, Rossi, Frasca, Markovich, Hammerla, Bronstein, Hansmire) match. ICLR 2023: the arXiv journal-ref says "The Eleventh International Conference on Learning Representations 2023 (oral)."
- Support: cited for common-neighbor and subgraph sketches (l.72). Correct.
- URL: https://arxiv.org/abs/2209.15486

### Summary
7 🟢 PASS, 0 🟡 WARN, 0 🔴 FAIL. No BibTeX changes needed.


## Phase 5 — Reference check, batch R3

Note: DBLP blocked automated requests (Anubis bot check), so every entry was checked against arXiv abstract pages, official proceedings or conference pages, and the publisher page.

### thakoor2022bgrl — 🟢 PASS
- Checked: the title, all 8 authors in order (Thakoor, Tallec, Azar, Azabou, Dyer, Munos, Veličković, Valko) and the venue. arXiv says "Published as a conference paper at ICLR 2022", and there is an ICLR 2022 poster page.
- Discrepancies: none.
- Support: BGRL predicts one augmented view from another. "Corrupting the same node or subgraph twice" fits it.
- URL: https://arxiv.org/abs/2102.06514 , https://iclr.cc/virtual/2022/poster/6390

### hou2022graphmae — 🟡 WARN (citation wording, not the bib entry)
- Checked: the title and all 7 authors in order (Hou, Liu, Cen, Dong, Yang, Wang, Tang). arXiv comments say "Accepted to KDD'22".
- Discrepancies: none in the bib entry.
- Support: main.tex l.385 groups GraphMAE with methods that "generate positive views by corrupting the same node or subgraph twice". GraphMAE masks node features once and reconstructs them with a GNN decoder. It does not build two corrupted views. Suggest wording such as "generate views or reconstruction targets by corrupting the input graph".
- URL: https://arxiv.org/abs/2205.10803

### li2023maskgae — 🟡 WARN (citation wording, not the bib entry)
- Checked: the title and all 9 authors in order (Li, Wu, Sun, Chen, Tian, Zhu, Meng, Zheng, Wang). arXiv comments say "KDD 2023 research track", ACM DOI 10.1145/3580305.3599546.
- Discrepancies: none in the bib entry.
- Support: MaskGAE masks edges once and reconstructs them from the visible structure. Like GraphMAE, it does not corrupt the input twice into two views. It does link masked graph modeling to contrastive learning in theory, so the grouping is defensible, but the wording on l.385 is loose.
- URL: https://arxiv.org/abs/2205.10053

### haochen2021spectral — 🟢 PASS
- Checked: the title and authors (HaoChen, Wei, Gaidon, Ma). It was a NeurIPS 2021 oral.
- Discrepancies: none.
- Support: the paper introduces the augmentation graph and the spectral contrastive loss. This matches "spectral contrastive analysis of augmentation graphs".
- URL: https://neurips.cc/virtual/2021/poster/28345 , https://arxiv.org/abs/2106.04156

### bardes2022vicreg — 🟢 PASS
- Checked: the title and authors (Bardes, Ponce, LeCun). It has an ICLR 2022 poster page.
- Discrepancies: none. The official title capitalizes "For" in some versions, which is immaterial.
- Support: VICReg uses no negative pairs (variance and covariance regularization). This matches "free of negatives".
- URL: https://iclr.cc/virtual/2022/poster/6481 , https://arxiv.org/abs/2105.04906

### qin2013regularized — 🟢 PASS
- Checked: the title and authors (Tai Qin, Karl Rohe). It appeared in NeurIPS 2013 (then NIPS, Advances in NeurIPS 26) proceedings and on arXiv as 1309.4111.
- Discrepancies: none. "NeurIPS" for a 2013 paper is the accepted retroactive name.
- Support: the paper uses the regularized Laplacian D_τ^{-1/2} A D_τ^{-1/2} with D_τ = D + τI, and suggests τ = average degree as the default. This matches main.tex l.191. main.tex uses the mean *positive* observed degree, which is a minor variant and not a mismatch.
- URL: https://proceedings.neurips.cc/paper/2013/hash/0ed9422357395a0d4879191c66f4faa2-Abstract.html

### schonemann1966procrustes — 🟢 PASS
- Checked: the title and author (Peter H. Schönemann). It appeared in Psychometrika 31(1):1–10, 1966, DOI 10.1007/BF02289451.
- Discrepancies: none. Adding a volume or DOI is optional, and the house style here omits them.
- Support: this is the classic orthogonal Procrustes least-squares solution. It is cited correctly as "Stiefel/orthogonal Procrustes". The assumptions main.tex lists (isotropic covariance, m ≫ d) are the paper's own critique of the method and are not attributed to Schönemann.
- URL: https://doi.org/10.1007/BF02289451 , https://ideas.repec.org/a/spr/psycho/v31y1966i1p1-10.html

### Summary
🟢 5 PASS · 🟡 2 WARN (GraphMAE and MaskGAE: the "corrupting … twice" description on main.tex l.385 does not fit masked autoencoders; the bib entries are correct) · 🔴 0 FAIL


## Phase 5 — Reference check, batch R4

Summary: 🟢 PASS 4 · 🟡 WARN 3 · 🔴 FAIL 0

---

### epps1983normality — 🟢 PASS
- Checked: title, authors (Thomas W. Epps, Lawrence B. Pulley), Biometrika 1983 (vol. 70, no. 3, pp. 723–726), from secondary reference lists (arXiv:1605.06293, arXiv:2106.13962). The OUP page itself was not fetched.
- Discrepancies: none.
- Use (main.tex l.194): cited as the Epps–Pulley test used by SIGReg. This is the source of that statistic (the ECF against a Gaussian CF with a Gaussian weight), so the use is correct.
- Optional: add `doi = {10.1093/biomet/70.3.723}`.
- URL: https://doi.org/10.1093/biomet/70.3.723 (corroborated by https://arxiv.org/abs/2106.13962)

### yu2015daviskahan — 🟡 WARN (not cited)
- Checked: title "A useful variant of the Davis–Kahan theorem for statisticians", authors Yi Yu, Tengyao Wang, Richard J. Samworth, Biometrika 2015, 102(2):315–323, DOI 10.1093/biomet/asv008 (RePEc and arXiv:1405.0680).
- Discrepancies: the metadata is correct, but there is **no `\cite{yu2015daviskahan}` in any .tex file** under paper/, and "Davis–Kahan" is never mentioned. With natbib/BibTeX it will simply not appear in the bibliography. Either cite it where the proofs use a subspace-perturbation bound (e.g. the alignment theorem's proof) or remove it from the bib.
- URL: https://ideas.repec.org/a/oup/biomet/v102y2015i2p315-323..html · https://arxiv.org/abs/1405.0680

### golub1979gcv — 🟢 PASS
- Checked: title, authors (Gene H. Golub, Michael Heath, Grace Wahba), Technometrics 21(2):215–223, 1979.
- Discrepancies: none.
- Use (l.214): GCV for choosing the ridge penalty, which is exactly what the paper introduces.
- URL: https://researchr.org/publication/GolubHeathG.Wahba1979/bibtex · https://sites.stat.washington.edu/courses/stat527/s13/readings/golubetal79.pdf

### liu2019roberta — 🟢 PASS
- Checked on the arXiv abstract page: title, all 10 authors in order (Liu, Ott, Goyal, Du, Joshi, Chen, Levy, Lewis, Zettlemoyer, Stoyanov), 2019. No journal-ref or comment names a venue, and it is normally cited as an arXiv preprint.
- Discrepancies: none.
- Use (l.246): a frozen text encoder. Appropriate.
- URL: https://arxiv.org/abs/1907.11692

### reimers2019sbert — 🟡 WARN (venue string)
- Checked in the ACL Anthology (D19-1410): title, authors (Nils Reimers, Iryna Gurevych), EMNLP-IJCNLP 2019, Hong Kong.
- Discrepancies: the venue was the joint EMNLP-IJCNLP 2019 conference. `EMNLP` is acceptable shorthand; the change is optional.
- Use (l.246): a frozen text encoder. Appropriate.
- Suggested (optional):
```bibtex
@inproceedings{reimers2019sbert,
  title     = {Sentence-{BERT}: Sentence Embeddings using Siamese {BERT}-Networks},
  author    = {Reimers, Nils and Gurevych, Iryna},
  booktitle = {EMNLP-IJCNLP},
  year      = {2019}
}
```
- URL: https://aclanthology.org/D19-1410

### behnamghader2024llm2vec — 🟢 PASS
- Checked on arXiv 2404.05961 (comment: "Accepted to COLM 2024") and the ServiceNow research page (COLM 2024): title, all 6 authors in order (BehnamGhader, Adlakha, Mosbach, Bahdanau, Chapados, Reddy).
- Discrepancies: none. The entry is already @inproceedings with booktitle COLM, 2024. The OpenReview page was blocked by a browser check, so it was not used to confirm.
- Use (l.246): an LLM-based frozen encoder (4096-dim, matching LLaMA/Mistral-7B backbones). Appropriate.
- URL: https://arxiv.org/abs/2404.05961 · https://www.servicenow.com/research/publication/parishad-behnamghader-llm2-colm2024.html

### mernyei2020wikics — 🟡 WARN (workshop venue not given)
- Checked on the arXiv abstract page: title, authors (Péter Mernyei, Cătălina Cangea), 2020. The arXiv comment says "Graph Representation Learning and Beyond workshop (ICML 2020)". v2 (Jan 2022) corrected some reported metrics. There is no journal-ref.
- Discrepancies: the bib gives it only as an arXiv preprint. It was presented at the ICML 2020 GRL+ workshop, which is non-archival, so keeping arXiv is acceptable. An optional update:
```bibtex
@inproceedings{mernyei2020wikics,
  title     = {Wiki-{CS}: A {Wikipedia}-Based Benchmark for Graph Neural Networks},
  author    = {Mernyei, P\'eter and Cangea, C\u{a}t\u{a}lina},
  booktitle = {ICML Workshop on Graph Representation Learning and Beyond (GRL+)},
  year      = {2020}
}
```
- Use (l.242): the source of the WikiCS dataset. Appropriate. Note that the original paper reports a mean degree of 36.94. The paper's "mean observed degree 25.1" is for the observed split, so there is no conflict, but make sure the text says "observed" (it does).
- URL: https://arxiv.org/abs/2007.02901


## Phase 5 — Reference verification, batch R5

### platonov2023critical — 🟢 PASS
- Checked: the title, all five authors in order (Platonov, Kuznedelev, Diskin, Babenko, Prokhorenkova) and the year match arXiv 2302.11640. The ICLR 2023 poster page confirms the venue.
- Discrepancies: none. The bib title is title-cased while arXiv uses sentence case; both are fine.
- Support: cited for Amazon-ratings and Roman-empire, which this paper introduced, so the citation fits. The same sentence also lists Wisconsin, Cornell and Texas. Those datasets come from Pei et al. 2020 (Geom-GCN), not from this paper. Optional: also cite Geom-GCN for them (minor, not counted as a failure).
- URL: https://iclr.cc/virtual/2023/poster/11466 · https://arxiv.org/abs/2302.11640

### peyre2016gromov — 🟢 PASS
- Checked: the title, the authors (Peyré, Cuturi, Solomon) and ICML 2016 (PMLR 48:2664–2672) match the PMLR page.
- Discrepancies: none.
- Support: cited for entropic Gromov-Wasserstein. The paper defines an entropy-regularized GW and solves it with an iterative algorithm, so the citation fits.
- URL: https://proceedings.mlr.press/v48/peyre16.html

### davis1970rotation — 🟢 PASS
- Checked: the title "The Rotation of Eigenvectors by a Perturbation. III", the authors (Chandler Davis, W. M. Kahan), the venue (SIAM J. Numer. Anal. 7(1):1–46, 1970) and the DOI 10.1137/0707001, from Scilit/MaRDI.
- Discrepancies: none. Adding volume, pages or DOI is optional.
- Support: cited for the sin Θ theorem. This paper is the original source of the Davis–Kahan sin Θ theorem, so the citation fits.
- URL: https://doi.org/10.1137/0707001 · https://scilit.com/publications/21df6ee3af266e874be3f47562bd2183

### perozzi2014deepwalk — 🟢 PASS
- Checked: the title, the authors (Perozzi, Al-Rfou, Skiena) and KDD 2014 (pp. 701–710) match. arXiv 1403.6652.
- Discrepancies: none.
- Support: cited as a random-walk node embedding method, which is accurate.
- URL: https://arxiv.org/abs/1403.6652

### tang2015line — 🟢 PASS
- Checked: the title and all six authors in order (Tang, Qu, Wang, Zhang, Yan, Mei) match arXiv 1503.03578. The arXiv comment says "WWW 2015", DOI 10.1145/2736277.2741093.
- Discrepancies: none.
- Support: cited as a node embedding method next to DeepWalk and node2vec. LINE learns from first- and second-order proximity through edge sampling rather than from random walks, but grouping it with "random-walk node embeddings" is common and acceptable (minor wording point, no change needed).
- URL: https://arxiv.org/abs/1503.03578

### grover2016node2vec — 🟢 PASS
- Checked: the title, the authors (Grover, Leskovec) and KDD 2016 match arXiv 1607.00653 and the SNAP project page.
- Discrepancies: none.
- Support: cited as a biased random-walk embedding method, which is accurate.
- URL: https://arxiv.org/abs/1607.00653 · https://snap.stanford.edu/node2vec

### belkin2003laplacian — 🟢 PASS
- Checked: the title, the authors (Belkin, Niyogi) and Neural Computation 15(6):1373–1396, June 2003, match.
- Discrepancies: none.
- Support: cited for spectral embeddings, which is accurate.
- URL: https://cir.nii.ac.jp/crid/1362262945698893568?lang=en

### Summary
7 PASS, 0 WARN, 0 FAIL. One optional fix: add a Geom-GCN citation (Pei et al., ICLR 2020) for Wisconsin, Cornell and Texas.


## Phase 5: Reference check, batch R6

Sources: Semantic Scholar title-match API, arXiv export API, web search (ICLR and KDD pages). DBLP refused automated access (Anubis bot block), so the DBLP keys below come from Semantic Scholar's externalIds.

### gasteiger2019appnp — 🟢 PASS
- Title, authors (Klicpera, Bojchevski, Günnemann, in that order) and venue all match. Semantic Scholar lists ICLR with DBLP key conf/iclr/KlicperaBG19. arXiv 1810.05997, so ICLR 2019.
- Note: the key says "gasteiger", but the paper was published under "Klicpera", the author's name at the time. The bib author field is correct as written. Nothing to change.
- Cited for personalized PageRank propagation: supported (APPNP).
- URL: https://arxiv.org/abs/1810.05997 (DBLP conf/iclr/KlicperaBG19)

### chien2022giant — 🟢 PASS
- Title matches (the official title capitalizes it as "Multi-scale", while the bib has "Multi-Scale", which is only a case difference). The 7 authors match in order: Chien, Chang, Hsieh, Yu, Zhang, Milenkovic, Dhillon. Venue is ICLR 2022 (DBLP conf/iclr/ChienCHYZMD22, arXiv 2111.00064).
- Cited for fine-tuning the text encoder on graph signals: supported (GIANT trains the LM with neighborhood prediction).
- URL: https://arxiv.org/abs/2111.00064

### zhao2023glem — 🟢 PASS
- Title matches. The 8 authors match in order, per arXiv 2210.14709: Zhao, Qu, Li, Yan, Liu, Li, Xie, Tang. Published at ICLR 2023 (oral, notable top 5%), per the iclr.cc poster and oral pages and the arXiv comment.
- Cited for LM–GNN training on text-attributed graphs: supported (variational EM alternates between LM and GNN).
- URL: https://iclr.cc/virtual/2023/poster/11365 ; https://arxiv.org/abs/2210.14709

### he2024tape — 🟢 PASS
- Title matches. The 6 authors match in order: He, Bresson, Laurent, Perold, LeCun, Hooi. Venue is ICLR 2024 (DBLP conf/iclr/HeB0PLH24, arXiv 2305.19523).
- Cited for adding LM explanations to node text: supported.
- URL: https://arxiv.org/abs/2305.19523

### liu2024ofa — 🟢 PASS
- Title matches. The 7 authors match arXiv 2310.00149 in order: Hao Liu, Jiarui Feng, Lecheng Kong, Ningyue Liang, Dacheng Tao, Yixin Chen, Muhan Zhang. Semantic Scholar gives "Ning Liang", but arXiv has "Ningyue Liang", which is what the bib uses. Semantic Scholar lists the venue as ICLR, which fits ICLR 2024 for an arXiv paper from Sep 2023.
- Cited for one graph model across tasks over encoded text: supported.
- URL: https://arxiv.org/abs/2310.00149

### volkovs2017dropoutnet — 🟢 PASS
- Title and authors match (Volkovs, Yu, Poutanen). Venue is NeurIPS 2017 (DBLP conf/nips/VolkovsYP17).
- Cited for content features trained to stand in for missing interactions: supported (input dropout on preference inputs for cold start).
- URL: https://api.semanticscholar.org/CorpusID:5797051 (DBLP conf/nips/VolkovsYP17)

### ying2018pinsage — 🟢 PASS
- Title matches. The 6 authors match arXiv 1806.01973 in order: Ying, He, Chen, Eksombatchai, Hamilton, Leskovec. Published at KDD 2018 (DOI 10.1145/3219819.3219890).
- Cited for graph convolutions over content features for recommendation: supported (PinSage uses visual and text features of pins).
- URL: https://arxiv.org/abs/1806.01973 ; https://doi.org/10.1145/3219819.3219890

### Summary
7 🟢 PASS, 0 🟡 WARN, 0 🔴 FAIL. No BibTeX changes needed.


## Phase 5 — Reference verification, batch R7

Summary: 🟢 8 PASS · 🟡 1 WARN · 🔴 0 FAIL

---

### huang2013dssm — 🟢 PASS
- Checked: title, 6 authors (Huang, He, Gao, Deng, Acero, Heck) in order, CIKM 2013. All match.
- Cited for: two-tower text model trained on observed edges (related work, l.379). DSSM maps queries and documents into a shared space with two encoders trained on clickthrough data, so the citation fits.
- URL: https://www.microsoft.com/en-us/research/publication/learning-deep-structured-semantic-models-for-web-search-using-clickthrough-data/

### yi2019sampling — 🟢 PASS
- Checked: title, 9 authors (Yi, Yang, Hong, Cheng, Heldt, Kumthekar, Zhao, Wei, Chi) in order, RecSys 2019. All match.
- Cited for: two-tower retrieval model (l.379). This is the paper behind YouTube's two-tower retrieval with in-batch negatives and sampling-bias correction, so the citation fits.
- URL: https://research.google/pubs/pub48840/

### li2023evaluating — 🟢 PASS
- Checked: title, 8 authors (Li, Shomer, Mao, Zeng, Ma, Shah, Tang, Yin) in order, NeurIPS 2023 Datasets and Benchmarks Track (confirmed on the proceedings page).
- Optional style point: the booktitle "NeurIPS Datasets and Benchmarks Track" is correct. Shorten it to `NeurIPS` only if you want every booktitle to be a bare venue abbreviation.
- Cited for: "random negatives can make the task easy" (l.379). The paper lists easy negative samples as a pitfall and proposes HeaRT hard negatives, so the citation fits.
- URL: https://proceedings.neurips.cc/paper_files/paper/2023/hash/0be50b4590f1c5fdf4c8feddd63c4f67-Abstract-Datasets_and_Benchmarks.html

### chen2020simclr — 🟢 PASS
- Checked: title, 4 authors (Chen, Kornblith, Norouzi, Hinton), ICML 2020 (PMLR 119). All match.
- Cited for: contrastive image SSL (l.385). Fits.
- URL: https://proceedings.mlr.press/v119/chen20j.html

### grill2020byol — 🟢 PASS
- Checked: title, all 14 authors in the proceedings order (Grill, Strub, Altché, Tallec, Richemond, Buchatskaya, Doersch, Avila Pires, Guo, Gheshlaghi Azar, Piot, Kavukcuoglu, Munos, Valko), NeurIPS 2020. All match.
- Cited for: image SSL without negatives (l.385). Fits.
- URL: https://papers.nips.cc/paper/2020/hash/f3ada80d5c4ee70142b17b8192b2958e-Abstract.html

### zbontar2021barlow — 🟢 PASS
- Checked: title, 5 authors (Zbontar, Jing, Misra, LeCun, Deny), ICML 2021 (PMLR 139). All match.
- Cited for: image SSL without negatives (l.385). Fits.
- URL: https://proceedings.mlr.press/v139/zbontar21a.html

### hao2020deal — 🟢 PASS
- Checked: title, 5 authors (Hao, Cao, Fang, Xie, Wang) in order, IJCAI 2020 (main track, DOI 10.24963/ijcai.2020/168). All match.
- Cited for: DEAL, with an attribute encoder and a structure encoder aligned to score links for new nodes that have only attributes (l.76, 286, 379). This matches the paper's own description.
- URL: https://www.ijcai.org/Proceedings/2020/168

### samy2025leap — 🟡 WARN (has been published; the arXiv entry is out of date)
- Checked: arXiv 2503.03331 exists. Authors Ahmed E. Samy, Zekarias T. Kefato and Šarūnas Girdzijauskas match.
- **Published version:** "Leap: Inductive Link Prediction via Learnable Topology Augmentation", in *Machine Learning, Optimization, and Data Science, 10th International Conference, LOD 2024* (Castiglione della Pescaia, Italy, Sept 22–25, 2024), Revised Selected Papers Part I, LNCS, pp. 448–463, Springer. Online since 4 March 2025; DOI 10.1007/978-3-031-82481-4_31. Confirmed through Crossref and the arXiv comments field ("published in Machine Learning, Optimization, and Data Science, Springer Nature Switzerland").
- Minor: the published title writes "Leap", not "LEAP". Keeping `{LEAP}` for the method name is fine.
- Cited for: an inductive cold-start link-prediction GNN that links new nodes to anchor nodes through learned edge weights (l.87, 290, 500). This fits the abstract ("learnable augmentation ... learning edge weights between anchor nodes selected from the graph and new nodes"). The abstract and the README do not mention PageRank, and I could not get the full text, so I could not check the claim that anchors are chosen by PageRank. The paper says it comes from the released code, which is plausible.
- Suggested BibTeX (proceedings published 2025, conference held 2024; use `year = {2024}` if you prefer the conference year):
```bibtex
@inproceedings{samy2025leap,
  title     = {{LEAP}: Inductive Link Prediction via Learnable Topology Augmentation},
  author    = {Samy, Ahmed E. and Kefato, Zekarias T. and Girdzijauskas, {\v{S}}ar{\=u}nas},
  booktitle = {LOD},
  year      = {2025}
}
```
- URLs: https://doi.org/10.1007/978-3-031-82481-4_31 · https://arxiv.org/abs/2503.03331

### hu2020ogb — 🟢 PASS
- Checked: title, 8 authors (Hu, Fey, Zitnik, Dong, Ren, Liu, Catasta, Leskovec) in order, NeurIPS 2020. All match.
- Cited for: the ogbn-arxiv dataset (l.296). OGB introduces ogbn-arxiv, whose nodes carry publication years, so it supports the chronological split. Fits.
- URL: https://neurips.cc/virtual/2020/poster/16995 (arXiv 2005.00687)


