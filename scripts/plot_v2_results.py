"""Plot Stage 1 (GCV-Ridge-Polar vs Hard Cap + Strict Factorial) and Stage 2 (PGJ v1 vs v2)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import qualia
from qualia import colors


def plot_stage1(data: dict, fig_dir: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.0), constrained_layout=True)

    # Panel A: Alignment regularizers across all 8 datasets (Pure MRR)
    ax = axes[0]
    p1 = data["part1_alignment_regularizers"]
    keys = list(p1.keys())
    labels = [
        k.replace("llmgpt_text-embedding-3-large", "OpenAI-3")
        .replace("Amazon-ratings | FastText-300", "Amazon (FastText)")
        .replace(" | BoW-1703", " (BoW)")
        .replace(" | ", " ")
        for k in keys
    ]
    methods = [
        ("Unwhitened Stiefel [Pure]", "Unwhitened Stiefel", colors.theme_gray),
        ("AutoShrink (Hard Cap) [Pure]", "Hard Subspace Cap", colors.theme_orange),
        ("GCV-Ridge (Soft) [Pure]", "GCV-Ridge (No Polar)", colors.theme_red),
        ("GCV-Ridge-Polar Stiefel [Pure]", "GCV-Ridge-Polar Stiefel", colors.theme_blue),
    ]
    y = np.arange(len(keys))
    h = 0.20
    for i, (m_key, label, col) in enumerate(methods):
        means = [p1[k]["metrics"][m_key]["mrr"]["mean"] for k in keys]
        stds = [p1[k]["metrics"][m_key]["mrr"]["std"] for k in keys]
        ax.barh(y + (i - 1.5) * h, means, height=h, xerr=stds, capsize=2.0, label=label, color=col, alpha=0.92)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("Pure Cold-Start Link MRR (Q only)")
    ax.set_xlim(0, 0.46)
    ax.set_title("(a) Hard Subspace Cap vs. GCV-Ridge-Polar Stiefel")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=False, fontsize=8.2)
    ax.grid(axis="x", alpha=0.3)

    # Panel B: Strict 480-Step Matched Architecture x View Factorial
    ax = axes[1]
    p2 = data["part2_strict_matched_factorial"]
    ds_keys = ["cora", "wikics"]
    ds_labels = ["Cora (SBERT)", "WikiCS (SBERT)"]
    m2 = [
        ("AnonGCN + BadView (480 steps)", "AnonGCN + BadView", colors.theme_red),
        ("AnonGCN + GoodView (480 steps)", "AnonGCN + GoodView", colors.theme_pink),
        ("EmbGCN + BadView (480 steps)", "EmbGCN + BadView", colors.theme_orange),
        ("EmbGCN + GoodView (480 steps, w=0.05)", "EmbGCN + GoodView", colors.theme_cyan),
        ("EmbTable + GoodView Uniform-Reg (480 steps)", "EmbTable + GoodView", colors.theme_blue),
    ]
    x = np.arange(len(ds_keys))
    w = 0.15
    for i, (m_key, label, col) in enumerate(m2):
        means = [p2[d][m_key]["mrr"]["mean"] for d in ds_keys]
        stds = [p2[d][m_key]["mrr"]["std"] for d in ds_keys]
        ax.bar(x + (i - 2.0) * w, means, width=w, yerr=stds, capsize=2.5, label=label, color=col, alpha=0.92)
    ax.set_xticks(x)
    ax.set_xticklabels(ds_labels)
    ax.set_ylabel("Pure Cold-Start Link MRR (480 steps)")
    ax.set_ylim(0, 0.36)
    ax.set_title("(b) Step-Matched Architecture vs. View Factorial")
    ax.legend(loc="upper left", frameon=True, fontsize=8.2)
    ax.grid(axis="y", alpha=0.3)

    qualia.style(fig)
    qualia.save_figure(fig, fig_dir / "stage1_gcv_polar_and_factorial.svg")
    fig.savefig(fig_dir / "stage1_gcv_polar_and_factorial.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_stage2(data: dict, fig_dir: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.0), constrained_layout=True)

    # Panel A: Homophilic TAGs PGJ v1 vs PGJ v2 (Bayes MRR)
    ax = axes[0]
    hom = data["homophilic"]
    pairs = []
    for ds, enc_dict in hom.items():
        for enc in enc_dict:
            pairs.append((ds, enc))
    labels = [
        f"{ds.upper()}\n{enc.replace('llmgpt_text-embedding-3-large', 'OpenAI-3')}"
        for ds, enc in pairs
    ]
    m_hom = [
        ("Text-Cosine", "Text-Cosine", colors.theme_gray),
        ("SIGReg-JEPA v1 [Bayes]", "SIGReg-JEPA v1", colors.theme_orange),
        ("SIGReg-JEPA v2 (Unif+GCV-RP) [Bayes]", "SIGReg-JEPA v2 (Ours)", colors.theme_blue),
        ("Spectral-PPR v2 (GCV-RP) [Bayes]", "Spectral-PPR v2 (Ours)", colors.theme_green),
    ]
    x = np.arange(len(pairs))
    w = 0.19
    for i, (m_key, label, col) in enumerate(m_hom):
        means = [hom[ds][enc][m_key]["mrr"]["mean"] for ds, enc in pairs]
        stds = [hom[ds][enc][m_key]["mrr"]["std"] for ds, enc in pairs]
        ax.bar(x + (i - 1.5) * w, means, width=w, yerr=stds, capsize=2.0, label=label, color=col, alpha=0.92)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.0)
    ax.set_ylabel("Cold-Start Link MRR (Bayes)")
    ax.set_ylim(0, 0.58)
    ax.set_title("(a) Homophilic TAGs: PGJ v1 vs. PGJ v2 (3 Seeds)")
    ax.legend(loc="upper left", frameon=True, fontsize=8.0)
    ax.grid(axis="y", alpha=0.3)

    # Panel B: Heterophilic Graphs PGJ v1 vs PGJ v2
    ax = axes[1]
    het = data["heterophilic"]
    h_ds = ["WebKB-Wisconsin", "WebKB-Cornell", "WebKB-Texas", "Amazon-ratings"]
    h_labels = ["Wisconsin\n(5 seeds)", "Cornell\n(5 seeds)", "Texas\n(5 seeds)", "Amazon-ratings\n(3 seeds)"]
    xh = np.arange(len(h_ds))
    wh = 0.24

    tc_m = [het[d]["Text-Cosine"]["mrr"]["mean"] for d in h_ds]
    tc_s = [het[d]["Text-Cosine"]["mrr"]["std"] for d in h_ds]
    v1_keys = ["Signed+P_S v1 [Pure]", "Signed+P_S v1 [Pure]", "Signed+P_S v1 [Pure]", "PPR v1 (Manual Whiten) [Bayes]"]
    v2_keys = ["Signed+P_S v2 (GCV-RP) [Bayes]", "Signed+P_S v2 (GCV-RP) [Bayes]", "Signed+P_S v2 (GCV-RP) [Bayes]", "PPR v2 (Auto GCV-RP) [Bayes]"]
    v1_m = [het[d][k]["mrr"]["mean"] for d, k in zip(h_ds, v1_keys)]
    v1_s = [het[d][k]["mrr"]["std"] for d, k in zip(h_ds, v1_keys)]
    v2_m = [het[d][k]["mrr"]["mean"] for d, k in zip(h_ds, v2_keys)]
    v2_s = [het[d][k]["mrr"]["std"] for d, k in zip(h_ds, v2_keys)]

    ax.bar(xh - wh, tc_m, width=wh, yerr=tc_s, capsize=2.5, label="Text-Cosine", color=colors.theme_gray, alpha=0.92)
    ax.bar(xh, v1_m, width=wh, yerr=v1_s, capsize=2.5, label="PGJ v1 (Paper Baseline)", color=colors.theme_orange, alpha=0.92)
    ax.bar(xh + wh, v2_m, width=wh, yerr=v2_s, capsize=2.5, label="PGJ v2 (GCV-RP + Bayes)", color=colors.theme_blue, alpha=0.92)

    ax.set_xticks(xh)
    ax.set_xticklabels(h_labels, fontsize=8.5)
    ax.set_ylabel("Cold-Start Link MRR")
    ax.set_ylim(0, 0.45)
    ax.set_title("(b) Heterophilic Graphs: PGJ v1 vs. PGJ v2")
    ax.legend(loc="upper left", frameon=True, fontsize=8.2)
    ax.grid(axis="y", alpha=0.3)

    qualia.style(fig)
    qualia.save_figure(fig, fig_dir / "stage2_pgj_v1_vs_v2.svg")
    fig.savefig(fig_dir / "stage2_pgj_v1_vs_v2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    fig_dir = Path("outputs/figures")
    fig_dir.mkdir(parents=True, exist_ok=True)
    d1 = json.loads(Path("outputs/subspace_and_matched_factorial.json").read_text())
    d2 = json.loads(Path("outputs/updated_benchmarks_v2.json").read_text())
    plot_stage1(d1, fig_dir)
    plot_stage2(d2, fig_dir)
    print(f"Saved Stage 1 & Stage 2 figures to {fig_dir}", flush=True)


if __name__ == "__main__":
    main()
