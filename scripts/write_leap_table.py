"""Write paper/tables/tab14_leap.tex from outputs/leap_comparison.json."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAMES = {"cora": "Cora", "citeseer": "CiteSeer", "pubmed": "PubMed", "wikics": "WikiCS", "bookhis": "BookHis"}
COLS = ["Text", "LEAP", "LEAP + fixed w", "LEAP + degree gate", "LEAP + degree gate (wide tau0)",
        "PGJ (SIGReg-JEPA)", "PGJ (Spectral-PPR)"]
GATES = {"LEAP + degree gate", "LEAP + degree gate (wide tau0)"}


def mark(paired: dict, col: str) -> str:
    """$^{+}$ / $^{-}$: the gate is above / below LEAP + fixed w and the query bootstrap interval excludes zero."""
    lo, hi = paired[f"{col} - LEAP + fixed w"]["ci95_queries"]
    return "$^{+}$" if lo > 0 else "$^{-}$" if hi < 0 else ""


def cells(block: dict) -> list[str]:
    mrr = block["mrr"]
    best = max(mrr[c]["mean"] for c in COLS)
    out = []
    for c in COLS:
        v = f"{mrr[c]['mean']:.3f}"
        if mrr[c]["mean"] == best:
            v = f"\\textbf{{{v}}}"
        if c in GATES:
            v += mark(block["paired"], c)
        out.append(v)
    return out


def main() -> None:
    s = json.loads((ROOT / "outputs/leap_comparison.json").read_text())
    rows = [f"{name} & " + " & ".join(cells(s[ds]["random"]) + cells(s[ds]["matched"])) + " \\\\" for ds, name in NAMES.items()]
    head = "Text & LEAP & + constant $w$ & + gate & + gate$_{\\text{wide}}$ & SIGReg & Spectral"
    tex = (
        "\\begin{table*}[t]\n\\centering\n"
        "\\caption{\\method versus LEAP \\citep{samy2025leap} on identical strict splits and candidate sets (SBERT, MRR, 3 seeds, up to "
        "3{,}000 test edges per seed). LEAP is trained only on $E_{\\mathrm{obs}}$; anchor count, dropout, learning rate, training length "
        "(up to 10{,}000 epochs, checked every 25) and whether test nodes see all of $E_{\\mathrm{obs}}$ are chosen on validation. "
        "``+ constant $w$'' and ``+ gate'' fuse LEAP's score with text cosine, calibrated like \\method's scores, at one weight chosen on "
        "validation or through \\method's degree gate with $\\tau_0$ from the usual grid (0.1 to 20); ``gate$_{\\text{wide}}$'' extends "
        "that grid to 500. The last two columns are \\method's fused scores. Spectral-PPR is recomputed in each experiment, and its CiteSeer scores vary between runs by up to 0.005 MRR (here 0.482 random, against 0.483 in Table~\\ref{tab:gate_ablation}). $^{+}$/$^{-}$: the gate is above/below LEAP + constant $w$ and "
        "the 95\\% bootstrap interval that resamples whole queries excludes zero. On PubMed, WikiCS and BookHis LEAP's selected epoch is "
        "within 1{,}000 of the cap on most seeds.}\n"
        "\\label{tab:leap}\n\\footnotesize\n\\setlength{\\tabcolsep}{3pt}\n\\resizebox{\\textwidth}{!}{%\n"
        "\\begin{tabular}{lrrrrrrrrrrrrrr}\n\\toprule\n"
        " & \\multicolumn{7}{c}{500 random negatives} & \\multicolumn{7}{c}{100 degree-matched negatives} \\\\\n"
        "\\cmidrule(lr){2-8}\\cmidrule(lr){9-15}\n"
        f"Dataset & {head} & {head} \\\\\n\\midrule\n"
        + "\n".join(rows)
        + "\n\\bottomrule\n\\end{tabular}}\n\\end{table*}\n"
    )
    (ROOT / "paper/tables/tab14_leap.tex").write_text(tex)
    print(tex)


if __name__ == "__main__":
    main()
