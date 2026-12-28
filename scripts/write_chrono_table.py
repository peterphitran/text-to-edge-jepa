"""Write paper/tables/tab15_chrono_arxiv.tex from outputs/chrono_arxiv.json."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETS = ["random", "matched", "exact", "full"]
DASH = "--"


def n(x: int) -> str:
    return f"{x:,}".replace(",", "{,}")


STDS: list[float] = []


def fmt(block: dict, method: str) -> float:
    m = block["mrr"][method]
    STDS.append(m["std"])
    return m["mean"]


def main() -> None:
    s = json.loads((ROOT / "outputs/chrono_arxiv.json").read_text())
    g = s["gate_wide"]
    rows: list[tuple[str, list[str]]] = []

    def gate_row(label: str, enc: str, method: str) -> None:
        rows.append((label, [fmt(g[enc][c], method) for c in SETS]))

    gate_row("Text cosine", "SIGReg-JEPA", "Text")
    gate_row("Text + degree prior", "SIGReg-JEPA", "Text + degree prior")
    rows.append(("\\midrule", []))
    for enc, short in [("SIGReg-JEPA", "SIGReg"), ("Spectral-PPR", "Spectral")]:
        gate_row(f"{short} + constant $w$", enc, "Fixed w")
        gate_row(f"{short} + gate", enc, "Degree gate")
        gate_row(f"{short} + constant $w$ + prior", enc, "Fixed w + degree prior")
        gate_row(f"{short} + gate + prior", enc, "Degree gate + degree prior")
    rows.append(("\\midrule", []))
    tower = s["tower"]
    for label, key in [("Two-tower", "Two-Tower (tuned) [Pure]"), ("Two-tower + constant $w$", "Two-Tower (tuned) + Text [Fused]"),
                       ("Two-tower + gate", "Two-Tower (tuned) + Text [Degree-adaptive]")]:
        m = tower[key]["mrr"]
        STDS.append(m["std"])
        rows.append((label, [m["mean"], DASH, DASH, DASH]))
    for name, key, methods in [
        ("DEAL", "deal", [("", "DEAL"), (" + constant $w$", "DEAL cross + fixed w"), (" + gate", "DEAL cross + degree gate")]),
        ("LEAP", "leap", [("", "LEAP"), (" + constant $w$", "LEAP + fixed w"), (" + gate$_{\\text{wide}}$", "LEAP + degree gate (wide tau0)")]),
    ]:
        for suffix, m in methods:
            rows.append((name + suffix, [fmt(s[key]["random"], m), fmt(s[key]["matched"], m), DASH, DASH]))

    best = [max(v[i] for _, v in rows if v and not isinstance(v[i], str)) for i in range(len(SETS))]

    def cell(v, i: int) -> str:
        if isinstance(v, str):
            return v
        return f"\\textbf{{{v:.3f}}}" if v == best[i] else f"{v:.3f}"

    body = "\n".join(label if not vals else f"{label} & " + " & ".join(cell(v, i) for i, v in enumerate(vals)) + " \\\\"
                     for label, vals in rows)
    sp = s["split"]
    tex = (
        "\\begin{table}[t]\n\\centering\n"
        "\\caption{Chronological cold start on ogbn-arxiv (SBERT, MRR, 3 seeds, 3{,}000 test edges per seed). Papers up to 2017 are observed "
        f"({n(sp['obs_nodes'])} nodes, {n(sp['obs_edges'])} edges), 2018 papers are validation nodes and papers from 2019 on are test nodes "
        f"({n(sp['test_nodes'])}); each test paper is scored only against the 2017 graph. "
        "Candidates: 500 random negatives, 100 degree-matched, 100 of exactly the positive's degree (53\\% of test edges), or all observed "
        "papers. ``Prior'' adds a popularity score $\\beta \\log(1+d_u)$ with $\\beta$ chosen on validation. \\method's gate uses $\\tau_0 \\in [0.1, 500]$ "
        "(selected: 50 on every seed); DEAL's gate and the two-tower's use the grid $[0.1, 20]$, and DEAL chooses 20 on every seed, so its "
        "gated score may be understated. We run DEAL and LEAP with random and degree-matched candidates and the two-tower model with random candidates only. SIGReg and Spectral are "
        f"\\method's two structural encoders. Standard deviations across seeds are at most {max(STDS):.3f}.}}\n"
        "\\label{tab:chrono}\n\\footnotesize\n\\setlength{\\tabcolsep}{4pt}\n"
        "\\begin{tabular}{lcccc}\n\\toprule\n"
        "Method & Random & Matched & Exact & Full \\\\\n\\midrule\n"
        + body
        + "\n\\bottomrule\n\\end{tabular}\n\\end{table}\n"
    )
    (ROOT / "paper/tables/tab15_chrono_arxiv.tex").write_text(tex)
    print(tex)


if __name__ == "__main__":
    main()
