"""Write paper/tables/tab6_two_tower.tex from outputs/two_tower_baseline.json (fused Spectral-PPR from Table 1)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROWS = [
    ("cora/sbert", "Cora", "SBERT"),
    ("citeseer/sbert", "CiteSeer", "SBERT"),
    ("citeseer/llmgpt_text-embedding-3-large", "CiteSeer", "OpenAI emb-3"),
    ("pubmed/sbert", "PubMed", "SBERT"),
    ("wikics/sbert", "WikiCS", "SBERT"),
    ("wikics/llmicl_primary", "WikiCS", "LLM2Vec"),
    ("bookhis/sbert", "BookHis", "SBERT"),
]
SPECTRAL_FUSED_TABLE1 = {"cora/sbert": 0.402, "citeseer/sbert": 0.483, "citeseer/llmgpt_text-embedding-3-large": 0.512,
                         "pubmed/sbert": 0.477, "wikics/sbert": 0.466, "wikics/llmicl_primary": 0.564, "bookhis/sbert": 0.450}
TT, TT_FIX, TT_DEG = "Two-Tower (tuned) [Pure]", "Two-Tower (tuned) + Text [Fused]", "Two-Tower (tuned) + Text [Degree-adaptive]"
SIG, SIG_FUSED = "SIGReg-JEPA v2 [Pure]", "SIGReg-JEPA v2 [Bayes]"


def main() -> None:
    d = json.loads((ROOT / "outputs/two_tower_baseline.json").read_text())
    lines = []
    for key, ds, enc in ROWS:
        r = d[key]
        mrr = lambda m: r[m]["mrr"]["mean"]  # noqa: E731
        fused = {"tt": mrr(TT_DEG), "sig": mrr(SIG_FUSED), "spec": SPECTRAL_FUSED_TABLE1[key]}
        best = max(round(v, 3) for v in fused.values())
        b = lambda v: f"\\textbf{{{v:.3f}}}" if round(v, 3) == best else f"{v:.3f}"  # noqa: E731
        extra = lambda m: f" \\scriptsize({r[m]['hits10']['mean']:.3f} / {r[m]['auc']['mean']:.3f})"  # noqa: E731
        lines.append(
            f"{ds} & {enc} & {mrr('Text-Cosine'):.3f} & {mrr(TT):.3f} & {mrr(TT_FIX):.3f} & {b(fused['tt'])}{extra(TT_DEG)} & "
            f"{mrr(SIG):.3f} & {b(fused['sig'])}{extra(SIG_FUSED)} & {b(fused['spec'])} \\\\"
        )
    tex = (
        "\\begin{table}[t]\n\\centering\n"
        "\\caption{Tuned two-tower text baseline on the Table~\\ref{tab:main_results} splits (MRR, 3 seeds, 500 negatives; Hits@10 / ROC-AUC in "
        "parentheses). One MLP tower over frozen text embeddings is trained on $E_{\\mathrm{obs}}$ with InfoNCE or BCE; loss, width, learning "
        "rate and stopping epoch are chosen per seed on validation cold-start MRR. ``Constant $w$'' fuses its calibrated score with text cosine at "
        "one weight chosen on validation; ``degree'' uses \\method's rule $w = d/(d+\\tau_0)$ with $\\tau_0$ chosen on validation from the same "
        "grid. All columns except the last are rerun together in one script. With the same degree-adaptive fusion, the supervised tower comes "
        "within 0.014 MRR of fused SIGReg-JEPA on Cora and CiteSeer and beats it on PubMed, WikiCS and BookHis. "
        "$^{\\ast}$Fused Spectral-PPR copied from Table~\\ref{tab:main_results}.}\n"
        "\\label{tab:two_tower}\n\\footnotesize\n\\setlength{\\tabcolsep}{3pt}\n\\resizebox{\\columnwidth}{!}{%\n"
        "\\begin{tabular}{llrrrrrrr}\n\\toprule\n"
        " & & & \\multicolumn{3}{c}{Two-tower} & \\multicolumn{2}{c}{SIGReg-JEPA} & Spectral-PPR \\\\\n"
        "\\cmidrule(lr){4-6}\\cmidrule(lr){7-8}\n"
        "Dataset & Encoder & Text cos. & Alone & Fused (constant $w$) & Fused (degree) & Structure & Fused & Fused$^{\\ast}$ \\\\\n\\midrule\n"
        + "\n".join(lines)
        + "\n\\bottomrule\n\\end{tabular}}\n\\end{table}\n"
    )
    (ROOT / "paper/tables/tab6_two_tower.tex").write_text(tex)
    print(tex)


if __name__ == "__main__":
    main()
