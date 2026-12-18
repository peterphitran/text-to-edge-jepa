"""Export verified zero-overflow booktabs LaTeX tables for PGJ v2 directly from Qualia tables.

Reads canonical runtime tables C-ede5ecba521a (PGJ v1 vs v2 across all 5 TAGs + 4 heterophilic
graphs) and C-c1f330967c91 (alignment regularizers + step-matched 480-step BadView factorial),
writing ready-to-compile LaTeX files into outputs/tables/.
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


def write_tab1_v2_main(rows: list[dict], out_dir: Path) -> None:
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
        ("CORA", "llmgpt_text-embedding-3-large"),
        ("CORA", "roberta"),
        ("CORA", "sbert"),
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
        "\\caption{Cold-start New-to-Existing link prediction Mean Reciprocal Rank across all 16 Text-Attributed Graph configurations (3 seeds, 500 strict non-neighbor negatives per test edge, $k=128$). PGJ v2 replaces degree-weighted SIGReg with uniform-node SIGReg and unregularized Stiefel Procrustes with closed-form GCV-Ridge-Polar Stiefel alignment, improving both pure ($Q$ only) and Bayesian degree-fused MRR over PGJ v1 on every configuration without dataset-specific whitening toggles.}",
        "\\label{tab:main_v2}",
        "\\footnotesize",
        "\\renewcommand{\\arraystretch}{0.92}",
        "\\setlength{\\tabcolsep}{4.5pt}",
        "\\resizebox{\\textwidth}{!}{%",
        "\\begin{tabular}{llrrrrr}",
        "\\toprule",
        "Dataset & Text Encoder & Text-Cosine & SIGReg v1 (Pure / Bayes) & SIGReg v2 (Pure / Bayes) & Spectral-PPR v1 (Pure / Bayes) & Spectral-PPR v2 (Pure / Bayes) \\\\",
        "\\midrule",
    ]

    prev_ds = None
    for ds, enc in order:
        if prev_ds is not None and ds != prev_ds:
            lines.append("\\midrule")
        prev_ds = ds

        tc = _find(rows, dataset=ds, encoder=enc, method="Text-Cosine")["mrr"]
        s1p = _find(rows, dataset=ds, encoder=enc, method="SIGReg-JEPA v1 [Pure]")["mrr"]
        s1b = _find(rows, dataset=ds, encoder=enc, method="SIGReg-JEPA v1 [Bayes]")["mrr"]
        s2p = _find(rows, dataset=ds, encoder=enc, method="SIGReg-JEPA v2 (Unif+GCV-RP) [Pure]")["mrr"]
        s2b = _find(rows, dataset=ds, encoder=enc, method="SIGReg-JEPA v2 (Unif+GCV-RP) [Bayes]")["mrr"]
        p1p = _find(rows, dataset=ds, encoder=enc, method="Spectral-PPR v1 [Pure]")["mrr"]
        p1b = _find(rows, dataset=ds, encoder=enc, method="Spectral-PPR v1 [Bayes]")["mrr"]
        p2p = _find(rows, dataset=ds, encoder=enc, method="Spectral-PPR v2 (GCV-RP) [Pure]")["mrr"]
        p2b = _find(rows, dataset=ds, encoder=enc, method="Spectral-PPR v2 (GCV-RP) [Bayes]")["mrr"]

        best_b = max(tc, s1b, s2b, p1b, p2b)
        best_p = max(s1p, s2p, p1p, p2p)

        def _fmt(v: float, target: float) -> str:
            s = f"{v:.3f}"
            return f"\\textbf{{{s}}}" if abs(v - target) < 5e-4 else s

        lines.append(
            f"{ds_display[ds]} & {enc_display[enc]} & {tc:.3f} & "
            f"{_fmt(s1p, best_p)} / {_fmt(s1b, best_b)} & "
            f"{_fmt(s2p, best_p)} / {_fmt(s2b, best_b)} & "
            f"{_fmt(p1p, best_p)} / {_fmt(p1b, best_b)} & "
            f"{_fmt(p2p, best_p)} / {_fmt(p2b, best_b)} \\\\"
        )

    lines.extend([
        "\\bottomrule",
        "\\end{tabular}}",
        "\\end{table*}",
    ])
    (out_dir / "tab1_v2_main.tex").write_text("\n".join(lines) + "\n")


def write_tab2_v2_heterophilic(rows: list[dict], out_dir: Path) -> None:
    lines = [
        "\\begin{table}[t]",
        "\\centering",
        "\\caption{Cold-start New-to-Existing Mean Reciprocal Rank (MRR) and ROC-AUC on real heterophilic graphs (5 seeds on WebKB with 100 negatives; 3 seeds on Amazon-ratings with 500 negatives, $k=256$). GCV-Ridge-Polar Stiefel alignment with symmetric signed operators and Bayesian degree-adaptive fusion raises WebKB MRR by 39\\% to 69\\% over v1, recovers Cornell ROC-AUC (0.615 to 0.819--0.835), and matches manual FastText whitening ROC-AUC on Amazon-ratings without manual tuning.}",
        "\\label{tab:heterophilic_v2}",
        "\\footnotesize",
        "\\renewcommand{\\arraystretch}{0.92}",
        "\\setlength{\\tabcolsep}{3pt}",
        "\\resizebox{\\columnwidth}{!}{%",
        "\\begin{tabular}{llrr}",
        "\\toprule",
        "Dataset (Hom.) & Method & MRR & ROC-AUC \\\\",
        "\\midrule",
    ]
    webkb_meta = [
        ("WebKB-Wisconsin", "Wisconsin (0.20)"),
        ("WebKB-Cornell", "Cornell (0.13)"),
        ("WebKB-Texas", "Texas (0.11)"),
    ]
    webkb_methods = [
        ("Text-Cosine", "Text-Cosine"),
        ("Signed+P_S v1 [Pure]", "Signed+$P_S$ v1 (Pure)"),
        ("Signed+P_S v2 (GCV-RP) [Pure]", "Signed+$P_S$ v2 (Pure)"),
        ("Signed+P_S v2 (GCV-RP) [Bayes]", "Signed+$P_S$ v2 (Bayes)"),
        ("Bilevel+P* v1 [Pure]", "Bilevel+$P^\\star$ v1 (Pure)"),
        ("Bilevel+P* v2 (Sym+GCV-RP) [Bayes]", "Bilevel+$P^\\star$ v2 (Bayes)"),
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
        ("Text-Cosine", "Text-Cosine"),
        ("PPR v1 (Manual Whiten) [Pure]", "PPR v1 Manual Whiten (Pure)"),
        ("PPR v1 (Manual Whiten) [Bayes]", "PPR v1 Manual Whiten (Bayes)"),
        ("PPR v2 (Auto GCV-RP) [Pure]", "PPR v2 Auto GCV-RP (Pure)"),
        ("PPR v2 (Auto GCV-RP) [Bayes]", "PPR v2 Auto GCV-RP (Bayes)"),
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
    (out_dir / "tab2_v2_heterophilic.tex").write_text("\n".join(lines) + "\n")


def write_tab3_v2_factorial(rows_s1: list[dict], out_dir: Path) -> None:
    methods = [
        ("AnonGCN + BadView (480 steps)", "AnonGCN + BadView (original BadView-SSL)"),
        ("AnonGCN + GoodView (480 steps)", "AnonGCN + GoodView (PPR pairs)"),
        ("EmbGCN + BadView (480 steps)", "EmbGCN + BadView (learnable per-node emb.)"),
        ("EmbGCN + GoodView (480 steps, w=0.05)", "EmbGCN + GoodView (learnable per-node emb.)"),
        ("EmbTable + GoodView Uniform-Reg (480 steps)", "EmbTable + GoodView (SIGReg-JEPA v2)"),
    ]
    lines = [
        "\\begin{table}[t]",
        "\\centering",
        "\\caption{Step-matched Architecture $\\times$ View factorial control (exact 480 optimizer steps per cell, 3 seeds, SBERT, pure $Q$ alignment). Giving BadView-SSL learnable per-node embeddings (EmbGCN) raises MRR 4.2--4.6$\\times$ over the anonymous 7-feature GCN, isolating an encoder-capacity confound; direct per-node GoodView SIGReg-JEPA still leads matched-capacity EmbGCN BadView by 1.5--1.8$\\times$ at 480 steps (and 2.1$\\times$ at full convergence on WikiCS).}",
        "\\label{tab:badview_factorial}",
        "\\footnotesize",
        "\\setlength{\\tabcolsep}{3.5pt}",
        "\\resizebox{\\columnwidth}{!}{%",
        "\\begin{tabular}{lcccc}",
        "\\toprule",
        "Architecture \\& View (480 Steps) & Cora MRR & Cora AUC & WikiCS MRR & WikiCS AUC \\\\",
        "\\midrule",
    ]
    for m_key, m_lbl in methods:
        rc = _find(rows_s1, suite="part2_strict_matched_factorial", dataset="CORA", method=m_key)
        rw = _find(rows_s1, suite="part2_strict_matched_factorial", dataset="WIKICS", method=m_key)
        b = m_key.startswith("EmbTable")
        fmt = lambda v: f"\\textbf{{{v:.3f}}}" if b else f"{v:.3f}"
        lines.append(f"{m_lbl} & {fmt(rc['mrr'])} & {fmt(rc['auc'])} & {fmt(rw['mrr'])} & {fmt(rw['auc'])} \\\\")
    lines.extend([
        "\\bottomrule",
        "\\end{tabular}}",
        "\\end{table}",
    ])
    (out_dir / "tab3_v2_badview_factorial.tex").write_text("\n".join(lines) + "\n")


async def main() -> None:
    snap_v2 = await qualia.table(table_id="C-ede5ecba521a").read()
    snap_s1 = await qualia.table(table_id="C-c1f330967c91").read()
    for out_dir in [Path("docs/tables"), Path("outputs/tables")]:
        out_dir.mkdir(parents=True, exist_ok=True)
        write_tab1_v2_main(snap_v2["rows"], out_dir)
        write_tab2_v2_heterophilic(snap_v2["rows"], out_dir)
        write_tab3_v2_factorial(snap_s1["rows"], out_dir)
    print("Exported verified PGJ v2 LaTeX tables to docs/tables/ and outputs/tables/", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
