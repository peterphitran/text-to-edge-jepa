"""Generate ZLab-compliant Page 1-2 conceptual teaser diagram (vector PDF + PNG + SVG) for PGJ v2."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
import qualia

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "mathtext.fontset": "dejavusans",
    "text.color": "#111111",
    "figure.dpi": 180,
})


def _box(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    facecolor: str = "#FFFFFF",
    edgecolor: str = "#111111",
    textcolor: str = "#111111",
    fontsize: float = 9.0,
    lw: float = 1.0,
    ls: str = "-",
) -> None:
    rect = Rectangle(
        (x, y), w, h,
        facecolor=facecolor, edgecolor=edgecolor,
        linewidth=lw, linestyle=ls, zorder=2,
    )
    ax.add_patch(rect)
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center",
        fontsize=fontsize, color=textcolor,
        linespacing=1.22, zorder=3,
    )


def _arrow(ax: plt.Axes, x0: float, y0: float, x1: float, y1: float, color: str = "#111111", lw: float = 1.15) -> None:
    arr = FancyArrowPatch(
        (x0, y0), (x1, y1),
        arrowstyle="-|>,head_length=5.5,head_width=3.2",
        color=color, linewidth=lw,
        shrinkA=1.5, shrinkB=1.5,
        mutation_scale=1.0, zorder=4,
    )
    ax.add_patch(arr)


def make_teaser(out_paths: list[Path]) -> None:
    # Full ICML textwidth (~6.75in); draw at 11.4 x 3.85 so fonts render cleanly near 8.5-9.5pt
    fig, ax = plt.subplots(figsize=(11.4, 3.85))
    ax.set_xlim(0.0, 11.4)
    ax.set_ylim(0.0, 3.85)
    ax.axis("off")

    # =========================================================================
    # LEFT PANEL (a): Prior Bad-View SSL & Message Passing (x in [0.1, 3.55])
    # =========================================================================
    ax.add_patch(Rectangle((0.08, 0.12), 3.42, 3.58, facecolor="#FDF6F4", edgecolor="#111111", linewidth=0.95, zorder=1))
    ax.text(1.79, 3.51, "(a) Prior Bad-View SSL & GNNs", ha="center", va="center", fontsize=10.2, color="#111111", zorder=3)

    # Top: single node u -> two corruptions
    _box(ax, 1.04, 2.78, 1.50, 0.50, "Observed node $u$\n(edges + text)", facecolor="#FFFFFF", edgecolor="#111111", fontsize=8.6)
    _box(ax, 0.24, 1.88, 1.38, 0.50, "Corruption $\\tilde{G}_1(u)$\n(edge/feat drop)", facecolor="#FAE4DC", edgecolor="#111111", fontsize=8.3)
    _box(ax, 1.96, 1.88, 1.38, 0.50, "Corruption $\\tilde{G}_2(u)$\n(edge/feat drop)", facecolor="#FAE4DC", edgecolor="#111111", fontsize=8.3)
    _arrow(ax, 1.45, 2.78, 0.93, 2.38)
    _arrow(ax, 2.13, 2.78, 2.65, 2.38)

    # Middle: shared nuisance leak
    _box(ax, 0.34, 1.04, 2.90, 0.48, "Same-node views retain local nuisance $\\nu_u$\n(floor $\\sqrt{2 k_{\\mathrm{nuis}}}$ when $\\beta_\\nu > \\lambda_k$)", facecolor="#F5CFC2", edgecolor="#111111", fontsize=8.2)
    _arrow(ax, 0.93, 1.88, 1.35, 1.52)
    _arrow(ax, 2.65, 1.88, 2.23, 1.52)

    # Bottom: cold-start failure
    _box(ax, 0.34, 0.26, 2.90, 0.48, "Zero-edge query $v$: GNN vanishes\n(WikiCS: GraphSAGE 0.110, BadView 0.045)", facecolor="#FFFFFF", edgecolor="#B84A27", textcolor="#8C2D12", fontsize=8.1, lw=1.1)
    _arrow(ax, 1.79, 1.04, 1.79, 0.74, color="#8C2D12")

    # =========================================================================
    # RIGHT PANEL (b): Platonic Graph Alignment (PGJ v2) (x in [3.75, 11.32])
    # =========================================================================
    ax.add_patch(Rectangle((3.74, 0.12), 7.58, 3.58, facecolor="#F5F8FC", edgecolor="#111111", linewidth=0.95, zorder=1))
    ax.text(7.53, 3.51, "(b) Platonic Graph Alignment (PGJ v2): Decoupled Good Views + One Orthogonal Map $Q$", ha="center", va="center", fontsize=10.2, color="#111111", zorder=3)

    # --- Modality 1 (Top Track): Topology-Only Good-View JEPA ---
    _box(ax, 3.92, 2.40, 1.88, 0.84, "Topology Modality $S$\nDistinct PPR pairs $(u, v)$\n(zero text, zero negatives)", facecolor="#E8F1FB", edgecolor="#111111", fontsize=8.3)
    _box(ax, 6.14, 2.40, 2.16, 0.84, "Stage 1: Structural JEPA\nUniform-node SIGReg / PPR\n+ signed $P_S$ (heterophily)", facecolor="#483E8C", edgecolor="#111111", textcolor="#FFFFFF", fontsize=8.3)
    _arrow(ax, 5.80, 2.82, 6.14, 2.82)

    # --- Modality 2 (Bottom Track): Frozen Text Encoder ---
    _box(ax, 3.92, 1.18, 1.88, 0.84, "Text Modality $T$\nNode text $x_u$\n(zero observed edges)", facecolor="#E8F1FB", edgecolor="#111111", fontsize=8.3)
    _box(ax, 6.14, 1.18, 2.16, 0.84, "Frozen Text Encoder $f_T$\nSBERT, RoBERTa, OpenAI-3,\nLLM2Vec, or BoW/FastText", facecolor="#1B76D2", edgecolor="#111111", textcolor="#FFFFFF", fontsize=8.3)
    _arrow(ax, 5.80, 1.60, 6.14, 1.60)

    # --- Stage 2: Closed-Form GCV-Ridge-Polar Stiefel Alignment ---
    _box(ax, 8.66, 1.72, 2.46, 0.98, "Stage 2: GCV-Ridge-Polar $Q$\nClosed-form anchor $\\lambda^\\star$ (GCV)\nPolar SVD: $Q Q^\\top = I_k$\n(zero manual whitening flags)", facecolor="#FFFFFF", edgecolor="#111111", fontsize=8.2, lw=1.15)
    _arrow(ax, 8.30, 2.74, 8.66, 2.38)
    _arrow(ax, 8.30, 1.68, 8.66, 2.04)

    # --- Stage 3: Zero-Edge Cold-Start Inference Strip (Bottom) ---
    _box(ax, 3.92, 0.26, 4.38, 0.64, "Stage 3: Zero-Edge Cold-Start Inference ($v \\in V_{\\mathrm{test}}$)\nProject $\\hat{s}_v = \\mathrm{norm}(Q(f_T(x_v)-\\mu_T))$; score $\\langle P_S s_u, \\hat{s}_v \\rangle$ + degree Bayes fusion", facecolor="#E5F5EE", edgecolor="#111111", fontsize=8.2)
    _box(ax, 8.66, 0.26, 2.46, 0.64, "64/64 v2 gains across 5 TAGs\nWikiCS 0.564 | BookHis 0.511\nWebKB +39% to +69% MRR", facecolor="#FFFFFF", edgecolor="#007A5A", textcolor="#00523C", fontsize=8.1, lw=1.15)

    # Clean logical flow: Stage 2 (Q) -> Stage 3 (Inference) -> Verified Results
    ax.plot([9.25, 9.25, 7.60], [1.72, 1.06, 1.06], color="#111111", linewidth=1.15, zorder=4)
    _arrow(ax, 7.60, 1.06, 7.60, 0.90)
    _arrow(ax, 8.30, 0.58, 8.66, 0.58, color="#00523C")

    fig.tight_layout(pad=0.2)
    for p in out_paths:
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.suffix == ".svg":
            qualia.save_figure(fig, p)
        elif p.suffix == ".pdf":
            fig.savefig(p, bbox_inches="tight")
        else:
            fig.savefig(p, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    make_teaser([
        Path("paper/figs/fig0_teaser.pdf"),
        Path("paper/figs/fig0_teaser.png"),
        Path("outputs/figures/fig0_teaser.svg"),
    ])
    print("Generated conceptual teaser diagram in paper/figs/fig0_teaser.{pdf,png}", flush=True)


if __name__ == "__main__":
    main()
