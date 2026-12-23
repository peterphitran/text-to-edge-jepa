"""Generate a minimalist ZLab/DyT/MoCo-style conceptual teaser figure (vector PDF + PNG + SVG) for PGJ, centered on degree-adaptive fusion."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch
import numpy as np

# Exact ZLab Figure Guide colors (DyT / Figure Guide recommended palette)
INDIGO = "#483e8c"
BLUE = "#1b76d2"
CORAL = "#dc8969"
BLACK = "#111111"
MUTED = "#444444"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "mathtext.fontset": "custom",
    "mathtext.rm": "Arial",
    "mathtext.it": "Arial:italic",
    "mathtext.bf": "Arial:bold",
    "text.color": BLACK,
    "figure.dpi": 200,
})


def _pill(
    ax: plt.Axes,
    cx: float,
    cy: float,
    w: float,
    h: float,
    label: str,
    facecolor: str,
    textcolor: str = "#FFFFFF",
    fontsize: float = 10.5,
) -> None:
    """Tight DyT-style rounded box with thin pure-black border."""
    box = FancyBboxPatch(
        (cx - w / 2, cy - h / 2),
        w, h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor=facecolor,
        edgecolor=BLACK,
        linewidth=1.05,
        zorder=4,
    )
    ax.add_patch(box)
    ax.text(
        cx, cy, label,
        ha="center", va="center",
        fontsize=fontsize, color=textcolor,
        linespacing=1.1, zorder=5,
    )


def _arrow(
    ax: plt.Axes,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    color: str = BLACK,
    lw: float = 1.25,
    rad: float = 0.0,
) -> None:
    arr = FancyArrowPatch(
        (x0, y0), (x1, y1),
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>,head_length=5.5,head_width=3.0",
        color=color,
        linewidth=lw,
        shrinkA=2.0,
        shrinkB=2.0,
        zorder=3,
    )
    ax.add_patch(arr)


def _draw_mini_graph(
    ax: plt.Axes,
    ox: float,
    oy: float,
    scale: float = 1.0,
    highlight: dict[int, str] | None = None,
    dropped_edges: set[tuple[int, int]] | None = None,
    node_labels: dict[int, str] | None = None,
) -> None:
    """Draw a clean 5-node miniature graph."""
    coords = {
        0: (ox - 0.36 * scale, oy + 0.06 * scale),
        1: (ox - 0.04 * scale, oy + 0.24 * scale),
        2: (ox + 0.34 * scale, oy + 0.10 * scale),
        3: (ox - 0.18 * scale, oy - 0.22 * scale),
        4: (ox + 0.20 * scale, oy - 0.22 * scale),
    }
    edges = [(0, 1), (1, 2), (0, 3), (1, 3), (2, 4), (3, 4)]
    dropped = dropped_edges or set()
    hl = highlight or {}
    lbls = node_labels or {}

    for i, j in edges:
        x0, y0 = coords[i]
        x1, y1 = coords[j]
        if (i, j) in dropped or (j, i) in dropped:
            ax.plot([x0, x1], [y0, y1], color="#B0B0B0", linestyle=":", linewidth=1.0, zorder=2)
        else:
            ax.plot([x0, x1], [y0, y1], color=BLACK, linestyle="-", linewidth=1.15, zorder=2)

    r = 0.098 * scale
    for idx, (nx, ny) in coords.items():
        fc = hl.get(idx, "#FFFFFF")
        tc = "#FFFFFF" if idx in hl else BLACK
        ax.add_patch(Circle((nx, ny), r, facecolor=fc, edgecolor=BLACK, linewidth=1.0, zorder=4))
        if idx in lbls:
            ax.text(nx, ny, lbls[idx], ha="center", va="center", fontsize=8.8, color=tc, zorder=5)


def make_teaser(out_paths: list[Path]) -> None:
    fig, ax = plt.subplots(figsize=(10.2, 3.60))
    ax.set_xlim(0.0, 10.2)
    ax.set_ylim(0.0, 3.60)
    ax.axis("off")

    # =========================================================================
    # LEFT: (a) the PGJ scoring pipeline (x in [0.15, 6.75])
    # =========================================================================
    ax.text(3.45, 3.46, "(a) Scoring a cold-start link", ha="center", va="center", fontsize=11.8, color=BLACK)

    # Inputs: the observed graph around existing node u, and the texts of u and the new node v
    _draw_mini_graph(ax, 1.25, 0.66, scale=0.98, highlight={0: INDIGO}, node_labels={0: "$u$"})
    ax.text(1.25, 0.17, "observed graph: existing $u$", ha="center", va="center", fontsize=9.2, color=BLACK)
    doc = FancyBboxPatch(
        (5.10, 0.42), 1.10, 0.48,
        boxstyle="round,pad=0.02,rounding_size=0.05",
        facecolor="#FFFFFF", edgecolor=BLACK, linewidth=1.0, zorder=3,
    )
    ax.add_patch(doc)
    for dy, wline in [(0.76, 0.80), (0.65, 0.86), (0.54, 0.62)]:
        ax.plot([5.22, 5.22 + wline], [dy, dy], color=MUTED, linewidth=1.15, zorder=4)
    ax.text(5.65, 0.17, "texts $x_u$, new $x_v$ ($d_v = 0$)", ha="center", va="center", fontsize=9.2, color=BLACK)

    # Encoders
    _pill(ax, 1.25, 1.42, 1.90, 0.42, "Structural encoder\n(JEPA or Spectral-PPR)", facecolor=INDIGO, fontsize=8.4)
    _pill(ax, 5.65, 1.42, 1.50, 0.40, "Frozen Text LM", facecolor=BLUE, fontsize=10.0)
    _arrow(ax, 1.25, 0.98, 1.25, 1.20)
    _arrow(ax, 5.65, 0.94, 5.65, 1.20)

    # Embeddings and the closed-form bridge Q
    ax.text(1.25, 2.00, "$s_u$", ha="center", va="center", fontsize=12.5, color=BLACK)
    ax.text(5.65, 2.00, "$t_u, t_v$", ha="center", va="center", fontsize=12.0, color=BLACK)
    _arrow(ax, 1.25, 1.64, 1.25, 1.86)
    _arrow(ax, 5.65, 1.64, 5.65, 1.86)
    _pill(ax, 3.45, 2.00, 1.36, 0.36, "Orthogonal $Q$", facecolor=CORAL, fontsize=10.0)
    ax.text(3.45, 1.70, "closed-form GCV-Ridge-Polar", ha="center", va="center", fontsize=8.3, color=MUTED)
    _arrow(ax, 5.22, 2.00, 4.17, 2.00)

    # Two calibrated scores
    ax.text(2.30, 2.56, "structure: $\\langle P_S s_u,\\, Q t_v \\rangle$", ha="center", va="center", fontsize=10.0, color=INDIGO)
    ax.text(5.15, 2.56, "text: $\\cos(t_u, t_v)$", ha="center", va="center", fontsize=10.0, color=BLUE)
    _arrow(ax, 1.40, 2.14, 1.80, 2.42)
    _arrow(ax, 3.15, 2.20, 2.80, 2.42)
    _arrow(ax, 5.60, 2.14, 5.35, 2.42)

    # Degree-adaptive fusion, fed by the existing node's observed degree
    _pill(ax, 3.70, 3.06, 4.30, 0.40,
          "$w \\cdot$ structure $+\\ (1 - w) \\cdot$ text,     $w = d_u / (d_u + \\tau_0)$",
          facecolor="#F4EFE6", textcolor=BLACK, fontsize=10.4)
    _arrow(ax, 2.50, 2.70, 2.95, 2.84)
    _arrow(ax, 4.95, 2.70, 4.50, 2.84)
    ax.plot([0.80, 0.18, 0.18], [0.72, 0.72, 3.06], color=BLACK, linestyle="--", linewidth=1.0, zorder=2)
    _arrow(ax, 0.18, 3.06, 1.53, 3.06, color=BLACK, lw=1.0)
    ax.text(0.27, 2.60, "degree $d_u$", ha="left", va="center", fontsize=8.6, color=BLACK, rotation=90)

    # Divider
    ax.plot([6.95, 6.95], [0.16, 3.44], color="#CCCCCC", linewidth=0.95, zorder=1)

    # =========================================================================
    # RIGHT: (b) how much the fused score trusts structure
    # =========================================================================
    ax.text(8.62, 3.46, "(b) Degree-adaptive weight", ha="center", va="center", fontsize=11.8, color=BLACK)
    sub = fig.add_axes([0.735, 0.17, 0.245, 0.62])
    d = np.linspace(0, 30, 301)
    for tau0, lw, alpha in [(1.5, 1.0, 0.45), (8.0, 1.0, 0.45), (3.0, 2.0, 1.0)]:
        sub.plot(d, d / (d + tau0), color=INDIGO, linewidth=lw, alpha=alpha)
    sub.text(19.0, 0.97, "$\\tau_0 = 1.5$", fontsize=7.8, color=MUTED, va="center")
    sub.text(20.5, 0.80, "$\\tau_0 = 3$", fontsize=8.4, color=INDIGO, va="center")
    sub.text(20.5, 0.62, "$\\tau_0 = 8$", fontsize=7.8, color=MUTED, va="center")
    sub.annotate("no edges:\ntext only", xy=(0, 0), xytext=(3.2, 0.10), fontsize=8.2, color=BLUE,
                 arrowprops={"arrowstyle": "-|>", "color": BLUE, "lw": 0.9})
    sub.text(29.5, 0.30, "hubs:\nmostly structure", fontsize=8.2, color=INDIGO, ha="right")
    sub.set_xlim(0, 30)
    sub.set_ylim(0, 1.02)
    sub.set_xlabel("observed degree $d_u$ of existing node", fontsize=8.6)
    sub.set_ylabel("weight on structure $w$", fontsize=8.6)
    sub.tick_params(labelsize=7.8)
    for side in ["top", "right"]:
        sub.spines[side].set_visible(False)

    for p in out_paths:
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.suffix == ".png":
            fig.savefig(p, dpi=300, bbox_inches="tight")
        else:
            fig.savefig(p, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    make_teaser([
        Path("paper/figs/fig0_teaser.pdf"),
        Path("paper/figs/fig0_teaser.png"),
        Path("outputs/figures/fig0_teaser.svg"),
    ])
    print("Generated teaser figure in paper/figs/fig0_teaser.{pdf,png}", flush=True)


if __name__ == "__main__":
    main()
