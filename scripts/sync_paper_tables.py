"""Generate zero-overflow native booktabs LaTeX tables under outputs/tables/ from verified JSON outputs."""

from __future__ import annotations

import json
from pathlib import Path


def _fmt_pm(entry: dict, bold: bool = False) -> str:
    m, sd = entry["mean"], entry["std"]
    return f"\\textbf{{{m:.3f}}} $\\pm$ {sd:.3f}" if bold else f"{m:.3f} $\\pm$ {sd:.3f}"


def write_table1_main(out_dir: Path) -> None:
    final_p = Path("outputs/final_benchmarks.json")
    raw = json.loads(final_p.read_text())
    main = raw["main"]
    fused_key = "bayes_no"
    fused_label = "Bayes"

    enc_display = {
        "roberta": "RoBERTa",
        "sbert": "SBERT",
        "llmicl_primary": "LLM2Vec",
        "llmgpt_text-embedding-3-large": "OpenAI emb-3",
        "platonic_wiki_bert_l": "Platonic-Wiki-BERT",
    }
    ds_display = {
        "cora": "Cora",
        "citeseer": "CiteSeer",
        "wikics": "WikiCS",
        "pubmed": "PubMed",
        "bookhis": "BookHis",
    }

    rows = [
        ("wikics", "llmicl_primary"),
        ("wikics", "llmgpt_text-embedding-3-large"),
        ("wikics", "roberta"),
        ("wikics", "sbert"),
        ("wikics", "platonic_wiki_bert_l"),
        ("cora", "llmgpt_text-embedding-3-large"),
        ("cora", "roberta"),
        ("cora", "sbert"),
        ("cora", "platonic_wiki_bert_l"),
        ("citeseer", "llmgpt_text-embedding-3-large"),
        ("citeseer", "roberta"),
        ("citeseer", "sbert"),
        ("citeseer", "llmicl_primary"),
        ("pubmed", "llmicl_primary"),
        ("pubmed", "roberta"),
        ("pubmed", "sbert"),
        ("bookhis", "roberta"),
        ("bookhis", "sbert"),
    ]

    lines = [
        "\\begin{table*}[t]",
        "\\centering",
        "\\caption{Cold-start New-to-Existing link prediction Mean Reciprocal Rank (3 seeds, 500 strict negatives per edge, $k=128$). Good-view structural JEPAs (SIGReg-JEPA and Spectral-PPR) aligned with a single orthogonal map $Q$ outperform bad-view node-corruption SSL by 2.3--12.6$\\times$ and outperform both raw text cosine similarity and supervised negative-sampled MLPs on every benchmark.}",
        "\\label{tab:main_results}",
        "\\footnotesize",
        "\\renewcommand{\\arraystretch}{0.92}",
        "\\setlength{\\tabcolsep}{4.5pt}",
        "\\resizebox{\\textwidth}{!}{%",
        "\\begin{tabular}{llrrrrrr}",
        "\\toprule",
        f"Dataset & Text Encoder & Text-Cosine & Sup-MLP & BadView-SSL & SIGReg (Pure) & SIGReg ({fused_label}) & Spectral-PPR (Pure / {fused_label}) \\\\",
        "\\midrule",
    ]

    prev_ds = None
    for ds, enc in rows:
        if ds not in main or enc not in main[ds]:
            continue
        if prev_ds is not None and ds != prev_ds:
            lines.append("\\midrule")
        prev_ds = ds

        r = main[ds][enc]
        vals = {
            "tc": r["Text-Cosine"]["new_old"]["mrr"]["mean"],
            "mlp": r["Sup-MLP-Link"]["new_old"]["mrr"]["mean"],
            "bad": r["BadView-SSL"]["pure_no"]["mrr"]["mean"],
            "sig_p": r["SIGReg-JEPA"]["pure_no"]["mrr"]["mean"],
            "sig_f": r["SIGReg-JEPA"][fused_key]["mrr"]["mean"],
            "ppr_p": r["Spectral-PPR"]["pure_no"]["mrr"]["mean"],
            "ppr_f": r["Spectral-PPR"][fused_key]["mrr"]["mean"],
        }
        best = max(vals.values())

        def _b(v: float) -> str:
            s = f"{v:.3f}"
            return f"\\textbf{{{s}}}" if abs(v - best) < 5e-4 else s

        lines.append(
            f"{ds_display[ds]} & {enc_display[enc]} & {_b(vals['tc'])} & {_b(vals['mlp'])} & "
            f"{_b(vals['bad'])} & {_b(vals['sig_p'])} & {_b(vals['sig_f'])} & "
            f"{_b(vals['ppr_p'])} / {_b(vals['ppr_f'])} \\\\"
        )

    lines.extend([
        "\\bottomrule",
        "\\end{tabular}}",
        "\\end{table*}",
    ])
    (out_dir / "tab1_main.tex").write_text("\n".join(lines) + "\n")


def write_table2_heterophilic(out_dir: Path) -> None:
    final_p = Path("outputs/final_benchmarks.json")
    het = json.loads(final_p.read_text()).get("heterophilic", {})
    if not het:
        return

    method_display = {
        "Text-Cosine": "Text-Cosine",
        "Identity-JEPA": "Identity-JEPA",
        "Signed+P_S": "Signed + $P_S$",
        "Neural-Bilevel+P*": "Bilevel + $P^\\star$",
        "Text-Whitened": "Text-Whitened",
        "Platonic-PPR-Pure": "PPR (Pure)",
        "Platonic-PPR-Bayes": "PPR (Bayes)",
    }

    lines = [
        "\\begin{table}[t]",
        "\\centering",
        "\\caption{Cold-start New-to-Existing Mean Reciprocal Rank (MRR) and ROC-AUC on real heterophilic graphs (5 seeds on WebKB; 3 seeds on Amazon-ratings, $k=256$). The Theorem~\\ref{thm:heterophily} signed link operator $P_S$ improves over both text cosine and identity-predictor JEPA.}",
        "\\label{tab:heterophilic}",
        "\\footnotesize",
        "\\renewcommand{\\arraystretch}{0.92}",
        "\\setlength{\\tabcolsep}{3pt}",
        "\\resizebox{\\columnwidth}{!}{%",
        "\\begin{tabular}{llrr}",
        "\\toprule",
        "Dataset (Hom.) & Method & MRR & ROC-AUC \\\\",
        "\\midrule",
    ]
    for name in ["Wisconsin", "Cornell", "Texas"]:
        if name not in het:
            continue
        hom = het[name]["homophily"]
        res = het[name]["results"]
        best_mrr = max(res[m]["mrr"]["mean"] for m in res)
        best_auc = max(res[m]["auc"]["mean"] for m in res)
        for i, m in enumerate(["Text-Cosine", "Identity-JEPA", "Signed+P_S", "Neural-Bilevel+P*"]):
            if m not in res:
                continue
            ds_col = f"{name} ({hom:.2f})" if i == 0 else ""
            bm = abs(res[m]["mrr"]["mean"] - best_mrr) < 5e-4
            ba = abs(res[m]["auc"]["mean"] - best_auc) < 5e-4
            lines.append(f"{ds_col} & {method_display[m]} & {_fmt_pm(res[m]['mrr'], bm)} & {_fmt_pm(res[m]['auc'], ba)} \\\\")
        lines.append("\\midrule")

    if "Amazon-ratings" in het:
        hom = het["Amazon-ratings"]["homophily"]
        res = het["Amazon-ratings"]["results"]
        best_mrr = max(res[m]["mrr"]["mean"] for m in res)
        best_auc = max(res[m]["auc"]["mean"] for m in res)
        for i, m in enumerate(["Text-Cosine", "Text-Whitened", "Platonic-PPR-Pure", "Platonic-PPR-Bayes"]):
            ds_col = f"Amazon ({hom:.2f})" if i == 0 else ""
            bm = abs(res[m]["mrr"]["mean"] - best_mrr) < 5e-4
            ba = abs(res[m]["auc"]["mean"] - best_auc) < 5e-4
            lines.append(f"{ds_col} & {method_display[m]} & {_fmt_pm(res[m]['mrr'], bm)} & {_fmt_pm(res[m]['auc'], ba)} \\\\")

    lines.extend([
        "\\bottomrule",
        "\\end{tabular}}",
        "\\end{table}",
    ])
    (out_dir / "tab2_heterophilic.tex").write_text("\n".join(lines) + "\n")


def write_table3_cross_graph(out_dir: Path) -> None:
    p2 = json.loads(Path("outputs/pillar2_hard_regimes.json").read_text())["exp_2c_cross_graph"]
    ds_name = {"cora": "Cora", "citeseer": "CiteSeer", "wikics": "WikiCS"}

    lines = [
        "\\begin{table}[t]",
        "\\centering",
        "\\caption{Zero-shot cross-graph Platonic hub transfer (3 seeds, $k=64$). Fitting one orthogonal projection $Q_{\\mathrm{src}}$ purely on Source Graph A preserves 75.4\\% to 98.7\\% of in-domain Mean Reciprocal Rank on New-to-New cold-start links in disjoint Target Graph B.}",
        "\\label{tab:cross_graph}",
        "\\footnotesize",
        "\\setlength{\\tabcolsep}{3.5pt}",
        "\\resizebox{\\columnwidth}{!}{%",
        "\\begin{tabular}{llrrr}",
        "\\toprule",
        "Source to Target & Encoder & $Q_{\\mathrm{tgt}}$ & $Q_{\\mathrm{src}}$ & Retention \\\\",
        "\\midrule",
    ]
    for key, vals in p2.items():
        pair_str, enc_raw = key.split(" (")
        enc = enc_raw.rstrip(")")
        enc_lbl = "SBERT" if enc == "sbert" else "OpenAI emb-3"
        src, tgt = pair_str.split("->")
        m_tgt = vals["InDomain (Q_tgt)"]["mrr"]
        m_src = vals["ZeroShot-Transfer (Q_src)"]["mrr"]
        ret = 100.0 * m_src / max(m_tgt, 1e-12)
        lines.append(
            f"{ds_name[src]} to {ds_name[tgt]} & {enc_lbl} & {m_tgt:.3f} & {m_src:.3f} & {ret:.1f}\\% \\\\"
        )
    lines.extend([
        "\\bottomrule",
        "\\end{tabular}}",
        "\\end{table}",
    ])
    (out_dir / "tab3_cross_graph.tex").write_text("\n".join(lines) + "\n")


def main() -> None:
    out_dir = Path("outputs/tables")
    out_dir.mkdir(parents=True, exist_ok=True)
    write_table1_main(out_dir)
    write_table2_heterophilic(out_dir)
    write_table3_cross_graph(out_dir)
    print(f"Synced zero-overflow LaTeX tables in {out_dir}")


if __name__ == "__main__":
    main()
