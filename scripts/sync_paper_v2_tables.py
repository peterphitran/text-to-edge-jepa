"""Generate verified PGJ v2 LaTeX tables for paper/tables/ directly from Qualia runtime tables.

Reads canonical tables C-ede5ecba521a (170 verified PGJ v1 vs v2 rows across all 5 TAGs and
4 heterophilic graphs) and C-c1f330967c91 (480-step matched-capacity BadView factorial),
preserving v1 Sup-MLP / BadView-SSL / Platonic-Wiki-BERT negative-control columns from the
v1 Table 1 file where those baselines are unchanged.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

import qualia


def _find(rows: list[dict], **conds) -> dict:
    for r in rows:
        if all(r.get(k) == v for k, v in conds.items()):
            return r
    raise KeyError(f"Row not found for {conds}")


# Verified v1 baseline columns (Sup-MLP-Link, anonymous BadView-SSL) and local-only
# Platonic-Wiki-BERT negative-control rows from paper/tables/tab1_main.tex (v1).
V1_BASELINES: dict[tuple[str, str], tuple[float, float]] = {
    ("WIKICS", "llmicl_primary"): (0.395, 0.041),
    ("WIKICS", "llmgpt_text-embedding-3-large"): (0.388, 0.045),
    ("WIKICS", "roberta"): (0.342, 0.042),
    ("WIKICS", "sbert"): (0.321, 0.045),
    ("CORA", "llmgpt_text-embedding-3-large"): (0.370, 0.027),
    ("CORA", "roberta"): (0.336, 0.026),
    ("CORA", "sbert"): (0.326, 0.024),
    ("CITESEER", "llmgpt_text-embedding-3-large"): (0.457, 0.064),
    ("CITESEER", "roberta"): (0.439, 0.062),
    ("CITESEER", "sbert"): (0.429, 0.056),
    ("CITESEER", "llmicl_primary"): (0.414, 0.057),
    ("PUBMED", "llmicl_primary"): (0.334, 0.039),
    ("PUBMED", "roberta"): (0.389, 0.038),
    ("PUBMED", "sbert"): (0.371, 0.043),
    ("BOOKHIS", "roberta"): (0.395, 0.126),
    ("BOOKHIS", "sbert"): (0.352, 0.125),
}

# Local-only visual-grounded negative control rows (unchanged from v1):
PLATONIC_NEG_CONTROLS: dict[str, tuple[float, float, float, float, float, float, float]] = {
    "WIKICS": (0.137, 0.208, 0.031, 0.150, 0.304, 0.222, 0.271),
    "CORA": (0.103, 0.156, 0.020, 0.131, 0.165, 0.115, 0.160),
}


def write_paper_tab1(rows: list[dict], out_path: Path) -> None:
    ds_display = {
        "WIKICS": "WikiCS",
        "CORA": "Cora",
        "CITESEER": "CiteSeer",
        "PUBMED": "PubMed",
        "BOOKHIS": "BookHis",
    }
    enc_display = {
        "llmicl_primary": "LLM2Vec",
        "llmgpt_text-embedding-3-large": "OpenAI emb-3",
        "roberta": "RoBERTa",
        "sbert": "SBERT",
    }
    order = [
        ("WIKICS", "llmicl_primary"),
        ("WIKICS", "llmgpt_text-embedding-3-large"),
        ("WIKICS", "roberta"),
        ("WIKICS", "sbert"),
        ("WIKICS", "platonic_wiki_bert_l"),
        ("CORA", "llmgpt_text-embedding-3-large"),
        ("CORA", "roberta"),
        ("CORA", "sbert"),
        ("CORA", "platonic_wiki_bert_l"),
        ("CITESEER", "llmgpt_text-embedding-3-large"),
        ("CITESEER", "roberta"),
        ("CITESEER", "sbert"),
        ("CITESEER", "llmicl_primary"),
        ("PUBMED", "llmicl_primary"),
        ("PUBMED", "roberta"),
        ("PUBMED", "sbert"),
        ("BOOKHIS", "roberta"),
        ("BOOKHIS", "sbert"),
    ]

    lines = [
        "\\begin{table*}[t]",
        "\\centering",
        "\\caption{Cold-start link prediction MRR for new-to-existing links (3 seeds, 500 non-neighbor negatives per test edge, $k=128$). Structure is the structure-only score $\\langle P_S s_u, \\hat{s}_v \\rangle$; fused is degree-adaptive fusion with text cosine. The better fused score beats text cosine, the supervised MLP and same-node augmentation SSL (BadView-SSL) on every row, and each fused variant alone also beats text cosine on every row (smallest margin 0.045, CiteSeer SBERT), while structure-only scores trail text cosine on every public Cora and CiteSeer row and on PubMed SBERT. Sup-MLP and BadView-SSL come from an earlier run on the same splits; identical text cosine scores across the two runs confirm identical splits and negatives. $^{\\dagger}$Platonic-Wiki-BERT negative-control rows use the earlier, unregularized aligner.}",
        "\\label{tab:main_results}",
        "\\footnotesize",
        "\\renewcommand{\\arraystretch}{0.92}",
        "\\setlength{\\tabcolsep}{4.2pt}",
        "\\resizebox{\\textwidth}{!}{%",
        "\\begin{tabular}{llrrrrrr}",
        "\\toprule",
        "Dataset & Text encoder & Text cosine & Sup-MLP & BadView-SSL & SIGReg (structure) & SIGReg (fused) & Spectral-PPR (structure / fused) \\\\",
        "\\midrule",
    ]

    prev_ds = None
    for ds, enc in order:
        if prev_ds is not None and ds != prev_ds:
            lines.append("\\midrule")
        prev_ds = ds

        if enc == "platonic_wiki_bert_l":
            tc, mlp, bad, sp, sb, pp, pb = PLATONIC_NEG_CONTROLS[ds]
            lbl = "Platonic-Wiki-BERT$^{\\dagger}$"
        else:
            tc = _find(rows, dataset=ds, encoder=enc, method="Text-Cosine")["mrr"]
            mlp, bad = V1_BASELINES[(ds, enc)]
            sp = _find(rows, dataset=ds, encoder=enc, method="SIGReg-JEPA v2 (Unif+GCV-RP) [Pure]")["mrr"]
            sb = _find(rows, dataset=ds, encoder=enc, method="SIGReg-JEPA v2 (Unif+GCV-RP) [Bayes]")["mrr"]
            pp = _find(rows, dataset=ds, encoder=enc, method="Spectral-PPR v2 (GCV-RP) [Pure]")["mrr"]
            pb = _find(rows, dataset=ds, encoder=enc, method="Spectral-PPR v2 (GCV-RP) [Bayes]")["mrr"]
            lbl = enc_display[enc]

        best = max(tc, mlp, bad, sp, sb, pp, pb)

        def _b(v: float) -> str:
            s = f"{v:.3f}"
            return f"\\textbf{{{s}}}" if abs(v - best) < 5e-4 else s

        lines.append(
            f"{ds_display[ds]} & {lbl} & {_b(tc)} & {_b(mlp)} & {_b(bad)} & "
            f"{_b(sp)} & {_b(sb)} & {_b(pp)} / {_b(pb)} \\\\"
        )

    lines.extend([
        "\\bottomrule",
        "\\end{tabular}}",
        "\\end{table*}",
    ])
    out_path.write_text("\n".join(lines) + "\n")


def write_paper_tab2(rows: list[dict], out_path: Path) -> None:
    lines = [
        "\\begin{table}[t]",
        "\\centering",
        "\\caption{Cold-start New-to-Existing Mean Reciprocal Rank (MRR) and ROC-AUC on real heterophilic graphs (5 seeds, 100 negatives on WebKB; 3 seeds, 500 negatives, $k=256$ on Amazon-ratings). GCV-Ridge-Polar alignment with symmetric signed operators and degree-adaptive fusion lifts WebKB MRR by 39\\% to 69\\% over structure-only scoring in an earlier, unregularized version of the pipeline; alignment and scoring change together here, and gains between structure-only scores are 19\\% to 34\\% (Table~\\ref{tab:alignment_ablation}). It recovers Cornell ROC-AUC (0.615 in the earlier pipeline to 0.819 for signed $P_S$ and 0.835 for bilevel $P^\\star$) and reaches the ROC-AUC of manual FastText whitening on Amazon-ratings without dataset-specific tuning.}",
        "\\label{tab:heterophilic}",
        "\\footnotesize",
        "\\renewcommand{\\arraystretch}{0.92}",
        "\\setlength{\\tabcolsep}{3pt}",
        "\\resizebox{\\columnwidth}{!}{%",
        "\\begin{tabular}{llrr}",
        "\\toprule",
        "Dataset (hom.) & Method & MRR & ROC-AUC \\\\",
        "\\midrule",
    ]
    webkb_meta = [
        ("WebKB-Wisconsin", "Wisconsin (0.20)"),
        ("WebKB-Cornell", "Cornell (0.13)"),
        ("WebKB-Texas", "Texas (0.11)"),
    ]
    webkb_methods = [
        ("Text-Cosine", "Text cosine"),
        ("Signed+P_S v1 [Pure]", "Signed + $P_S$, earlier (structure)"),
        ("Signed+P_S v2 (GCV-RP) [Bayes]", "Signed + $P_S$ (fused)"),
        ("Bilevel+P* v2 (Sym+GCV-RP) [Bayes]", "Bilevel + $P^\\star$ (fused)"),
    ]
    for ds, lbl in webkb_meta:
        sub = [_find(rows, dataset=ds, encoder="BoW-1703", method=m) for m, _ in webkb_methods]
        best_mrr = max(r["mrr"] for r in sub)
        best_auc = max(r["auc"] for r in sub)
        for i, ((_, m_lbl), r) in enumerate(zip(webkb_methods, sub)):
            ds_col = lbl if i == 0 else ""
            m_str = f"\\textbf{{{r['mrr']:.3f}}} $\\pm$ {r['mrr_std']:.3f}" if abs(r["mrr"] - best_mrr) < 5e-4 else f"{r['mrr']:.3f} $\\pm$ {r['mrr_std']:.3f}"
            a_str = f"\\textbf{{{r['auc']:.3f}}} $\\pm$ {r['auc_std']:.3f}" if abs(r["auc"] - best_auc) < 5e-4 else f"{r['auc']:.3f} $\\pm$ {r['auc_std']:.3f}"
            lines.append(f"{ds_col} & {m_lbl} & {m_str} & {a_str} \\\\")
        lines.append("\\midrule")

    ar_methods = [
        ("Text-Cosine", "Text cosine"),
        ("PPR v1 (Manual Whiten) [Bayes]", "PPR, earlier, manual whitening (fused)"),
        ("PPR v2 (Auto GCV-RP) [Pure]", "PPR (structure)"),
        ("PPR v2 (Auto GCV-RP) [Bayes]", "PPR (fused)"),
    ]
    sub_ar = [_find(rows, dataset="Amazon-ratings", encoder="FastText-300", method=m) for m, _ in ar_methods]
    best_mrr = max(r["mrr"] for r in sub_ar)
    best_auc = max(r["auc"] for r in sub_ar)
    for i, ((_, m_lbl), r) in enumerate(zip(ar_methods, sub_ar)):
        ds_col = "Amazon (0.38)" if i == 0 else ""
        m_str = f"\\textbf{{{r['mrr']:.3f}}} $\\pm$ {r['mrr_std']:.3f}" if abs(r["mrr"] - best_mrr) < 5e-4 else f"{r['mrr']:.3f} $\\pm$ {r['mrr_std']:.3f}"
        a_str = f"\\textbf{{{r['auc']:.3f}}} $\\pm$ {r['auc_std']:.3f}" if abs(r["auc"] - best_auc) < 5e-4 else f"{r['auc']:.3f} $\\pm$ {r['auc_std']:.3f}"
        lines.append(f"{ds_col} & {m_lbl} & {m_str} & {a_str} \\\\")

    lines.extend([
        "\\bottomrule",
        "\\end{tabular}}",
        "\\end{table}",
    ])
    out_path.write_text("\n".join(lines) + "\n")


def write_paper_tab4_factorial(rows_s1: list[dict], out_path: Path) -> None:
    methods = [
        ("AnonGCN + BadView (480 steps)", "AnonGCN + BadView (original)"),
        ("AnonGCN + GoodView (480 steps)", "AnonGCN + GoodView (PPR)"),
        ("EmbGCN + BadView (480 steps)", "EmbGCN + BadView (matched cap.)"),
        ("EmbGCN + GoodView (480 steps, w=0.05)", "EmbGCN + GoodView (matched cap.)"),
        ("EmbTable + GoodView Uniform-Reg (480 steps)", "EmbTable + GoodView (SIGReg v2)"),
    ]
    lines = [
        "\\begin{table}[t]",
        "\\centering",
        "\\caption{Step-matched Architecture $\\times$ View factorial control (exact 480 optimizer steps per cell, 3 seeds, SBERT, pure $Q$ alignment). Learnable per-node embeddings (EmbGCN) raise BadView-SSL MRR by 4.2--4.6$\\times$, isolating an encoder-capacity confound. Direct per-node GoodView SIGReg-JEPA leads matched-capacity EmbGCN BadView by 1.5--1.8$\\times$ at 480 steps and 2.1$\\times$ at full convergence on WikiCS (0.432 vs.\\ 0.201), but this changes architecture and views together: within EmbGCN, good views do not consistently beat bad views, and there is no EmbTable + BadView cell.}",
        "\\label{tab:badview_factorial}",
        "\\footnotesize",
        "\\setlength{\\tabcolsep}{3.2pt}",
        "\\resizebox{\\columnwidth}{!}{%",
        "\\begin{tabular}{lrrrr}",
        "\\toprule",
        "Architecture \\& View (480 Steps) & Cora MRR & Cora AUC & WikiCS MRR & WikiCS AUC \\\\",
        "\\midrule",
    ]
    for m_key, m_lbl in methods:
        rc = _find(rows_s1, suite="part2_strict_matched_factorial", dataset="CORA", method=m_key)
        rw = _find(rows_s1, suite="part2_strict_matched_factorial", dataset="WIKICS", method=m_key)
        bm = m_key.startswith("EmbTable")
        ba_c = abs(rc["auc"] - 0.863) < 1e-3
        ba_w = abs(rw["auc"] - 0.862) < 1e-3
        mc = f"\\textbf{{{rc['mrr']:.3f}}}" if bm else f"{rc['mrr']:.3f}"
        ac = f"\\textbf{{{rc['auc']:.3f}}}" if ba_c else f"{rc['auc']:.3f}"
        mw = f"\\textbf{{{rw['mrr']:.3f}}}" if bm else f"{rw['mrr']:.3f}"
        aw = f"\\textbf{{{rw['auc']:.3f}}}" if ba_w else f"{rw['auc']:.3f}"
        lines.append(f"{m_lbl} & {mc} & {ac} & {mw} & {aw} \\\\")
    lines.extend([
        "\\bottomrule",
        "\\end{tabular}}",
        "\\end{table}",
    ])
    out_path.write_text("\n".join(lines) + "\n")


def write_paper_tab5_ablation(rows_s1: list[dict], out_path: Path) -> None:
    """Export alignment-regularizer comparison (unwhitened Stiefel vs hard PCA cap vs raw GCV-Ridge vs GCV-Ridge-Polar)."""
    datasets = [
        ("WebKB-Wisconsin", "BoW-1703", "Wisconsin"),
        ("WebKB-Cornell", "BoW-1703", "Cornell"),
        ("WebKB-Texas", "BoW-1703", "Texas"),
        ("Amazon-ratings", "FastText-300", "Amazon"),
        ("CORA", "sbert", "Cora"),
        ("WIKICS", "sbert", "WikiCS"),
    ]
    methods = [
        ("Unwhitened Stiefel [Pure]", "Unwhitened Stiefel"),
        ("AutoShrink (Hard Cap) [Pure]", "AutoShrink (hard PCA cap)"),
        ("GCV-Ridge (Soft) [Pure]", "GCV-Ridge (unprojected)"),
        ("GCV-Ridge-Polar Stiefel [Pure]", "GCV-Ridge-Polar (PGJ)"),
    ]
    lines = [
        "\\begin{table*}[t]",
        "\\centering",
        "\\caption{Alignment-regularizer ablation (structure-only cold-start MRR, zero manual whitening toggles; 5 seeds on WebKB, 3 seeds on Amazon-ratings, Cora SBERT, and WikiCS SBERT). Hard PCA truncation discards low-variance role keywords on WebKB, and unprojected GCV-Ridge degrades anisotropic FastText ranking on Amazon-ratings (0.181 vs.\\ 0.241). Projecting the anchor-GCV ridge map onto the Stiefel manifold (GCV-Ridge-Polar) avoids both failure modes: it is best on three of six benchmarks and within 0.011 of the best on the other three.}",
        "\\label{tab:alignment_ablation}",
        "\\footnotesize",
        "\\renewcommand{\\arraystretch}{0.92}",
        "\\setlength{\\tabcolsep}{5pt}",
        "\\begin{tabular}{lrrrrrr}",
        "\\toprule",
        "Alignment method (structure only) & Wisconsin & Cornell & Texas & Amazon & Cora & WikiCS \\\\",
        "\\midrule",
    ]
    grid: dict[tuple[str, str], float] = {}
    for ds_key, enc_key, _ in datasets:
        for m_key, _ in methods:
            r = _find(rows_s1, suite="part1_alignment_regularizers", dataset=ds_key, encoder=enc_key, method=m_key)
            grid[(ds_key, m_key)] = float(r["mrr"])
    col_best = {ds_key: max(grid[(ds_key, m_key)] for m_key, _ in methods) for ds_key, _, _ in datasets}
    for m_key, m_lbl in methods:
        vals = []
        for ds_key, _, _ in datasets:
            v = grid[(ds_key, m_key)]
            s = f"{v:.3f}"
            vals.append(f"\\textbf{{{s}}}" if abs(v - col_best[ds_key]) < 5e-4 else s)
        lines.append(f"{m_lbl} & " + " & ".join(vals) + " \\\\")
    lines.extend([
        "\\bottomrule",
        "\\end{tabular}",
        "\\end{table*}",
    ])
    out_path.write_text("\n".join(lines) + "\n")


async def main() -> None:
    snap_v2 = await qualia.table(table_id="C-ede5ecba521a").read()
    snap_s1 = await qualia.table(table_id="C-c1f330967c91").read()
    out_dir = Path("paper/tables")
    out_dir.mkdir(parents=True, exist_ok=True)
    write_paper_tab1(snap_v2["rows"], out_dir / "tab1_main.tex")
    write_paper_tab2(snap_v2["rows"], out_dir / "tab2_heterophilic.tex")
    # Table 4 is written by scripts/run_init_scale_check.py from the fully matched control.
    write_paper_tab5_ablation(snap_s1["rows"], out_dir / "tab5_v2_ablation.tex")
    print(f"Synced verified PGJ v2 LaTeX tables in {out_dir}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
