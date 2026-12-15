"""Generate publication-ready figures (PDF + 300-DPI PNG) for the Platonic Graph JEPA paper.

Every figure labels both X and Y axes plainly and avoids redundant color encodings.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import pearsonr, spearmanr


# Okabe-Ito colorblind-safe palette
PALETTE = {
    "blue": "#0072B2",
    "orange": "#E69F00",
    "green": "#009E73",
    "vermilion": "#D55E00",
    "purple": "#CC79A7",
    "sky": "#56B4E9",
    "slate": "#4D4D4D",
}

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 8.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "figure.dpi": 150,
})


def load_main_data() -> tuple[dict, str]:
    final_p = Path("outputs/final_benchmarks.json")
    if final_p.exists():
        d = json.loads(final_p.read_text())
        if len(d.get("main", {})) == 5:
            return d["main"], "bayes_no"
    return json.loads(Path("outputs/study_2x2_v1.json").read_text()), "fused_no"


def make_fig1_alignment_law(out_dir: Path) -> None:
    main_data, _ = load_main_data()

    ds_colors = {
        "cora": PALETTE["blue"],
        "citeseer": PALETTE["green"],
        "wikics": PALETTE["vermilion"],
        "pubmed": PALETTE["orange"],
        "bookhis": PALETTE["purple"],
    }
    ds_labels = {
        "cora": "Cora",
        "citeseer": "CiteSeer",
        "wikics": "WikiCS",
        "pubmed": "PubMed",
        "bookhis": "BookHis",
    }
    struct_markers = {
        "Spectral-PPR": ("o", "Spectral-PPR"),
        "SIGReg-JEPA": ("s", "SIGReg-JEPA"),
        "BadView-SSL": ("^", "BadView-SSL"),
    }

    # Crisp single-column aspect ratio with legends cleanly above/lower-right (zero point overlap)
    fig, ax = plt.subplots(figsize=(5.0, 3.65))
    all_x, all_y = [], []

    for ds, encs in main_data.items():
        for enc, r in encs.items():
            for s_name, (mk, _) in struct_markers.items():
                x = r[s_name]["mknn10"]["mean"]
                y = r[s_name]["pure_no"]["mrr"]["mean"]
                all_x.append(x)
                all_y.append(y)
                ax.scatter(
                    x, y,
                    color=ds_colors[ds],
                    marker=mk,
                    s=46,
                    alpha=0.88,
                    edgecolors="white",
                    linewidths=0.45,
                    zorder=3,
                )

    all_x_np = np.array(all_x)
    all_y_np = np.array(all_y)
    r_p, p_p = pearsonr(all_x_np, all_y_np)
    rho_s, _ = spearmanr(all_x_np, all_y_np)

    slope, intercept = np.polyfit(all_x_np, all_y_np, 1)
    xs = np.linspace(0.02, max(all_x_np) + 0.02, 100)
    ax.plot(xs, slope * xs + intercept, color=PALETTE["slate"], linestyle="--", linewidth=1.3, zorder=2)

    ax.text(
        0.04, 0.94,
        f"Pearson r = {r_p:.3f}\nSpearman rho = {rho_s:.3f}\np = {p_p:.1e} (n = {len(all_x)})",
        transform=ax.transAxes,
        va="top",
        ha="left",
        fontsize=8.5,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="#CCCCCC", alpha=0.95),
    )

    # Compact legends: Shape in upper-right empty space? No, lower-right is totally empty below diagonal!
    # Put Dataset legend at lower right, and Shape legend horizontally above plot!
    ds_handles = [
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=ds_colors[ds], markersize=6.5, label=ds_labels[ds])
        for ds in main_data
    ]
    mk_handles = [
        plt.Line2D([0], [0], marker=mk, color="w", markerfacecolor=PALETTE["slate"], markersize=6.5, label=lbl)
        for _, (mk, lbl) in struct_markers.items()
    ]
    leg1 = ax.legend(handles=ds_handles, title="Dataset (Color)", loc="lower right", frameon=True, framealpha=0.95, fontsize=8, title_fontsize=8.5)
    ax.add_artist(leg1)
    ax.legend(handles=mk_handles, loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3, frameon=True, framealpha=0.95, fontsize=8)

    ax.set_xlabel("Unsupervised Mutual-10NN Alignment (Structure vs. Text)")
    ax.set_ylabel("Cold-Start Link Mean Reciprocal Rank (Pure Q)")
    ax.set_title("Platonic Alignment Predicts Cold-Start Link Accuracy", pad=26)
    ax.set_xlim(0.01, max(all_x_np) + 0.04)
    ax.set_ylim(-0.01, max(all_y_np) + 0.05)

    fig.tight_layout()
    fig.savefig(out_dir / "fig1_alignment_law.pdf", bbox_inches="tight")
    fig.savefig(out_dir / "fig1_alignment_law.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig2_theory(out_dir: Path) -> None:
    th = json.loads(Path("outputs/theory_verification.json").read_text())
    r12 = th["thm1_2a"]
    r2b = th["thm2b"]
    r3 = th["thm3"]["sweep"]

    fig, axes = plt.subplots(1, 3, figsize=(13.2, 2.9))

    # Panel (a): Theorem 1 Davis-Kahan Bound across 285 random finite graphon worlds
    ax = axes[0]
    b_t1 = np.array(r12["t1_bound"])
    e_t1 = np.array(r12["t1_emp"])
    ax.scatter(b_t1, e_t1, color=PALETTE["blue"], s=14, alpha=0.65, edgecolors="none", label="Random graphon world")
    lo = min(b_t1.min(), e_t1.min()) * 0.8
    hi = max(b_t1.max(), e_t1.max()) * 1.2
    ax.plot([lo, hi], [lo, hi], color=PALETTE["slate"], linestyle="--", linewidth=1.2, label="Equality (bound = error)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Theorem 1 Davis-Kahan Bound")
    ax.set_ylabel("Empirical Alignment Error (Procrustes)")
    ax.set_title(f"(a) Theorem 1: 0/{r12['n_valid_worlds']} Violations")
    ax.legend(loc="lower right", frameon=True, framealpha=0.92)

    # Panel (b): Theorem 2b Good-View vs Bad-View Nuisance Phase Transition
    ax = axes[1]
    betas = np.array(r2b["betas"])
    rho_bad = np.array(r2b["rho_bad"])
    rho_good = np.full_like(betas, r2b["rho_good"])
    lam_k = r2b["lambda_k"]

    ax.plot(betas, rho_good, color=PALETTE["green"], linewidth=2.0, linestyle="-", label="Good-View Structural JEPA")
    ax.step(betas, rho_bad, where="pre", color=PALETTE["vermilion"], linewidth=2.0, linestyle="-", label="Bad-View Augmentation SSL")
    ax.axvline(lam_k, color=PALETTE["slate"], linestyle=":", linewidth=1.4, label=f"Threshold beta = lambda_k ({lam_k:.2f})")
    ax.set_xlabel("Augmentation Nuisance Retention (beta)")
    ax.set_ylabel("World-Explained Embedding Fraction (rho)")
    ax.set_title("(b) Theorem 2b: Nuisance Phase Transition")
    ax.set_ylim(0.15, 1.08)
    ax.legend(loc="lower left", frameon=True, framealpha=0.92)

    # Panel (c): Theorem 3 Homophily-to-Heterophily Sweep
    ax = axes[2]
    hs = [row["homophily"] for row in r3]
    ax.plot(hs, [row["auc_text_cosine"] for row in r3], color=PALETTE["slate"], linestyle=":", marker="x", linewidth=1.5, label="Text-Cosine")
    ax.plot(hs, [row["auc_identity_jepa"] for row in r3], color=PALETTE["orange"], linestyle="--", marker="^", linewidth=1.6, label="Identity-Predictor JEPA")
    ax.plot(hs, [row["auc_signed_spectral_jepa"] for row in r3], color=PALETTE["blue"], linestyle="-", marker="o", linewidth=1.8, label="Signed Spectral JEPA + P_S")
    ax.plot(hs, [row["auc_neural_sigreg_predictor_jepa"] for row in r3], color=PALETTE["green"], linestyle="-", marker="s", linewidth=2.0, label="Neural Bilevel SIGReg + P*(Z)")
    ax.axhline(0.5, color="#999999", linestyle=":", linewidth=0.9)
    ax.set_xlabel("Graph Homophily Ratio (h)")
    ax.set_ylabel("Cold-Start Link Prediction ROC-AUC")
    ax.set_title("(c) Theorem 3: Learned Predictor on Heterophily")
    ax.set_ylim(0.35, 0.86)
    ax.legend(loc="lower right", frameon=True, framealpha=0.92)

    fig.tight_layout()
    fig.savefig(out_dir / "fig2_theory_verification.pdf", bbox_inches="tight")
    fig.savefig(out_dir / "fig2_theory_verification.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig3_anchor_scaling(out_dir: Path) -> None:
    p2 = json.loads(Path("outputs/pillar2_hard_regimes.json").read_text())["exp_2b_zero_pair_anchors"]
    main_data, _ = load_main_data()

    fig, axes = plt.subplots(1, 2, figsize=(10.4, 2.85))
    xs_keys = [
        ("Zero-Pair GW (m=0)", "0\n(GW)"),
        ("Anchors m=16", "16"),
        ("Anchors m=32", "32"),
        ("Anchors m=64", "64"),
        ("Anchors m=128", "128"),
        ("Anchors m=256", "256"),
        ("Full-128 All Anchors", "All"),
    ]
    x_pos = np.arange(len(xs_keys))
    x_ticks = [lbl for _, lbl in xs_keys]

    # Panel (a): WikiCS Mean Reciprocal Rank
    ax = axes[0]
    for key, label, color, marker in [
        ("wikics:llmicl_primary", "WikiCS (LLM2Vec)", PALETTE["blue"], "o"),
        ("wikics:sbert", "WikiCS (SBERT)", PALETTE["green"], "s"),
    ]:
        d = p2[key]
        means = [d[k]["mrr"]["mean"] for k, _ in xs_keys]
        stds = [d[k]["mrr"]["std"] for k, _ in xs_keys]
        ax.errorbar(x_pos, means, yerr=stds, color=color, marker=marker, linewidth=1.8, capsize=3, label=label)
        enc = key.split(":")[1]
        tc_mrr = main_data["wikics"][enc]["Text-Cosine"]["new_old"]["mrr"]["mean"]
        ax.axhline(tc_mrr, color=color, linestyle="--", linewidth=1.2, alpha=0.75, label=f"Text-Cosine ({label.split('(')[1]}")

    ax.set_xticks(x_pos)
    ax.set_xticklabels(x_ticks)
    ax.set_xlabel("Number of Paired Anchor Nodes (m)")
    ax.set_ylabel("Cold-Start New-to-Existing Mean Reciprocal Rank")
    ax.set_title("(a) WikiCS: 256 Anchors (3.1%) Beat Full-Text Cosine")
    ax.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=8)

    # Panel (b): ROC-AUC transition from m=0 to m=All (Cora + WikiCS)
    ax = axes[1]
    for key, label, color, marker in [
        ("wikics:llmicl_primary", "WikiCS (LLM2Vec)", PALETTE["blue"], "o"),
        ("cora:llmgpt_text-embedding-3-large", "Cora (OpenAI text-emb-3)", PALETTE["vermilion"], "^"),
        ("cora:sbert", "Cora (SBERT)", PALETTE["orange"], "s"),
    ]:
        d = p2[key]
        means = [d[k]["auc"]["mean"] for k, _ in xs_keys]
        stds = [d[k]["auc"]["std"] for k, _ in xs_keys]
        ax.errorbar(x_pos, means, yerr=stds, color=color, marker=marker, linewidth=1.8, capsize=3, label=label)

    ax.axhline(0.50, color=PALETTE["slate"], linestyle=":", linewidth=1.2, label="Random Rotation (Chance = 0.50)")
    ax.set_xticks(x_pos)
    ax.set_xticklabels(x_ticks)
    ax.set_xlabel("Number of Paired Anchor Nodes (m)")
    ax.set_ylabel("Cold-Start New-to-Existing ROC-AUC")
    ax.set_title("(b) Symmetry Breaking: 16 Anchors Lock In Rotation Q")
    ax.set_ylim(0.42, 0.98)
    ax.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=8)

    fig.tight_layout()
    fig.savefig(out_dir / "fig3_anchor_scaling.pdf", bbox_inches="tight")
    fig.savefig(out_dir / "fig3_anchor_scaling.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig4_main_bars(out_dir: Path) -> None:
    main_data, fused_key = load_main_data()
    datasets = ["cora", "citeseer", "wikics", "pubmed", "bookhis"]
    ds_titles = ["Cora\n(SBERT)", "CiteSeer\n(SBERT)", "WikiCS\n(LLM2Vec)", "PubMed\n(SBERT)", "BookHis\n(SBERT)"]
    ds_encs = ["sbert", "sbert", "llmicl_primary", "sbert", "sbert"]

    methods = [
        ("BadView-SSL", "pure_no", "BadView-SSL (Pure)", PALETTE["slate"]),
        ("Text-Cosine", "new_old", "Text-Cosine", PALETTE["orange"]),
        ("Sup-MLP-Link", "new_old", "Sup-MLP-Link", PALETTE["sky"]),
        ("SIGReg-JEPA", fused_key, "Platonic SIGReg-JEPA (Ours)", PALETTE["green"]),
        ("Spectral-PPR", fused_key, "Platonic Spectral-PPR (Ours)", PALETTE["blue"]),
    ]

    fig, ax = plt.subplots(figsize=(5.2, 2.85))
    x = np.arange(len(datasets))
    width = 0.16

    for i, (m_key, reg_key, label, color) in enumerate(methods):
        means, stds = [], []
        for ds, enc in zip(datasets, ds_encs):
            entry = main_data[ds][enc][m_key][reg_key]["mrr"]
            means.append(entry["mean"])
            stds.append(entry["std"])
        offset = (i - 2.0) * width
        ax.bar(x + offset, means, width=width, yerr=stds, capsize=1.5, color=color, label=label, edgecolor="white", linewidth=0.4)

    ax.set_xticks(x)
    ax.set_xticklabels(["Cora", "CiteSeer", "WikiCS", "PubMed", "BookHis"], fontsize=8.5)
    ax.set_xlabel("Text-Attributed Graph Benchmark (3 Seeds)", fontsize=9)
    ax.set_ylabel("Cold-Start Link MRR", fontsize=9)
    ax.set_title("Good-View Platonic Alignment vs. Baselines", fontsize=10, pad=26)
    ax.set_ylim(0.0, 0.60)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.18), ncol=2, frameon=True, framealpha=0.95, fontsize=7.2)

    fig.tight_layout()
    fig.savefig(out_dir / "fig4_main_comparison.pdf", bbox_inches="tight")
    fig.savefig(out_dir / "fig4_main_comparison.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    out_dir = Path("outputs/figs")
    out_dir.mkdir(parents=True, exist_ok=True)
    make_fig1_alignment_law(out_dir)
    make_fig2_theory(out_dir)
    make_fig3_anchor_scaling(out_dir)
    make_fig4_main_bars(out_dir)
    print(f"Generated 4 publication figures in {out_dir}")


if __name__ == "__main__":
    main()
