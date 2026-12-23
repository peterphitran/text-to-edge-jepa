"""LaTeX tables from outputs/review3.json (run scripts/run_review3.py first).

  tab16_consolidated.tex   full-ranking MRR for every scorer and rule, random splits, one pipeline
  tab17_decomposition.tex  what degree-dependence buys: each rule against the shared logistic fusion
  tab18_exact_subset.tex   gate minus fixed weight on the exact-degree-eligible edges, all candidate sets
  tab19_chrono.tex         chronological ogbn-arxiv, three cutoffs, every scorer, full ranking
  tab20_exposure.tex       top-100 share and Recall@100 by candidate degree, full ranking
  tab21_isolate.tex        is the gate's gain just the text fallback for isolated candidates?
  tab22_score_diag.tex     calibrated structure score by candidate degree, per scorer (why the gate hurts LEAP)
"""

from __future__ import annotations

import json
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "paper/tables"
GRAPHS = [("cora", "Cora"), ("citeseer", "CiteSeer"), ("pubmed", "PubMed"), ("wikics", "WikiCS"), ("bookhis", "BookHis")]
CUTS = [("arxiv-2015", "2015"), ("arxiv-2016", "2016"), ("arxiv-2017", "2017"), ("arxiv-random", "random")]
CHRONO = [d for d, _ in CUTS if d != "arxiv-random"]
SCORERS = [("PGJ (SIGReg-JEPA)", "\\method{} (SIGReg-JEPA)"), ("PGJ (Spectral-PPR)", "\\method{} (Spectral-PPR)"), ("Two-tower", "Two-tower"),
           ("DEAL (cross)", "DEAL cross score"), ("DEAL (own)", "DEAL own score"), ("LEAP", "LEAP")]
MAIN_RULES = [("Structure", "alone"), ("Fixed w", "fixed $w$"), ("Fixed w + prior", "fixed $w$ + prior"), ("Gate", "gate"), ("Gate + prior", "gate + prior")]
DECOMP = [("Fixed w", "Fixed $w$ (grid)"), ("LR + log-degree offset", "+ degree offset"), ("LR + bucket offsets", "+ bucket offsets"),
          ("LR + log-degree slopes", "+ degree slopes"), ("LR + bucket slopes", "+ bucket slopes"),
          ("LR + log-degree offset + slopes", "+ degree offset and slopes"), ("LR + bucket offsets + slopes", "+ bucket offsets and slopes"),
          ("Gate", "Degree gate"), ("Gate, bucket-centered", "Degree gate, bucket-centered")]
BUCKETS = ["0", "1", "2$--$3", "4$--$7", "8$--$15", "16+"]


def r3(x: float) -> str:
    return str(Decimal(repr(x)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))


def signed(x: float) -> str:
    s = r3(x)
    return ("+" + s if not s.startswith("-") else "$-$" + s[1:]).replace("+0.000", "0.000").replace("$-$0.000", "0.000")


def cell(block: dict, rule: str) -> float:
    return block["mrr"][rule]["mean"]


def pair(block: dict, a: str, b: str) -> dict:
    return block["paired"][f"{a} - {b}"]


def mark(p: dict) -> str:
    return "\\textsuperscript{+}" if p["verdict"] == "win" else "\\textsuperscript{$-$}" if p["verdict"] == "loss" else ""


def consolidated(s: dict, datasets: list, path: str, caption: str, label: str) -> None:
    cols = [d for d, _ in datasets if d in s]
    head = " & ".join(n for d, n in datasets if d in s)
    lines = ["\\begin{table*}[t]", "\\centering", "\\small", f"\\caption{{{caption}}}", f"\\label{{{label}}}",
             f"\\begin{{tabular}}{{ll{'c' * len(cols)}}}", "\\toprule", f"Structural score & Rule & {head} \\\\", "\\midrule"]
    text = [cell(s[d]["scorers"]["PGJ (Spectral-PPR)"]["full"], "Text") for d in cols]
    prior = [cell(s[d]["scorers"]["PGJ (Spectral-PPR)"]["full"], "Text + prior") for d in cols]
    best = [max(cell(s[d]["scorers"][sc]["full"], r) for sc, _ in SCORERS for r, _ in MAIN_RULES) for d in cols]
    lines.append("None & text cosine & " + " & ".join(r3(x) for x in text) + " \\\\")
    lines.append(" & text + prior & " + " & ".join(r3(x) for x in prior) + " \\\\")
    for sc, sc_name in SCORERS:
        lines.append("\\midrule")
        for i, (rule, rname) in enumerate(MAIN_RULES):
            vals = []
            for j, d in enumerate(cols):
                b = s[d]["scorers"][sc]["full"]
                v = cell(b, rule)
                txt = r3(v) + (f"\\,$\\pm$\\,{r3(b['mrr'][rule]['std'])}" if rule.startswith("Gate") or rule == "Fixed w" else "")
                if rule == "Gate":
                    txt += mark(pair(b, "Gate", "Fixed w"))
                vals.append(f"\\textbf{{{txt}}}" if abs(v - best[j]) < 5e-4 else txt)
            lines.append(f"{sc_name if i == 0 else ''} & {rname} & " + " & ".join(vals) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table*}"]
    (OUT / path).write_text("\n".join(lines) + "\n")


def decomposition(s: dict) -> None:
    """Each rule minus the shared logistic fusion on [zs, zt], full ranking and matched negatives, over graphs x scorers."""
    cols = [("full", "Full ranking"), ("matched", "Degree-matched")]
    lines = ["\\begin{table}[t]", "\\centering", "\\small",
             "\\caption{What degree dependence adds, on the five random-split graphs and six structural scores (30 cases). Every rule fuses the same "
             "calibrated structure and text z-scores and is fit on the same validation edges. The reference is a logistic regression on the two "
             "scores (a fixed weight fit by log loss); the rows add a degree-dependent intercept (offset), degree-dependent score coefficients "
             "(slopes), or both, as linear terms in $\\log(1+d_u)$ or one per degree bucket. Bucket-centered gate: the gate after removing each "
             "degree bucket's mean structure and text score on random validation pairs. $\\Delta$: mean MRR difference from the reference; "
             "W/I/L: cases where the 95\\% whole-query bootstrap interval of the pooled difference is above zero, includes zero (inconclusive), or is below zero.}",
             "\\label{tab:decomposition}", "\\begin{tabular}{l" + "rc" * len(cols) + "}", "\\toprule",
             " & " + " & ".join(f"\\multicolumn{{2}}{{c}}{{{n}}}" for _, n in cols) + " \\\\",
             "Rule & " + " & ".join("$\\Delta$ & W/I/L" for _ in cols) + " \\\\", "\\midrule"]
    graphs = [d for d, _ in GRAPHS if d in s]
    for rule, name in DECOMP:
        row = [name]
        for neg, _ in cols:
            diffs, v = [], {"win": 0, "inconclusive": 0, "loss": 0}
            for d in graphs:
                for sc, _ in SCORERS:
                    p = s[d]["scorers"][sc][neg]["paired"].get(f"{rule} - LR")
                    if p is None:
                        b = s[d]["scorers"][sc][neg]
                        diffs.append(cell(b, rule) - cell(b, "LR"))
                        continue
                    diffs.append(p["mean"])
                    v[p["verdict"]] += 1
            row += [signed(float(np.mean(diffs))), f"{v['win']}/{v['inconclusive']}/{v['loss']}" if sum(v.values()) else "--"]
        lines.append(" & ".join(row) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    (OUT / "tab17_decomposition.tex").write_text("\n".join(lines) + "\n")


def exact_subset(s: dict) -> None:
    sets = [("random (exact subset)", "Random"), ("matched (exact subset)", "Matched"), ("exact", "Exact"), ("full (exact subset)", "Full")]
    lines = ["\\begin{table}[t]", "\\centering", "\\small",
             "\\caption{Degree gate minus fixed weight, all on the same test edges: those whose existing endpoint has at least 100 observed "
             "non-neighbors of exactly its degree (coverage). Mean over 3 seeds; \\textsuperscript{+} and \\textsuperscript{$-$} mark 95\\% "
             "whole-query bootstrap intervals above or below zero, other differences are inconclusive. Median $d_u$: on the eligible edges / on all test edges.}",
             "\\label{tab:exact_subset}", "\\begin{tabular}{llcc" + "c" * len(sets) + "}", "\\toprule",
             "Graph & Encoder & Coverage & Median $d_u$ & " + " & ".join(n for _, n in sets) + " \\\\", "\\midrule"]
    for d, dn in GRAPHS:
        if d not in s:
            continue
        for i, (sc, sn) in enumerate(SCORERS[:2]):
            e = s[d]["scorers"][sc]
            cells = []
            for key, _ in sets:
                p = pair(e[key], "Gate", "Fixed w")
                cells.append(signed(p["mean"]) + mark(p))
            med = s[d]["median_deg"]
            cov = f"{100 * s[d]['exact_coverage']:.0f}\\%" if i == 0 else ""
            lines.append(f"{dn if i == 0 else ''} & {sn.split('(')[1][:-1]} & {cov} & {med[0] + ' / ' + med[1] if i == 0 else ''} & " + " & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    (OUT / "tab18_exact_subset.tex").write_text("\n".join(lines) + "\n")


def exposure(s: dict, datasets: list) -> None:
    rules = [("Text", "Text"), ("Text + prior", "Text + prior"), ("Fixed w", "Fixed $w$"), ("Gate", "Gate")]
    lines = ["\\begin{table}[t]", "\\centering", "\\small",
             "\\caption{Who gets shown under full ranking, by the candidate's observed degree $d_u$ (\\method{} Spectral-PPR, mean over 3 seeds). "
             "Top-100 share: fraction of each new node's top 100 slots given to candidates in the bucket. Recall@100: fraction of the true "
             "neighbors in the bucket that reach a new node's top 100. Catalog: share of observed nodes in the bucket.}",
             "\\label{tab:exposure}", "\\begin{tabular}{ll" + "c" * len(BUCKETS) + "}", "\\toprule",
             "Graph & & " + " & ".join(f"$d_u = {b}$" for b in BUCKETS) + " \\\\", "\\midrule"]
    for d, dn in datasets:
        if d not in s:
            continue
        e = s[d]["scorers"]["PGJ (Spectral-PPR)"]
        lines.append(f"{dn} & catalog & " + " & ".join(f"{x:.2f}" for x in s[d]["obs_bucket_share"]) + " \\\\")
        for rule, rn in rules:
            lines.append(f" & top-100, {rn} & " + " & ".join(f"{x:.2f}" for x in e["top_share"][rule]) + " \\\\")
        for rule, rn in rules:
            lines.append(f" & Recall@100, {rn} & " + " & ".join(f"{x:.2f}" for x in e["recall_by_bucket"][rule]) + " \\\\")
        lines.append("\\midrule")
    lines[-1] = "\\bottomrule"
    lines += ["\\end{tabular}", "\\end{table}"]
    (OUT / "tab20_exposure.tex").write_text("\n".join(lines) + "\n")


def tally(s: dict, datasets: list, scorers: list, neg: str, a: str, b: str) -> tuple[float, dict, float, float]:
    diffs, v, better, worse = [], {"win": 0, "inconclusive": 0, "loss": 0}, [], []
    for d in datasets:
        for sc in scorers:
            p = s[d]["scorers"][sc][neg]["paired"][f"{a} - {b}"]
            diffs.append(p["mean"])
            v[p["verdict"]] += 1
            better.append(p.get("query_share_better", np.nan))
            worse.append(p.get("query_share_worse", np.nan))
    return float(np.mean(diffs)), v, float(np.mean(better)), float(np.mean(worse))


def isolate(s: dict) -> None:
    """Gate against 'text for isolated candidates, one constant weight for the rest', with and without the prior."""
    comps = [("Isolate fallback", "Fixed w", "Isolate fallback $-$ fixed $w$"),
             ("Gate", "Isolate fallback", "Gate $-$ isolate fallback"),
             ("Isolate fallback + prior", "Fixed w + prior", "Isolate fallback + prior $-$ fixed $w$ + prior"),
             ("Gate + prior", "Isolate fallback + prior", "Gate + prior $-$ isolate fallback + prior"),
             ("Gate", "Isolate fallback + prior", "Gate $-$ isolate fallback + prior")]
    graphs = [d for d, _ in GRAPHS if d in s]
    chrono = [d for d in CHRONO if d in s]
    sc_all = [sc for sc, _ in SCORERS]
    sc_nl = [sc for sc in sc_all if sc != "LEAP"]
    cols = [(graphs, sc_nl, "full", "Random splits, full"), (graphs, sc_nl, "matched", "Random splits, matched"),
            (graphs, ["LEAP"], "full", "LEAP, full"), (chrono, sc_all, "full", "arXiv, full")]
    lines = ["\\begin{table*}[t]", "\\centering", "\\small",
             "\\caption{Is the gate's gain only the text fallback for isolated candidates? Isolate fallback scores candidates with no observed "
             "edge by text alone and all others with one constant weight chosen on validation, so it shares the gate's behavior at $d_u = 0$ but "
             "not its graded weighting. Columns: the five random-split graphs with the five structural scores other than LEAP (25 cases), the same for "
             "LEAP (5 cases), and the three chronological ogbn-arxiv cutoffs with all six scores (18 cases). $\\Delta$: mean MRR difference; W/I/L: "
             "95\\% whole-query bootstrap interval above zero, including zero, or below zero; Q$\\pm$: mean share of new nodes whose own MRR rises / falls.}",
             "\\label{tab:isolate}", "\\begin{tabular}{l" + "rcc" * len(cols) + "}", "\\toprule",
             " & " + " & ".join(f"\\multicolumn{{3}}{{c}}{{{n}}}" for *_, n in cols) + " \\\\",
             "Comparison & " + " & ".join("$\\Delta$ & W/I/L & Q$\\pm$" for _ in cols) + " \\\\", "\\midrule"]
    for a, b, name in comps:
        row = [name]
        for ds, scs, neg, _ in cols:
            if not ds or not all(sc in s[d]["scorers"] for d in ds for sc in scs):
                row += ["--", "--", "--"]
                continue
            m, v, up, down = tally(s, ds, scs, neg, a, b)
            row += [signed(m), f"{v['win']}/{v['inconclusive']}/{v['loss']}", f"{100 * up:.0f}/{100 * down:.0f}"]
        lines.append(" & ".join(row) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table*}"]
    (OUT / "tab21_isolate.tex").write_text("\n".join(lines) + "\n")


def score_diag(s: dict, datasets: list) -> None:
    """Mean calibrated structure score of validation positives and random negatives, and std of negatives, by candidate degree."""
    lines = ["\\begin{table*}[t]", "\\centering", "\\small",
             "\\caption{Calibrated structure score by the candidate's observed degree $d_u$, on validation edges (mean over 3 seeds): mean for true "
             "links / mean for random non-neighbors (standard deviation of the non-neighbors). Every score is z-scored once over all random pairs, so "
             "a bucket whose non-neighbors sit above zero or spread wider than 1 is ranked higher by any rule that raises structure's weight there.}",
             "\\label{tab:score_diag}", "\\begin{tabular}{ll" + "c" * len(BUCKETS) + "}", "\\toprule",
             "Graph & Structural score & " + " & ".join(f"$d_u = {b}$" for b in BUCKETS) + " \\\\", "\\midrule"]
    for d, dn in datasets:
        if d not in s:
            continue
        for i, (sc, sn) in enumerate(SCORERS):
            g = s[d]["scorers"][sc].get("diag")
            if g is None:
                continue
            cells = [("--" if g["zs_pos_mean"][k] is None or g["zs_neg_mean"][k] is None else
                      f"${g['zs_pos_mean'][k]:.2f}$ / ${g['zs_neg_mean'][k]:.2f}$ (${g['zs_neg_std'][k]:.2f}$)") for k in range(len(BUCKETS))]
            lines.append(f"{dn if i == 0 else ''} & {sn} & " + " & ".join(cells) + " \\\\")
        lines.append("\\midrule")
    lines[-1] = "\\bottomrule"
    lines += ["\\end{tabular}", "\\end{table*}"]
    (OUT / "tab22_score_diag.tex").write_text("\n".join(lines) + "\n")


def main() -> None:
    s = json.loads((ROOT / "outputs/review3.json").read_text())
    for d in s:
        raw = sorted((ROOT / "outputs/review3_raw").glob(f"{d}_seed*.json"))
        dp, ok = [], []
        for f in raw:
            r = json.loads(f.read_text())
            dp.append(np.array(r["deg_pos"]))
            ok.append(np.array(r["exact_ok"]))
        dp, ok = np.concatenate(dp), np.concatenate(ok)
        s[d]["median_deg"] = [f"{np.median(dp[ok]):.0f}", f"{np.median(dp):.0f}"]
    consolidated(s, GRAPHS, "tab16_consolidated.tex",
                 "Full-ranking MRR from one pipeline: every structural score is calibrated on random pairs, fused with text cosine by the same rules "
                 "and grids ($w \\in \\{0, 0.05, \\dots, 1\\}$, $\\tau_0 \\in \\{0.1, \\dots, 500\\}$, popularity weight $\\beta$ on $\\log(1+d_u)$), "
                 "chosen on the same validation edges, and ranked against every observed node (filtered). Mean over 3 seeds; $\\pm$: standard deviation "
                 "over seeds; \\textsuperscript{+} / \\textsuperscript{$-$}: gate above or below the fixed weight with a 95\\% whole-query bootstrap interval "
                 "that excludes zero. Bold: best in column.", "tab:consolidated")
    consolidated(s, CUTS, "tab19_chrono.tex",
                 "ogbn-arxiv, full-ranking MRR. Year columns: papers up to the cutoff year are observed, the next year's papers are validation nodes "
                 "and later papers are test nodes. Random: the same graph and the same number of observed, validation and test papers as the 2017 "
                 "cutoff, assigned at random. Same pipeline, rules and grids as Table~\\ref{tab:consolidated} for every structural score; markers as there.", "tab:chrono3")
    decomposition(s)
    exact_subset(s)
    exposure(s, [("pubmed", "PubMed"), ("wikics", "WikiCS"), ("arxiv-2017", "arXiv 2017")])
    isolate(s)
    score_diag(s, [("pubmed", "PubMed"), ("wikics", "WikiCS"), ("bookhis", "BookHis")])
    print("wrote", [p.name for p in sorted(OUT.glob("tab1[6-9]*.tex")) + sorted(OUT.glob("tab2[0-2]*.tex"))])


if __name__ == "__main__":
    main()
