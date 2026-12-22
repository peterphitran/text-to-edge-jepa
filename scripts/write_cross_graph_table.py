"""Write paper/tables/tab3_cross_graph.tex from outputs/cross_graph_baselines.json."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAMES = {"cora": "Cora", "citeseer": "CiteSeer", "wikics": "WikiCS"}
ENC = {"sbert": "SBERT", "llmgpt_text-embedding-3-large": "OpenAI emb-3"}
COLS = ["Text cosine", "Centered text cosine", "PCA (target)", "PCA (source)", "Random subspace", "Q_src", "Q_tgt"]


def main() -> None:
    r = json.loads((ROOT / "outputs/cross_graph_baselines.json").read_text())
    rows = []
    for key, v in r.items():
        pair, enc = key.split(" (")
        src, tgt = pair.split("->")
        m = {c: v[c]["mean"] for c in COLS}
        best = max(round(x, 3) for x in m.values())
        cells = [f"\\textbf{{{m[c]:.3f}}}" if round(m[c], 3) == best else f"{m[c]:.3f}" for c in COLS]
        rows.append(f"{NAMES[src]} to {NAMES[tgt]} & {ENC[enc.rstrip(')')]} & " + " & ".join(cells) + f" & {100 * m['Q_src'] / m['Q_tgt']:.0f}\\% \\\\")
    tex = (
        "\\begin{table}[t]\n\\centering\n"
        "\\caption{Zero-shot cross-graph transfer on New-to-New links of the target graph (MRR, 3 seeds, $k=64$, 500 random negatives). "
        "Every projection is centered, projected to 64 dimensions and $\\ell_2$-normalized the same way. PCA uses the top 64 principal "
        "directions of observed-node text (no edges); Random is a random 64-dimensional subspace (5 draws); $Q_{\\mathrm{src}}$ and "
        "$Q_{\\mathrm{tgt}}$ are the structure-fitted maps from the source and the target graph; Ret.\\ is $Q_{\\mathrm{src}}/Q_{\\mathrm{tgt}}$. "
        "Text cosine, raw or centered, beats both structure-fitted maps on every pair, and $Q_{\\mathrm{src}}$ is close to source-text PCA.}\n"
        "\\label{tab:cross_graph}\n\\footnotesize\n\\setlength{\\tabcolsep}{2.5pt}\n\\resizebox{\\columnwidth}{!}{%\n"
        "\\begin{tabular}{llrrrrrrrr}\n\\toprule\n"
        " & & \\multicolumn{2}{c}{Text cosine} & \\multicolumn{2}{c}{PCA} & & & & \\\\\n\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}\n"
        "Source to Target & Encoder & Raw & Centered & Target & Source & Random & $Q_{\\mathrm{src}}$ & $Q_{\\mathrm{tgt}}$ & Ret. \\\\\n\\midrule\n"
        + "\n".join(rows)
        + "\n\\bottomrule\n\\end{tabular}}\n\\end{table}\n"
    )
    (ROOT / "paper/tables/tab3_cross_graph.tex").write_text(tex)
    print(tex)


if __name__ == "__main__":
    main()
