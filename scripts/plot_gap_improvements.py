"""Plot controlled before/after results from outputs/gap_improvements.json."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import qualia
from qualia import colors


def plot_webkb_and_badview(data: dict, fig_dir: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.6), constrained_layout=True)

    # Panel A: WebKB MRR (Gap 1)
    ax = axes[0]
    ds_names = ["Wisconsin", "Cornell", "Texas"]
    methods_a = [
        ("Text-Cosine", "Text-Cosine", colors.theme_gray),
        ("Signed+P_S (Baseline)", "Signed+P_S (Base)", colors.theme_orange),
        ("Signed+P_S + AutoShrink-Q", "AutoShrink-Q", colors.theme_blue),
        ("Signed+P_S + AutoShrink-Q + Bayes", "AutoShrink-Q + Bayes", colors.theme_green),
    ]
    x = np.arange(len(ds_names))
    w = 0.19
    for i, (m_key, label, col) in enumerate(methods_a):
        means = [data["suite_a_webkb"][d][m_key]["mrr"]["mean"] for d in ds_names]
        stds = [data["suite_a_webkb"][d][m_key]["mrr"]["std"] for d in ds_names]
        ax.bar(x + (i - 1.5) * w, means, width=w, yerr=stds, capsize=2.5, label=label, color=col, alpha=0.9)
    ax.set_xticks(x)
    ax.set_xticklabels(ds_names)
    ax.set_ylabel("Cold-Start Link MRR")
    ax.set_ylim(0, max(0.45, ax.get_ylim()[1] * 1.15))
    ax.set_title("(a) WebKB MRR: AutoShrink-Q & Bayes Fusion")
    ax.grid(axis="y", alpha=0.3)

    # Panel B: WebKB ROC-AUC (Gap 1)
    ax = axes[1]
    for i, (m_key, label, col) in enumerate(methods_a):
        means = np.array([data["suite_a_webkb"][d][m_key]["auc"]["mean"] for d in ds_names])
        stds = np.array([data["suite_a_webkb"][d][m_key]["auc"]["std"] for d in ds_names])
        yerr_hi = np.minimum(stds, 1.0 - means)
        yerr_lo = np.minimum(stds, means)
        ax.bar(x + (i - 1.5) * w, means, width=w, yerr=[yerr_lo, yerr_hi], capsize=2.5, label=label, color=col, alpha=0.9)
    ax.axhline(0.5, linestyle="--", linewidth=1.0, color=colors.theme_gray, alpha=0.7)
    ax.set_xticks(x)
    ax.set_xticklabels(ds_names)
    ax.set_ylabel("Cold-Start Link ROC-AUC")
    ax.set_ylim(0, 1.05)
    ax.set_title("(b) WebKB ROC-AUC (5 Seeds)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.32), ncol=2, frameon=False, fontsize=8.5)
    ax.grid(axis="y", alpha=0.3)

    # Panel C: Matched-Architecture BadView vs GoodView Factorial (Gap 2)
    ax = axes[2]
    ds_b = ["cora", "wikics"]
    ds_b_labels = ["Cora (SBERT)", "WikiCS (SBERT)"]
    methods_b = [
        ("AnonGCN + BadView (Orig BadView-SSL)", "AnonGCN + BadView", colors.theme_red),
        ("AnonGCN + GoodView (PPR)", "AnonGCN + GoodView", colors.theme_pink),
        ("EmbGCN + BadView (Matched Cap.)", "EmbGCN + BadView", colors.theme_orange),
        ("EmbGCN + GoodView (Matched Cap.)", "EmbGCN + GoodView", colors.theme_cyan),
        ("EmbTable + GoodView (Orig SIGReg-JEPA)", "EmbTable + GoodView", colors.theme_blue),
    ]
    xb = np.arange(len(ds_b))
    wb = 0.15
    for i, (m_key, label, col) in enumerate(methods_b):
        means = [data["suite_b_badview_factorial"][d][m_key]["mrr"]["mean"] for d in ds_b]
        stds = [data["suite_b_badview_factorial"][d][m_key]["mrr"]["std"] for d in ds_b]
        ax.bar(xb + (i - 2.0) * wb, means, width=wb, yerr=stds, capsize=2.5, label=label, color=col, alpha=0.9)
    ax.set_xticks(xb)
    ax.set_xticklabels(ds_b_labels)
    ax.set_ylabel("Pure Cold-Start MRR (Q only)")
    ax.set_ylim(0, max(0.50, ax.get_ylim()[1] * 1.15))
    ax.set_title("(c) Architecture vs. View Design Factorial")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.35), ncol=2, frameon=False, fontsize=8.0)
    ax.grid(axis="y", alpha=0.3)

    qualia.style(fig)
    qualia.save_figure(fig, fig_dir / "gap1_webkb_and_gap2_factorial.svg")
    fig.savefig(fig_dir / "gap1_webkb_and_gap2_factorial.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_whitening_and_marginal(data: dict, fig_dir: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.8), constrained_layout=True)

    # Panel A: AutoShrink Whitening across 6 feature spectra (Gap 3)
    ax = axes[0]
    keys = list(data["suite_c_auto_whitening"].keys())
    short_labels = [
        k.replace("llmgpt_text-embedding-3-large", "OpenAI-3")
        .replace("Amazon-ratings | FastText-300", "Amazon (FastText)")
        .replace("WebKB-Wisconsin | BoW-1703", "Wisconsin (BoW)")
        .replace(" | ", "\n")
        for k in keys
    ]
    methods_c = [
        ("Unwhitened Stiefel (Pure)", "Unwhitened", colors.theme_orange),
        ("Full-Whiten Stiefel (Pure)", "Full-Whiten (reg=0.05)", colors.theme_red),
        ("AutoShrink Stiefel (Pure)", "AutoShrink (Ours)", colors.theme_blue),
    ]
    y = np.arange(len(keys))
    h = 0.25
    for i, (m_key, label, col) in enumerate(methods_c):
        means = [data["suite_c_auto_whitening"][k]["metrics"][m_key]["mrr"]["mean"] for k in keys]
        stds = [data["suite_c_auto_whitening"][k]["metrics"][m_key]["mrr"]["std"] for k in keys]
        ax.barh(y + (i - 1) * h, means, height=h, xerr=stds, capsize=2.5, label=label, color=col, alpha=0.9)
    ax.set_yticks(y)
    ax.set_yticklabels(short_labels, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("Pure Cold-Start Link MRR (Q only)")
    ax.set_xlim(0, max(0.48, ax.get_xlim()[1] * 1.12))
    ax.set_title("(a) Automatic Spectrum-Adaptive Whitening (No Manual Toggle)")
    ax.legend(loc="lower right", frameon=True, fontsize=8.5)
    ax.grid(axis="x", alpha=0.3)

    # Panel B: Uniform vs Degree-Weighted SIGReg Marginal Alignment (Gap 4)
    ax = axes[1]
    keys_d = list(data["suite_d_marginal_alignment"].keys())
    labels_d = [k.replace(" | ", "\n") for k in keys_d]
    methods_d = [
        ("SIGReg-JEPA (Baseline: Deg-Weighted) [Pure]", "Deg-Weighted (Base)", colors.theme_orange),
        ("SIGReg-JEPA (Uniform-Reg) [Pure]", "Uniform-Reg", colors.theme_blue),
        ("SIGReg-JEPA (Uniform-Start + Reg) [Pure]", "Uniform-Start + Reg", colors.theme_green),
    ]
    xd = np.arange(len(keys_d))
    wd = 0.24
    for i, (m_key, label, col) in enumerate(methods_d):
        means = [data["suite_d_marginal_alignment"][k][m_key]["mrr"]["mean"] for k in keys_d]
        stds = [data["suite_d_marginal_alignment"][k][m_key]["mrr"]["std"] for k in keys_d]
        ax.bar(xd + (i - 1.0) * wd, means, width=wd, yerr=stds, capsize=2.5, label=label, color=col, alpha=0.9)
    ax.set_xticks(xd)
    ax.set_xticklabels(labels_d)
    ax.set_ylabel("Pure Cold-Start Link MRR (Q only)")
    ax.set_ylim(0, max(0.42, ax.get_ylim()[1] * 1.15))
    ax.set_title("(b) Uniform vs. Degree-Weighted SIGReg Marginal")
    ax.legend(loc="upper left", frameon=True, fontsize=8.5)
    ax.grid(axis="y", alpha=0.3)

    qualia.style(fig)
    qualia.save_figure(fig, fig_dir / "gap3_whitening_and_gap4_marginal.svg")
    fig.savefig(fig_dir / "gap3_whitening_and_gap4_marginal.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    data = json.loads(Path("outputs/gap_improvements.json").read_text())
    fig_dir = Path("outputs/figures")
    fig_dir.mkdir(parents=True, exist_ok=True)
    plot_webkb_and_badview(data, fig_dir)
    plot_whitening_and_marginal(data, fig_dir)
    print(f"Saved figures to {fig_dir}", flush=True)


if __name__ == "__main__":
    main()
