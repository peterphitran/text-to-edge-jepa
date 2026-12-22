"""Draw Figure 4 (main results): five graphs, the fusion-rule control, and WebKB.

Panel (a) uses Table 1 means, (b) reads outputs/two_tower_baseline.json, (c) uses Table 2.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "mathtext.fontset": "custom",
    "mathtext.rm": "Arial",
    "font.size": 9.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#222222",
    "legend.frameon": False,
    "legend.fontsize": 8.5,
    "pdf.fonttype": 42,
})

GRAY = "#b8b8b8"
PURPLE = "#483e8c"
BLUE = "#1b76d2"
ORANGE = "#dc8969"

# Table 1, strongest text encoder per graph (by fused MRR), 3-seed means.
MAIN = {
    "Cora\n(OpenAI-3)": (0.365, 0.353, 0.443, 0.434),
    "CiteSeer\n(OpenAI-3)": (0.461, 0.369, 0.521, 0.512),
    "PubMed\n(RoBERTa)": (0.377, 0.391, 0.489, 0.496),
    "BookHis\n(RoBERTa)": (0.369, 0.401, 0.511, 0.503),
    "WikiCS\n(LLM2Vec)": (0.319, 0.495, 0.521, 0.564),
}
MAIN_SERIES = (
    ("Text cosine", GRAY),
    ("SIGReg-JEPA, structure only", "#9d97c7"),
    ("SIGReg-JEPA, fused", PURPLE),
    ("Spectral-PPR, fused", BLUE),
)

TWO_TOWER_CONFIGS = {
    "cora/sbert": "Cora\nSBERT",
    "citeseer/sbert": "CiteSeer\nSBERT",
    "citeseer/llmgpt_text-embedding-3-large": "CiteSeer\nOpenAI-3",
    "pubmed/sbert": "PubMed\nSBERT",
    "wikics/sbert": "WikiCS\nSBERT",
    "wikics/llmicl_primary": "WikiCS\nLLM2Vec",
    "bookhis/sbert": "BookHis\nSBERT",
}
TWO_TOWER_SERIES = (
    ("Text-Cosine", "Text cosine", GRAY),
    ("Two-Tower (tuned) + Text [Degree-adaptive]", "Two-tower, fused", ORANGE),
    ("SIGReg-JEPA v2 [Bayes]", "SIGReg-JEPA, fused", PURPLE),
)

# Table 2, WebKB MRR mean and std over 5 seeds.
WEBKB = {
    "Wisconsin": ((0.121, 0.023), (0.217, 0.085), (0.304, 0.110), (0.287, 0.087)),
    "Cornell": ((0.129, 0.034), (0.167, 0.041), (0.232, 0.083), (0.212, 0.056)),
    "Texas": ((0.104, 0.011), (0.191, 0.063), (0.322, 0.088), (0.240, 0.081)),
}
WEBKB_SERIES = (
    ("Text cosine", GRAY),
    ("Earlier pipeline, structure only", "#9d97c7"),
    (r"Signed $P_S$, fused", PURPLE),
    (r"Bilevel $P^\star$, fused", BLUE),
)


def grouped_bars(ax, groups, values, errors, series, width):
    x = np.arange(len(groups))
    n = len(series)
    for i, (label, color) in enumerate(series):
        offset = (i - (n - 1) / 2) * width
        err = None if errors is None else [e[i] for e in errors]
        ax.bar(x + offset, [v[i] for v in values], width, yerr=err, color=color, label=label,
               capsize=2 if err else 0, error_kw={"elinewidth": 0.8, "ecolor": "#333333"})
    ax.set_xticks(x)
    ax.set_xticklabels(groups, fontsize=8.5)
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, 0.6 if errors is None or max(max(v) for v in values) > 0.45 else 0.5)
    ax.set_yticks(np.arange(0, ax.get_ylim()[1] + 1e-9, 0.1))
    ax.set_ylabel("MRR")
    ax.yaxis.grid(True, color="#e6e6e6", linewidth=0.6)
    ax.set_axisbelow(True)


def main() -> None:
    fig, axes = plt.subplots(1, 3, figsize=(14.4, 3.5), gridspec_kw={"width_ratios": [5, 6.4, 3.3]})

    ax = axes[0]
    grouped_bars(ax, list(MAIN), list(MAIN.values()), None, MAIN_SERIES, 0.2)
    ax.set_title("(a) Five text-attributed graphs", fontsize=10.5)
    ax.legend(loc="upper left", ncol=2, fontsize=7.8)
    ax.set_ylim(0, 0.7)
    ax.set_yticks(np.arange(0, 0.71, 0.1))

    data = json.loads(Path("outputs/two_tower_baseline.json").read_text())
    means = [[data[c][k]["mrr"]["mean"] for k, _, _ in TWO_TOWER_SERIES] for c in TWO_TOWER_CONFIGS]
    stds = [[data[c][k]["mrr"]["std"] for k, _, _ in TWO_TOWER_SERIES] for c in TWO_TOWER_CONFIGS]
    ax = axes[1]
    grouped_bars(ax, list(TWO_TOWER_CONFIGS.values()), means, stds,
                 [(label, color) for _, label, color in TWO_TOWER_SERIES], 0.26)
    ax.set_title("(b) Same fusion rule, different structure", fontsize=10.5)
    ax.legend(loc="upper left", ncol=1, fontsize=7.8)
    ax.set_ylim(0, 0.7)
    ax.set_yticks(np.arange(0, 0.71, 0.1))

    ax = axes[2]
    vals = [[m for m, _ in row] for row in WEBKB.values()]
    errs = [[s for _, s in row] for row in WEBKB.values()]
    grouped_bars(ax, list(WEBKB), vals, errs, WEBKB_SERIES, 0.2)
    ax.set_title("(c) Heterophilic WebKB", fontsize=10.5)
    ax.legend(loc="upper left", ncol=1, fontsize=7.4)
    ax.set_ylim(0, 0.6)
    ax.set_yticks(np.arange(0, 0.61, 0.1))

    fig.tight_layout(w_pad=1.6)
    for ext in ("pdf", "png"):
        fig.savefig(f"paper/figs/fig4_main_comparison.{ext}", dpi=300, bbox_inches="tight")
    print("wrote paper/figs/fig4_main_comparison.{pdf,png}")


if __name__ == "__main__":
    main()
