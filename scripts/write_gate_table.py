"""Write paper/tables/tab10_gate_ablation.tex from outputs/gate_ablation.json."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAMES = {"cora": "Cora", "citeseer": "CiteSeer", "pubmed": "PubMed", "wikics": "WikiCS", "bookhis": "BookHis"}
COLS = ["Text", "Fixed w", "Fixed w + degree prior", "Degree gate", "Degree gate + degree prior"]


def main() -> None:
    s = json.loads((ROOT / "outputs/gate_ablation.json").read_text())
    rows = []
    for ds, name in NAMES.items():
        for i, enc in enumerate(["SIGReg-JEPA", "Spectral-PPR"]):
            cells = []
            for neg in ["random", "matched"]:
                m = {c: s[ds][enc][neg]["mrr"][c]["mean"] for c in COLS}
                best = max(round(v, 3) for v in m.values())
                cells += [f"\\textbf{{{m[c]:.3f}}}" if round(m[c], 3) == best else f"{m[c]:.3f}" for c in COLS]
            deg = f"{s[ds][enc]['random']['mrr']['Degree only']['mean']:.3f} / {s[ds][enc]['matched']['mrr']['Degree only']['mean']:.3f}"
            rows.append(f"{name if i == 0 else ''} & {enc} & " + " & ".join(cells) + f" & {deg if i == 0 else ''} \\\\")
        rows.append("\\midrule")
    rows = rows[:-1]
    header = " & ".join(["Text", "Constant $w$", "+ prior", "Gate", "+ prior"])
    tex = (
        "\\begin{table*}[t]\n\\centering\n"
        "\\caption{Is the degree gate needed? MRR with the component scores, calibration, validation edges and candidate sets held fixed "
        "(SBERT, 3 seeds, up to 3{,}000 test edges per seed; 500 random or 100 degree-matched negatives). Only the rule that combines the calibrated "
        "structure and text scores changes. Constant $w$ uses one weight for every candidate, chosen on validation; the gate is \\method's "
        "$w = d_u/(d_u+\\tau_0)$; ``+ prior'' adds $\\beta \\log(1+d_u)$, an explicit popularity term, with $\\beta$ chosen on validation. "
        "The last column ranks by degree alone (random / matched). The gate beats a constant weight on all 20 graph, encoder and negative-set "
        "combinations (95\\% paired bootstrap intervals exclude zero). By the same test (differences whose interval includes zero are inconclusive), a constant weight with a popularity prior beats the gate in 2 of 20, both "
        "Spectral-PPR on dense WikiCS and BookHis with random negatives; with the same prior added to both rules, the gate beats the constant weight in 18 of 20 and is inconclusive in 2.}\n"
        "\\label{tab:gate_ablation}\n\\footnotesize\n\\setlength{\\tabcolsep}{3.5pt}\n\\resizebox{\\textwidth}{!}{%\n"
        "\\begin{tabular}{llrrrrrrrrrrc}\n\\toprule\n"
        " & & \\multicolumn{5}{c}{500 random negatives} & \\multicolumn{5}{c}{100 degree-matched negatives} & Degree only \\\\\n"
        "\\cmidrule(lr){3-7}\\cmidrule(lr){8-12}\n"
        f"Dataset & Structure & {header} & {header} & (random / matched) \\\\\n\\midrule\n"
        + "\n".join(rows)
        + "\n\\bottomrule\n\\end{tabular}}\n\\end{table*}\n"
    )
    (ROOT / "paper/tables/tab10_gate_ablation.tex").write_text(tex)
    print(tex)


if __name__ == "__main__":
    main()
