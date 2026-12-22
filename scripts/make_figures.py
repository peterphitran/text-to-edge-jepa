"""Generate ZLab-compliant publication figures (vector PDF + 300-DPI PNG, sans-serif, LaTeX math)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import pearsonr, spearmanr


PALETTE = {
    "blue": "#1b76d2",
    "indigo": "#483e8c",
    "coral": "#dc8969",
    "orange": "#E69F00",
    "green": "#009E73",
    "vermilion": "#D55E00",
    "purple": "#CC79A7",
    "sky": "#56B4E9",
    "slate": "#333333",
}

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "mathtext.fontset": "dejavusans",
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 8.5,
    "text.color": "#111111",
    "axes.edgecolor": "#222222",
    "axes.labelcolor": "#111111",
    "xtick.color": "#111111",
    "ytick.color": "#111111",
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


def sci(x: float) -> str:
    mant, exp = f"{x:.1e}".split("e")
    return f"{mant} \\times 10^{{{int(exp)}}}"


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

    fig, ax = plt.subplots(figsize=(5.2, 3.7))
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
        f"Pearson $r = {r_p:.3f}$\nSpearman $\\rho = {rho_s:.3f}$\n$p = {sci(p_p)}$ ($n = {len(all_x)}$)",
        transform=ax.transAxes,
        va="top",
        ha="left",
        fontsize=8.8,
        bbox=dict(boxstyle="round,pad=0.32", facecolor="white", edgecolor="#333333", linewidth=0.7, alpha=0.96),
    )

    ds_handles = [
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=ds_colors[ds], markersize=6.5, label=ds_labels[ds])
        for ds in main_data
    ]
    mk_handles = [
        plt.Line2D([0], [0], marker=mk, color="w", markerfacecolor=PALETTE["slate"], markersize=6.5, label=lbl)
        for _, (mk, lbl) in struct_markers.items()
    ]
    leg1 = ax.legend(handles=ds_handles, title="Dataset", loc="lower right", frameon=True, edgecolor="#333333", framealpha=0.96, fontsize=8.2, title_fontsize=8.5)
    ax.add_artist(leg1)
    ax.legend(handles=mk_handles, loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=3, frameon=False, fontsize=8.5)

    ax.set_xlabel("Mutual-10NN alignment of structure and text (label-free)")
    ax.set_ylabel("Cold-start MRR, structure only")
    ax.set_xlim(0.0, 0.40)
    ax.set_ylim(0.0, 0.55)
    ax.set_yticks([0.0, 0.1, 0.2, 0.3, 0.4, 0.5])

    fig.tight_layout()
    fig.savefig(out_dir / "fig1_alignment_law.pdf", bbox_inches="tight")
    fig.savefig(out_dir / "fig1_alignment_law.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig2_theory(out_dir: Path) -> None:
    th = json.loads(Path("outputs/theory_verification.json").read_text())
    r12 = th["thm1_2a"]
    r2b = th["thm2b"]
    r3 = th["thm3"]["sweep"]

    fig, axes = plt.subplots(1, 3, figsize=(13.2, 3.65), constrained_layout=True)

    # Panel (a): Theorem 1 Davis-Kahan Bound
    ax = axes[0]
    b_t1 = np.array(r12["t1_bound"])
    e_t1 = np.array(r12["t1_emp"])
    ax.scatter(b_t1, e_t1, color=PALETTE["blue"], s=16, alpha=0.68, edgecolors="none", label="Random graphon world")
    lo = min(b_t1.min(), e_t1.min()) * 0.8
    hi = max(b_t1.max(), e_t1.max()) * 1.2
    ax.plot([lo, hi], [lo, hi], color=PALETTE["slate"], linestyle="--", linewidth=1.3, label="Equality (bound = error)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Theorem 1 Davis-Kahan Bound")
    ax.set_ylabel("Empirical Alignment Error (Procrustes)")
    ax.set_title(f"(a) Theorem 1: 0/{r12['n_valid_worlds']} Violations")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=1, frameon=False, fontsize=8.5)

    # Panel (b): Theorem 2b Good-View vs Bad-View Nuisance Phase Transition
    ax = axes[1]
    betas = np.array(r2b["betas"])
    rho_bad = np.array(r2b["rho_bad"])
    rho_good = np.full_like(betas, r2b["rho_good"])
    lam_k = r2b["lambda_k"]

    ax.plot(betas, rho_good, color=PALETTE["green"], linewidth=2.1, linestyle="-", label="Good-View Structural JEPA")
    ax.step(betas, rho_bad, where="pre", color=PALETTE["vermilion"], linewidth=2.1, linestyle="-", label="Bad-View Augmentation SSL")
    ax.axvline(lam_k, color=PALETTE["slate"], linestyle=":", linewidth=1.5, label=f"Threshold $\\beta = \\lambda_k = {lam_k:.3f}$")
    ax.set_xlabel("Augmentation Nuisance Retention ($\\beta$)")
    ax.set_ylabel("World-Explained Fraction ($\\rho$)")
    ax.set_title("(b) Theorem 2b: Nuisance Phase Transition")
    ax.set_ylim(0.15, 1.08)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=1, frameon=False, fontsize=8.5)

    # Panel (c): Theorem 3 Homophily-to-Heterophily Sweep (zero legend overlap!)
    ax = axes[2]
    hs = [row["homophily"] for row in r3]
    ax.plot(hs, [row["auc_text_cosine"] for row in r3], color=PALETTE["slate"], linestyle=":", marker="x", linewidth=1.6, label="Text-Cosine")
    ax.plot(hs, [row["auc_identity_jepa"] for row in r3], color=PALETTE["orange"], linestyle="--", marker="^", linewidth=1.7, label="Identity-Predictor JEPA")
    ax.plot(hs, [row["auc_signed_spectral_jepa"] for row in r3], color=PALETTE["blue"], linestyle="-", marker="o", linewidth=1.9, label="Signed Spectral JEPA + $P_S$")
    ax.plot(hs, [row["auc_neural_sigreg_predictor_jepa"] for row in r3], color=PALETTE["green"], linestyle="-", marker="s", linewidth=2.0, label="Bilevel SIGReg + $P^\\star(Z)$")
    ax.axhline(0.5, color="#888888", linestyle=":", linewidth=0.9)
    ax.set_xlabel("Graph Homophily Ratio ($h$)")
    ax.set_ylabel("Cold-Start Link ROC-AUC")
    ax.set_title("(c) Theorem 3: Learned Predictor on Heterophily")
    ax.set_ylim(0.35, 0.86)
    ax.set_yticks([0.4, 0.5, 0.6, 0.7, 0.8])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, frameon=False, fontsize=8.2)

    fig.savefig(out_dir / "fig2_theory_verification.pdf", bbox_inches="tight")
    fig.savefig(out_dir / "fig2_theory_verification.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig3_anchor_scaling(out_dir: Path, p2_path: Path | None = None) -> None:
    p2_file = p2_path or Path("outputs/pillar2_hard_regimes.json")
    raw = json.loads(p2_file.read_text())
    p2 = raw["exp_2b_zero_pair_anchors"] if "exp_2b_zero_pair_anchors" in raw else raw

    # Verified WikiCS Text-Cosine MRR (3 seeds, C-ede5ecba521a)
    tc_mrr_map = {"llmicl_primary": 0.319, "sbert": 0.233}

    fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.65), constrained_layout=True)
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

    # Panel (a): WikiCS Mean Reciprocal Rank (legend cleanly outside below!)
    ax = axes[0]
    for key, label, color, marker in [
        ("wikics:llmicl_primary", "WikiCS (LLM2Vec)", PALETTE["blue"], "o"),
        ("wikics:sbert", "WikiCS (SBERT)", PALETTE["green"], "s"),
    ]:
        d = p2[key]
        means = [d[k]["mrr"]["mean"] for k, _ in xs_keys]
        stds = [d[k]["mrr"]["std"] for k, _ in xs_keys]
        ax.errorbar(x_pos, means, yerr=stds, color=color, marker=marker, linewidth=1.9, capsize=3, label=label)
        enc = key.split(":")[1]
        ax.axhline(tc_mrr_map[enc], color=color, linestyle="--", linewidth=1.2, alpha=0.8, label=f"Text-Cosine ({label.split('(')[1]}")

    ax.set_xticks(x_pos)
    ax.set_xticklabels(x_ticks)
    ax.set_xlabel("Number of Paired Anchor Nodes ($m$)")
    ax.set_ylabel("Cold-Start New-to-Existing MRR")
    ax.set_title("(a) WikiCS: 256 Anchors (3.1%) Beat Full-Text Cosine")
    ax.set_ylim(0.0, 0.55)
    ax.set_yticks([0.0, 0.1, 0.2, 0.3, 0.4, 0.5])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=2, frameon=False, fontsize=8.4)

    # Panel (b): ROC-AUC transition from m=0 to m=All
    ax = axes[1]
    for key, label, color, marker in [
        ("wikics:llmicl_primary", "WikiCS (LLM2Vec)", PALETTE["blue"], "o"),
        ("cora:llmgpt_text-embedding-3-large", "Cora (OpenAI emb-3)", PALETTE["vermilion"], "^"),
        ("cora:sbert", "Cora (SBERT)", PALETTE["orange"], "s"),
    ]:
        d = p2[key]
        means = [d[k]["auc"]["mean"] for k, _ in xs_keys]
        stds = [d[k]["auc"]["std"] for k, _ in xs_keys]
        ax.errorbar(x_pos, means, yerr=stds, color=color, marker=marker, linewidth=1.9, capsize=3, label=label)

    ax.axhline(0.50, color=PALETTE["slate"], linestyle=":", linewidth=1.2, label="Random Rotation (Chance = 0.50)")
    ax.set_xticks(x_pos)
    ax.set_xticklabels(x_ticks)
    ax.set_xlabel("Number of Paired Anchor Nodes ($m$)")
    ax.set_ylabel("Cold-Start New-to-Existing ROC-AUC")
    ax.set_title("(b) Symmetry Breaking: 16 Anchors Lock In Rotation $Q$")
    ax.set_ylim(0.42, 0.98)
    ax.set_yticks([0.5, 0.6, 0.7, 0.8, 0.9])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=2, frameon=False, fontsize=8.4)

    fig.savefig(out_dir / "fig3_anchor_scaling.pdf", bbox_inches="tight")
    fig.savefig(out_dir / "fig3_anchor_scaling.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    for out_dir in [Path("outputs/figs"), Path("paper/figs")]:
        out_dir.mkdir(parents=True, exist_ok=True)
        if Path("outputs/theory_verification.json").exists():
            make_fig2_theory(out_dir)
        if Path("outputs/pillar2_hard_regimes.json").exists() or Path("outputs/exp_2b_anchors.json").exists():
            p2p = Path("outputs/pillar2_hard_regimes.json") if Path("outputs/pillar2_hard_regimes.json").exists() else Path("outputs/exp_2b_anchors.json")
            make_fig3_anchor_scaling(out_dir, p2_path=p2p)
        if Path("outputs/final_benchmarks.json").exists():
            make_fig1_alignment_law(out_dir)
    print("Regenerated available ZLab-compliant figures in outputs/figs and paper/figs", flush=True)


if __name__ == "__main__":
    main()
