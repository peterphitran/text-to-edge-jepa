"""Write paper/tables/tab7_cost.tex from outputs/cost_comparison_seeds.json and outputs/baseline_cost_seeds.json
(3 splits per graph; on arXiv, PGJ and the two-tower were timed in the baseline runs)."""

import json
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
GRAPHS = [("cora/sbert", "Cora", 2708), ("citeseer/sbert", "CiteSeer", 3186), ("pubmed/sbert", "PubMed", 19717),
          ("wikics/sbert", "WikiCS", 11701), ("bookhis/sbert", "BookHis", 41551), ("arxiv/sbert", "arXiv", 169343)]



def half_up(x: float, dec: int) -> float:
    """Round half away from zero, as the text quotes these times."""
    return float(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_UP))

def params(n: int) -> str:
    return f"{n / 1e6:.2f}M" if n >= 1e6 else f"{round(n / 1e3)}K"


def main() -> None:
    d = json.loads((ROOT / "outputs/cost_comparison_seeds.json").read_text())
    b = json.loads((ROOT / "outputs/baseline_cost_seeds.json").read_text())
    d["arxiv/sbert"] = [r["pgj_tower"] for r in b["arxiv"]]
    baseline_fields = {"deal_best_seconds", "deal_grid_seconds", "leap_best_seconds", "leap_trained_epochs"}

    def runs(key: str, field: str) -> list[dict]:
        # each method's 3 splits are summarized on their own, so the two files need not be paired by seed
        return b[key.split("/")[0]] if field in baseline_fields else d[key]

    def cell(key: str, field: str) -> str:
        x = np.array([r[field] for r in runs(key, field)])
        # Keep about three significant figures: whole seconds from 100 s up
        dec = 0 if x.mean() >= 100 else 1
        sd_dec = dec if half_up(x.std(), dec) > 0 else 1
        return f"{half_up(x.mean(), dec):,.{dec}f} $\\pm$ {half_up(x.std(), sd_dec):,.{sd_dec}f}".replace(",", "{,}")

    def row(label: str, field: str) -> str:
        return label + " & " + " & ".join(cell(k, field) for k, _, _ in GRAPHS) + " \\\\"

    def epochs(k: str) -> str:
        e = [r["leap_trained_epochs"] for r in runs(k, "leap_trained_epochs")]
        return f"{min(e):,}--{max(e):,}".replace(",", "{,}") if min(e) != max(e) else f"{e[0]:,}".replace(",", "{,}")

    nodes = " & ".join(f"{n:,}".replace(",", "{,}") for _, _, n in GRAPHS)
    edges = " & ".join(f"{int(np.mean([r['obs_edges'] for r in d[k]])):,}".replace(",", "{,}") for k, _, _ in GRAPHS)
    tex = (
        "\\begin{table*}[t]\n\\centering\n"
        "\\caption{Training cost with SBERT text (wall-clock seconds on one NVIDIA L4 GPU after warm-up, mean $\\pm$ std over 3 splits). "
        "\\method times include structural encoding, GCV-Ridge-Polar alignment and choosing $\\tau_0$ on validation. Two-tower times include "
        "the validation checks used for early stopping but not the choice of fusion weight. ``Best setting'' trains only the setting the search "
        "selected; the search trains all 8. DEAL and LEAP retrain the setting their comparisons chose on validation (Tables~\\ref{tab:deal} "
        "and~\\ref{tab:leap}); DEAL trains a fixed number of epochs and its search covers 8 settings. LEAP stops 1{,}000 epochs after its best "
        "validation checkpoint (at most 10{,}000); we time only its chosen setting, and its search covers 12. "
        "arXiv uses the 2017 cutoff of the chronological split (Table~\\ref{tab:chrono3}). SIGReg-JEPA trains longer on PubMed and BookHis, as in Table~\\ref{tab:main_results}. "
        "Parameters count learned weights; Spectral-PPR has none. Observed-edge counts vary slightly across splits; we show the mean.}\n"
        "\\label{tab:cost}\n\\footnotesize\n\\setlength{\\tabcolsep}{4pt}\n"
        "\\begin{tabular}{l" + "r" * len(GRAPHS) + "}\n\\toprule\n"
        " & " + " & ".join(name for _, name, _ in GRAPHS) + " \\\\\n\\midrule\n"
        f"Nodes & {nodes} \\\\\nObserved edges & {edges} \\\\\n\\midrule\n"
        + "\n".join([
            row("Spectral-PPR", "spectral_seconds"),
            row("SIGReg-JEPA", "sigreg_seconds"),
            row("Two-tower (best setting)", "tower_best_seconds"),
            row("Two-tower (8-setting search)", "tower_grid_seconds"),
            row("DEAL (best setting)", "deal_best_seconds"),
            row("DEAL (8-setting search)", "deal_grid_seconds"),
            row("LEAP (best setting)", "leap_best_seconds"),
            "\\quad LEAP epochs trained & " + " & ".join(epochs(k) for k, _, _ in GRAPHS) + " \\\\",
        ])
        + "\n\\midrule\n"
        + "Params, SIGReg-JEPA & " + " & ".join(params(d[k][0]["sigreg_params"]) for k, _, _ in GRAPHS) + " \\\\\n"
        + "Params, two-tower & " + " & ".join(params(d[k][0]["tower_params"]) for k, _, _ in GRAPHS) + " \\\\\n"
        + "\\bottomrule\n\\end{tabular}\n\\end{table*}\n"
    )
    (ROOT / "paper/tables/tab7_cost.tex").write_text(tex)
    print(tex)


if __name__ == "__main__":
    main()
