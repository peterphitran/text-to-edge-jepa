"""Write the per-degree (Table 8) and degree-matched (Table 9) LaTeX tables from their JSON outputs.

Inputs come from scripts/run_degree_breakdown.py and scripts/run_degree_matched_negatives.py.
"""

from __future__ import annotations

import json
from pathlib import Path

NAMES = {"cora": "Cora", "citeseer": "CiteSeer", "pubmed": "PubMed", "wikics": "WikiCS"}
BUCKETS = ["0", "1", "2-3", "4-7", "8-15", "16+"]
METHODS = [("Text-Cosine", "Text"), ("Map (pure)", "Structure"), ("Map + text (fused)", "Fused")]


def pct(x: float) -> str:
    return f"{100 * x:.1f}\\%" if x < 0.01 else f"{100 * x:.0f}\\%"


def bold_best(vals: list[float]) -> list[str]:
    best = max(vals)
    return [f"\\textbf{{{v:.3f}}}" if v == best else f"{v:.3f}" for v in vals]


def breakdown_table(d: dict) -> str:
    rows = []
    for g, v in d.items():
        total = v["overall"]["n_edges"]
        share = " & ".join(pct(v[b]["n_edges"] / total) for b in BUCKETS)
        rows.append(f"\\multirow{{4}}{{*}}{{{NAMES[g]}}} & \\textit{{share of edges}} & {share} & {total:,} \\\\".replace(",", "{,}"))
        cols = {b: bold_best([v[b][m] for m, _ in METHODS]) for b in BUCKETS + ["overall"]}
        for i, (_, label) in enumerate(METHODS):
            rows.append(f" & {label} & " + " & ".join(cols[b][i] for b in BUCKETS + ["overall"]) + " \\\\")
        rows.append("\\midrule")
    rows[-1] = "\\bottomrule"
    return (
        "\\begin{table*}[t]\n\\centering\n"
        "\\caption{Cold-start MRR by the observed degree $d_u$ of the existing endpoint (SBERT, SIGReg-JEPA, Table~\\ref{tab:main_results} splits and 500 random negatives, 3 seeds pooled). "
        "Structure is the structure-only score and fused is degree-adaptive fusion with $\\tau_0$ chosen on validation. The share row gives each bucket's fraction of test edges, and its Overall cell their number. "
        "Pure structure is near zero at $d_u = 0$ and beats text once $d_u$ reaches about 4 on Cora and CiteSeer, 8 on PubMed and 16 on WikiCS. "
        "With random negatives, fused scoring trails text in the low-degree buckets of every graph; Table~\\ref{tab:degree_matched} traces this to mixing differently weighted candidates.}\n"
        "\\label{tab:degree_breakdown}\n\\footnotesize\n\\setlength{\\tabcolsep}{5pt}\n"
        "\\begin{tabular}{llrrrrrrr}\n\\toprule\n"
        "Dataset & Score & $d_u = 0$ & 1 & 2--3 & 4--7 & 8--15 & 16+ & Overall \\\\\n\\midrule\n"
        + "\n".join(rows)
        + "\n\\end{tabular}\n\\end{table*}\n"
    )


def matched_table(m: dict) -> str:
    rows = []
    for g, v in m.items():
        o = v["overall"]
        cells = [
            f"{o['random|Popularity']:.3f} / {o['matched|Popularity']:.3f}",
            f"{o['random|Text-Cosine']:.3f} / {o['matched|Text-Cosine']:.3f}",
            f"{o['random|Map (pure)']:.3f} / {o['matched|Map (pure)']:.3f}",
            f"{o['random|Map + text (fused)']:.3f} / \\textbf{{{o['matched|Map + text (fused)']:.3f}}}",
        ]
        rows.append(f"{NAMES[g]} & " + " & ".join(cells) + " \\\\")
    return (
        "\\begin{table}[t]\n\\centering\n"
        "\\caption{Random versus degree-matched negatives (MRR, random / matched; SBERT, SIGReg-JEPA, 100 negatives per test edge, so values exceed Table~\\ref{tab:degree_breakdown}). "
        "Matched negatives are 100 per edge, drawn uniformly from a pool of at least 300 observed nodes whose observed degree is closest to $u$'s, excluding true neighbors (Appendix~\\ref{app:details}). "
        "Popularity ranks candidates by observed degree. Matching removes most of the popularity signal; fused scoring stays above text on every graph.}\n"
        "\\label{tab:degree_matched}\n\\footnotesize\n\\setlength{\\tabcolsep}{3pt}\n"
        "\\resizebox{\\columnwidth}{!}{%\n\\begin{tabular}{lrrrr}\n\\toprule\n"
        "Dataset & Popularity & Text & Structure & Fused \\\\\n\\midrule\n"
        + "\n".join(rows)
        + "\n\\bottomrule\n\\end{tabular}}\n\\end{table}\n"
    )


def main() -> None:
    d = json.loads(Path("outputs/degree_breakdown.json").read_text())
    m = json.loads(Path("outputs/degree_matched_negatives.json").read_text())
    Path("paper/tables/tab8_degree_breakdown.tex").write_text(breakdown_table(d))
    Path("paper/tables/tab9_degree_matched.tex").write_text(matched_table(m))
    print("Wrote paper/tables/tab8_degree_breakdown.tex and tab9_degree_matched.tex")


if __name__ == "__main__":
    main()
