# Paper revision drafts (writing and figure guide review)

These are proposals, not edits. The writing guide (LLM.1) recommends that the author decide what goes into the paper, so nothing below has been applied to `paper/main.tex`. Each item says what it replaces. Numbers in the drafts come from the current tables and from `outputs/`.

---

## D1. Make the story consistent: the fusion rule is the main result (G.2)

### D1a. Alignment-law paragraph, first sentence (Section "Alignment Law and Benchmarks")

Replace:

> Figure~\ref{fig:alignment_law} presents our central empirical finding.

With:

```latex
Figure~\ref{fig:alignment_law} asks whether the quality of the structure-to-text alignment can be judged without labels.
```

### D1b. Conclusion, first paragraph

Replace the paragraph that begins "Viewing an attributed homogeneous graph as two independent modalities..." with:

```latex
Cold-start link prediction does not have to choose between text and structure. A new node has no edges, but the node it may link to often does, and weighting an aligned structural score by that node's observed degree improves on text alone across five text-attributed graphs. Our controls locate the gain. It survives degree-matched negatives, so it is not explained by node popularity. It comes mostly from the fusion rule rather than from self-supervised structure, since a supervised text tower given the same rule matches it. And a training-free spectral encoder delivers it at a fraction of the tower's training cost on the largest graph. For cold-start settings, the more useful question may be how much to trust structure for each candidate, rather than which structural encoder to train. Label-free Mutual-10NN alignment may help choose text encoders, but this still needs validation on held-out graphs.
```

---

## D2. Fewer terms (G.1, F.1)

The paper uses about a dozen coined or technical names. Proposed plan:

| Now | Proposal | Uses now |
|---|---|---|
| "Bayes", "Bayesian", "degree-adaptive" (one rule, three names) | "degree-adaptive fusion" in text; "Fused" in table headers and legends; drop "Bayes" everywhere, including the subsection title and $\mathrm{score}_{\mathrm{Bayes}}$ (rename to $\mathrm{score}_{\mathrm{fused}}$) | 19 / 9 / 17 |
| "v1" / "v2" | Main text: call the current method PGJ with no version. Mention the earlier variant only where it is compared (the appendix ablation and the WebKB pure-to-pure numbers), as "the unregularized variant". Move the "64/64 monotonic gains over v1" claim to the appendix ablation. | 13 / 22 |
| "pure", "Pure $Q$", "pure aligned scoring" | "structure-only score" | many |
| "Stiefel projection", "Stiefel manifold" | "orthogonal map $Q$" in main text; keep "Stiefel" once in the method's definition | 12 |
| "Platonic" | Keep only in the method name and the Platonic Representation Hypothesis citation | 24 |
| "good view" / "bad view" | Keep, but define once in the intro (already done) and use "same-node augmentation baseline" in experiments instead of "BadView-SSL" where possible | 23 / 35 |
| "graphon" | Theory section only | 8 |

Also add a method-name macro (writing guide P.3): `\usepackage{xspace}` and `\newcommand{\method}{PGJ\xspace}`.

The teaser panel title "(a) Platonic Graph Alignment (PGJ v2)" should become "(a) Platonic Graph Alignment (PGJ)" once the version labels go. That is a one-line change in `scripts/plot_teaser_diagram.py`.

---

## D3. Put the fusion rule first in the Method section (S.5, S.11)

Proposed order:

1. **How much to trust structure: degree-adaptive fusion** (currently the last subsection, "Bayesian Degree Fusion")
2. **Topology-only structural encoders** (currently "Good-View Structural JEPAs")
3. **Aligning structure to text** (currently "GCV-Ridge-Polar Alignment")

New opening paragraph for the Method section, replacing the first paragraph of "Good-View Structural JEPAs":

```latex
PGJ scores a candidate link between a new node $v$ and an existing node $u$ by mixing two calibrated scores: text cosine, and a structural score that compares $u$'s topology-only embedding with $v$'s text mapped into the same space. Section~\ref{sec:fusion} describes the mixing rule, which carries most of the gain over text alone (Section~\ref{sec:two_tower}). Sections~\ref{sec:encoders} and~\ref{sec:alignment} describe how the structural embeddings and the map are built (Algorithm~\ref{alg:platonic}).
```

The first paragraph of the current fusion subsection ("On dense graphs such as WikiCS...") can stay as the motivation. Its last sentence ("We call the rule Bayesian by analogy...") can then be cut, since D2 drops the name.

New labels needed: `sec:fusion`, `sec:encoders`, `sec:alignment`.

---

## D4. Limitations paragraph (S.7)

Add to "Conclusion and Discussion", before the paragraph on open directions:

```latex
\paragraph{Limitations.}
Our evidence has five limits. First, the structural encoder is not where the gain comes from: a supervised text tower given the same degree-adaptive fusion matches or beats fused SIGReg-JEPA, so we make no claim that self-supervised structure beats supervised link learning. Second, per-candidate weights mix structure and text in different proportions within one ranking. With random negatives this costs MRR on low-degree endpoints of every graph, and two per-degree recalibrations we tried lowered overall MRR. Third, all five main graphs are homogeneous citation, Wikipedia, and book graphs with English text, and the heterophilic results rest on four small WebKB graphs with high variance across seeds. Fourth, label-free alignment ranks text encoders correctly only in sample, on the graphs used to measure it. Finally, on Cora and CiteSeer the highest-degree endpoints cannot be degree-matched, so there we cannot separate structure from popularity.
```

---

## D5. Shorter abstract (S.3): about 200 words, down from 336

```latex
A new node in a graph often arrives with text but no edges. Graph neural networks have nothing to aggregate for such a node, so cold-start link prediction usually falls back on text similarity. Yet the existing node on the other end of a candidate link often has many edges, and its neighborhood carries information that text misses. We show that a simple degree-adaptive rule captures much of this information. We map the existing node's topology-only embedding into the text space with one closed-form orthogonal map, and weight this structural score against text cosine by $w = d/(d+\tau_0)$, where $d$ is the existing node's observed degree. Across 16 configurations of five text-attributed graphs, fusion beats text cosine in mean reciprocal rank (MRR) on every configuration, reaching 0.564 on WikiCS. The gain comes from the fusion rule rather than from the structural encoder: on the five configurations we test, a supervised two-tower text model given the same rule matches it. A training-free spectral encoder reaches comparable MRR with about 21 times less training time than the tuned tower on WikiCS. With degree-matched negatives, fusion still beats text on all four graphs we test. We also bound cold-start score error by cross-modal misalignment under a latent-position graphon model.
```

This drops the WebKB, anchor, transfer and alignment-law numbers from the abstract. They stay in the introduction.

---

## D6. Split overlong paragraphs (S.1, S.2)

The guide's limit is about 14 lines in two-column format (roughly 170 words). These paragraphs are over it. Proposed split points (the new paragraph starts at the quoted sentence):

| Paragraph (first words) | Words | Split before |
|---|---|---|
| Abstract | 336 | replaced by D5 |
| "To put topology and text in one space..." (intro) | 196 | "We treat pure topology and node text as two such modalities." |
| "Further studies clarify when..." (intro) | 203 | "Label-free Mutual-10NN alignment (the average fraction..." |
| "Uniform-marginal neural SIGReg-JEPA." | 199 | "Because random-walk sampling visits high-degree hubs..." |
| "On $m$ non-isolated observed anchor nodes..." | 259 | "Before the polar step, ridge shrinkage damps..." |
| "Figure~\ref{fig:alignment_law} presents..." | 220 | "As an in-sample selection check, ..." |
| "Tuned two-tower baseline." | 288 | "We then fuse the tower with text cosine in two ways..." |
| "Table~\ref{tab:degree_matched} tests this..." | 322 | "Matching also shows how much of pure structure's..." and again before "We tried two ways to make fused scores comparable..." |
| "Anonymous 7-dimensional features fail..." (capacity) | 237 | "EmbTable + BadView is not an informative test of views..." |
| "Figure~\ref{fig:anchors} measures how many..." | 221 | "We also test completely unpaired alignment ($m = 0$)..." |

The two long theorem statements and the two long proof paragraphs in the appendix are math blocks, where the line limit matters less.

---

## D7. Give the supervised comparison its own subsection, and reorder the experiments (G.4)

The two-tower and training-cost results are `\paragraph`s inside "Alignment Law and Benchmarks", but they now carry the paper's main claim. Proposed order for "Empirical Studies":

1. Experimental Setup
2. **Main Results** (Table 1, Figure 4; the current "On dense WikiCS..." and "Table~\ref{tab:main_results} and Figure~\ref{fig:main_bars}..." paragraphs)
3. **Is the Gain from Structure or from Fusion?** (the two-tower table and paragraph, then the training-cost table and paragraph)
4. **Where Structure Helps: Degree Breakdown** (already a subsection)
5. **Choosing a Text Encoder without Labels** (the alignment-law figure and paragraph, moved out of position 2)
6. Capacity Versus View Control
7. Few-Shot Anchor Scaling
8. Heterophilic Graphs
9. Cross-Graph Hub Transfer

Items 6 to 9 support side claims. If page space is short, 7 and 9 are the first candidates for the appendix (G.4).

---

## D8. Main comparison figure (`fig4_main_comparison`)

Current problems (figure guide):

- **Panel (b):** shows only the gain from v1 to v2, which is project history rather than a claim.
- **Panel titles:** use Title Case.
- **Legends:** use internal shorthand ("Unif+GCV-RP", "Signed+P_S v1", "Bilevel v2 (Bayes)").
- **Font:** falls back to DejaVu Sans; the regenerating script asks for Arial.
- **Missing result:** no panel shows the paper's new main result.

Proposed redesign, keeping three panels in one row:

- **(a) Fusion versus text on all five graphs:** bars for text cosine, structure only, and fused (best encoder), as now, but with plain legend names.
- **(b) Same rule, different structure source:** for the five two-tower rows, show text cosine, the two-tower with degree-adaptive fusion, fused SIGReg-JEPA, and fused Spectral-PPR. This shows the paper's central control in one look.
- **(c) Heterophilic WebKB:** as now, with plain legend names ("text cosine", "signed structure, fused").

The generating script is `scripts/plot_full_table1_summary.py`. I can draft this figure once you approve the layout.

---

## D9. More references (C.3)

The paper has 31 references; the guide expects 60 or more. Candidate topics, with well-known papers to consider. **Verify every entry before adding (C.2)**:

- **Random-walk and spectral node embeddings**, which the PPR-pair encoder and Spectral-PPR descend from: DeepWalk (Perozzi et al., KDD 2014), LINE (Tang et al., WWW 2015), node2vec (Grover and Leskovec, KDD 2016), Laplacian eigenmaps (Belkin and Niyogi, Neural Computation 2003).
- **PPR propagation in GNNs:** APPNP (Gasteiger/Klicpera et al., ICLR 2019).
- **Language models on text-attributed graphs:** GIANT (Chien et al., ICLR 2022), GLEM (Zhao et al., ICLR 2023), TAPE (He et al., ICLR 2024), One-for-All (Liu et al., ICLR 2024).
- **Cold-start recommendation**, which faces the same no-interaction problem: DropoutNet (Volkovs et al., NeurIPS 2017), PinSage (Ying et al., KDD 2018).
- **Self-supervised learning** without negatives, beyond VICReg: BYOL (Grill et al., NeurIPS 2020), Barlow Twins (Zbontar et al., ICML 2021), SimCLR (Chen et al., ICML 2020).
- **Link-prediction evaluation and degree bias:** work on evaluation pitfalls and popularity in link prediction, to support the degree-matched negatives section (needs a literature search).
- **Two-tower retrieval models**, to cite for the supervised tower baseline (needs a literature search).

Also check the two 2026 Balestriero arXiv entries against the actual papers. They carry the theory, and the bib entries list only arXiv numbers.

## D10. Shorter abstract again (S.3): about 225 words, down from 347

The LEAP, arXiv and cost results pushed the abstract back to 347 words. This draft keeps every claim's condition (random splits only, wider $\tau_0$ grid on arXiv, the gate failing on LEAP) and cuts the per-case counts, which are in the body.

> A new node in a graph often arrives with text but no edges, so cold-start link prediction usually falls back on text similarity. Yet the existing node at the other end of a candidate link often has many edges. We study a one-parameter rule for using them: mix a structural score with text cosine, giving structure the weight $w = d/(d+\tau_0)$, where $d$ is the existing node's observed degree. With the component scores held fixed, this degree gate beats the best constant mixing weight on five text-attributed graphs, also with degree-matched negatives and when each new node ranks all observed nodes, and on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20. Most of its gain comes from ranking existing nodes of different degrees against each other. On random node splits the gate also improves a supervised two-tower model and DEAL over their best constant weight, but it does not help LEAP. As a label-free structural score, we map topology-only embeddings into text space with one closed-form orthogonal map (PGJ). With the gate, PGJ beats text cosine on all 16 configurations and LEAP on all five graphs, and its training-free spectral variant trains 4 to 20 times faster than a tuned two-tower model on the three larger graphs. Link-supervised structure scores higher there, and on arXiv a text-plus-popularity score and LEAP and DEAL fused with text all beat PGJ. We also bound cold-start score error by cross-modal misalignment under a latent-position graphon model.
