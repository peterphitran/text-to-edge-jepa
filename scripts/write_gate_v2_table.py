"""Write paper/tables/tab13_gate_candidates.tex from outputs/gate_ablation_v2.json."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAMES = {"cora": "Cora", "citeseer": "CiteSeer", "pubmed": "PubMed", "wikics": "WikiCS", "bookhis": "BookHis"}
SETS = ["random", "matched", "exact", "full"]


def diff(p: dict) -> str:
    lo, hi = p["ci95_query"]
    star = "$^{*}$" if lo > 0 or hi < 0 else ""
    return f"{p['mean']:+.3f}".replace("-", "$-$") + star


def main() -> None:
    s = json.loads((ROOT / "outputs/gate_ablation_v2.json").read_text())
    rows = []
    for ds, name in NAMES.items():
        for i, enc in enumerate(["SIGReg-JEPA", "Spectral-PPR"]):
            e = s[ds][enc]
            full = [f"{e['full']['mrr'][m]['mean']:.3f}" for m in ["Text", "Fixed w", "Degree gate"]]
            vs_fixed = [diff(e[c]["paired"]["Degree gate - Fixed w"]) for c in SETS]
            vs_lr = diff(e["full"]["paired"]["Degree gate - Per-degree logistic"])
            vs_prior = diff(e["full"]["paired"]["Degree gate - Fixed w + degree prior"])
            cov = f"{100 * s[ds]['exact_coverage']:.0f}\\%" if i == 0 else ""
            rows.append(f"{name if i == 0 else ''} & {enc} & " + " & ".join(full) + " & " + " & ".join(vs_fixed)
                        + f" & {vs_prior} & {vs_lr} & {cov} \\\\")
        rows.append("\\midrule")
    rows = rows[:-1]
    tex = (
        "\\begin{table*}[t]\n\\centering\n"
        "\\caption{Where the gate's gain comes from (SBERT, 3 seeds, the scores and validation choices of Table~\\ref{tab:gate_ablation}). "
        "Left: MRR when each new node ranks all observed nodes, filtering its other true neighbors. Right: gate minus another fusion rule. "
        "Candidate sets: 500 random negatives, 100 degree-matched negatives, 100 negatives with exactly the degree of the positive's existing "
        "endpoint (edges where 100 exist; coverage in the last column), and the full ranking. Per-degree logistic fits a separate logistic "
        "regression on the two scores in each of six degree buckets on validation. $^{*}$: the 95\\% bootstrap interval that resamples whole "
        "queries (new nodes) excludes zero. The gate beats a constant weight in all 30 random, matched and full-ranking cases, but with exact-degree "
        "candidates, where every candidate gets the same weight, it ties in 7 of 10. Most of its gain is in ranking existing nodes of different "
        "degrees against each other.}\n"
        "\\label{tab:gate_candidates}\n\\footnotesize\n\\setlength{\\tabcolsep}{3.5pt}\n\\resizebox{\\textwidth}{!}{%\n"
        "\\begin{tabular}{llrrrrrrrrrc}\n\\toprule\n"
        " & & \\multicolumn{3}{c}{Full-ranking MRR} & \\multicolumn{4}{c}{Gate $-$ constant $w$} & \\multicolumn{2}{c}{Gate $-$ (full ranking)} & Exact-degree \\\\\n"
        "\\cmidrule(lr){3-5}\\cmidrule(lr){6-9}\\cmidrule(lr){10-11}\n"
        "Dataset & Structure & Text & Constant $w$ & Gate & Random & Matched & Exact & Full & Constant $w$ + prior & Per-degree logistic & coverage \\\\\n\\midrule\n"
        + "\n".join(rows)
        + "\n\\bottomrule\n\\end{tabular}}\n\\end{table*}\n"
    )
    (ROOT / "paper/tables/tab13_gate_candidates.tex").write_text(tex)
    print(tex)


if __name__ == "__main__":
    main()
