"""Write paper/tables/tab12_deal.tex from outputs/deal_comparison.json."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAMES = {"cora": "Cora", "citeseer": "CiteSeer", "pubmed": "PubMed", "wikics": "WikiCS", "bookhis": "BookHis"}
COLS = ["Text", "DEAL", "DEAL cross + fixed w", "DEAL cross + degree gate", "PGJ (SIGReg-JEPA)", "PGJ (Spectral-PPR)"]


def main() -> None:
    s = json.loads((ROOT / "outputs/deal_comparison.json").read_text())
    rows = []
    for ds, name in NAMES.items():
        cells = []
        for neg in ["random", "matched"]:
            m = {c: s[ds][neg]["mrr"][c]["mean"] for c in COLS}
            best = max(round(v, 3) for v in m.values())
            cells += [f"\\textbf{{{m[c]:.3f}}}" if round(m[c], 3) == best else f"{m[c]:.3f}" for c in COLS]
        rows.append(f"{name} & " + " & ".join(cells) + " \\\\")
    header = "Text & DEAL & + constant $w$ & + gate & SIGReg & Spectral"
    tex = (
        "\\begin{table*}[t]\n\\centering\n"
        "\\caption{\\method versus DEAL \\citep{hao2020deal} on identical strict splits and candidate sets (SBERT, MRR, 3 seeds, "
        "up to 3{,}000 test edges per seed). DEAL is trained only on $E_{\\mathrm{obs}}$; its learning rate, training length (100 to 800 epochs) "
        "and mixing weight between its structure and attribute embeddings are chosen on validation. ``+ constant $w$'' and ``+ gate'' fuse DEAL's "
        "cross score with text cosine, calibrated like \\method's scores, at one weight chosen on validation or through \\method's degree gate. The last two columns are \\method's "
        "fused scores. DEAL's selected training length was the longest in the grid on most splits, so its numbers may understate it. Spectral-PPR is recomputed in each experiment, and its CiteSeer scores vary between runs by up to 0.005 MRR (here 0.478 random and 0.665 matched, against 0.483 and 0.667 in Table~\\ref{tab:gate_ablation}).}\n"
        "\\label{tab:deal}\n\\footnotesize\n\\setlength{\\tabcolsep}{3.5pt}\n"
        "\\begin{tabular}{lrrrrrrrrrrrr}\n\\toprule\n"
        " & \\multicolumn{6}{c}{500 random negatives} & \\multicolumn{6}{c}{100 degree-matched negatives} \\\\\n"
        "\\cmidrule(lr){2-7}\\cmidrule(lr){8-13}\n"
        f"Dataset & {header} & {header} \\\\\n\\midrule\n"
        + "\n".join(rows)
        + "\n\\bottomrule\n\\end{tabular}\n\\end{table*}\n"
    )
    (ROOT / "paper/tables/tab12_deal.tex").write_text(tex)
    print(tex)


if __name__ == "__main__":
    main()
