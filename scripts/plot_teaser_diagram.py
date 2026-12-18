"""Generate a minimalist ZLab/DyT/MoCo-style conceptual teaser figure (vector PDF + PNG + SVG) for PGJ v2."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch
import qualia

# Exact ZLab Figure Guide colors (DyT / Figure Guide recommended palette)
INDIGO = "#483e8c"
BLUE = "#1b76d2"
CORAL = "#dc8969"
BLACK = "#111111"
MUTED = "#444444"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "mathtext.fontset": "stixsans",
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
    # LEFT: (a) Bad-View Graph SSL (x in [0.2, 3.85])
    # =========================================================================
    ax.text(2.00, 3.42, "(a) Bad-View Graph SSL", ha="center", va="center", fontsize=11.8, color=BLACK)

    # Bottom: two corruptions of the SAME node u
    _draw_mini_graph(ax, 1.10, 0.68, scale=0.95, highlight={1: CORAL}, dropped_edges={(0, 1), (2, 4)}, node_labels={1: "$u$"})
    _draw_mini_graph(ax, 2.90, 0.68, scale=0.95, highlight={1: CORAL}, dropped_edges={(1, 2), (0, 3)}, node_labels={1: "$u$"})
    ax.text(1.10, 0.20, "corrupted $\\tilde{G}_1(u)$", ha="center", va="center", fontsize=9.4, color=BLACK)
    ax.text(2.90, 0.20, "corrupted $\\tilde{G}_2(u)$", ha="center", va="center", fontsize=9.4, color=BLACK)

    # Middle: tight DyT-style GNN encoder boxes
    _pill(ax, 1.10, 1.56, 1.30, 0.38, "GNN encoder", facecolor=BLUE, fontsize=10.2)
    _pill(ax, 2.90, 1.56, 1.30, 0.38, "GNN encoder", facecolor=BLUE, fontsize=10.2)
    _arrow(ax, 1.10, 1.02, 1.10, 1.34)
    _arrow(ax, 2.90, 1.02, 2.90, 1.34)

    # Representations
    ax.text(1.10, 2.24, "$h_1(u)$", ha="center", va="center", fontsize=11.5, color=BLACK)
    ax.text(2.90, 2.24, "$h_2(u)$", ha="center", va="center", fontsize=11.5, color=BLACK)
    _arrow(ax, 1.10, 1.78, 1.10, 2.08)
    _arrow(ax, 2.90, 1.78, 2.90, 2.08)

    # Top: same-node invariance (arrows cleanly meet below label; failure note cleanly above!)
    ax.text(2.00, 2.74, "same-node invariance", ha="center", va="center", fontsize=10.4, color=BLACK)
    ax.text(2.00, 3.04, "retains nuisance $\\nu_u$  |  vanishes at $d_v = 0$", ha="center", va="center", fontsize=8.8, color="#9A3B1E")
    _arrow(ax, 1.32, 2.38, 1.66, 2.62)
    _arrow(ax, 2.68, 2.38, 2.34, 2.62)

    # Clean single vertical divider (Wanda Fig. 1 style)
    ax.plot([4.15, 4.15], [0.16, 3.44], color="#CCCCCC", linewidth=0.95, zorder=1)

    # =========================================================================
    # RIGHT: (b) Platonic Graph Alignment (PGJ v2) (x in [4.45, 10.05])
    # =========================================================================
    ax.text(7.25, 3.42, "(b) Platonic Graph Alignment (PGJ v2)", ha="center", va="center", fontsize=11.8, color=BLACK)

    # --- Track 1: Topology Modality (Good Views over distinct linked nodes) ---
    _draw_mini_graph(ax, 5.45, 0.68, scale=0.98, highlight={0: INDIGO, 2: INDIGO}, node_labels={0: "$u$", 2: "$v$"})
    ax.text(5.45, 0.20, "distinct PPR pairs $(u, v)$", ha="center", va="center", fontsize=9.4, color=BLACK)

    _pill(ax, 5.45, 1.56, 1.50, 0.38, "Structural JEPA", facecolor=INDIGO, fontsize=10.2)
    _arrow(ax, 5.45, 1.02, 5.45, 1.34)

    ax.text(5.45, 2.30, "$s_u$", ha="center", va="center", fontsize=12.5, color=BLACK)
    _arrow(ax, 5.45, 1.78, 5.45, 2.13)

    # --- Track 2: Frozen Text Modality (Unseen Zero-Edge Node v) ---
    doc = FancyBboxPatch(
        (8.50, 0.44), 1.10, 0.48,
        boxstyle="round,pad=0.02,rounding_size=0.05",
        facecolor="#FFFFFF", edgecolor=BLACK, linewidth=1.0, zorder=3,
    )
    ax.add_patch(doc)
    for dy, wline in [(0.78, 0.80), (0.67, 0.86), (0.56, 0.62)]:
        ax.plot([8.62, 8.62 + wline], [dy, dy], color=MUTED, linewidth=1.15, zorder=4)
    ax.text(9.05, 0.20, "cold-start text $x_v$ ($d_v = 0$)", ha="center", va="center", fontsize=9.4, color=BLACK)

    _pill(ax, 9.05, 1.56, 1.50, 0.38, "Frozen Text LM", facecolor=BLUE, fontsize=10.2)
    _arrow(ax, 9.05, 0.96, 9.05, 1.34)

    ax.text(9.05, 2.30, "$t_v$", ha="center", va="center", fontsize=12.5, color=BLACK)
    _arrow(ax, 9.05, 1.78, 9.05, 2.13)

    # --- Center Bridge: One Closed-Form Orthogonal Projection Q ---
    _pill(ax, 7.25, 2.30, 1.44, 0.38, "Orthogonal $Q$", facecolor=CORAL, fontsize=10.3)
    ax.text(7.25, 1.94, "GCV-Ridge-Polar ($Q Q^\\top = I_k$)", ha="center", va="center", fontsize=8.5, color=MUTED)

    # Clean short arrows: t_v -> Q -> score with P_S s_u
    _arrow(ax, 8.84, 2.30, 8.01, 2.30)
    _arrow(ax, 7.25, 2.52, 7.25, 2.82)
    _arrow(ax, 5.66, 2.40, 6.26, 2.82)

    # Top: cold-start link score
    ax.text(7.25, 2.98, "$\\langle P_S s_u,\\, Q t_v \\rangle$  +  degree Bayes fusion", ha="center", va="center", fontsize=10.6, color=BLACK)

    fig.tight_layout(pad=0.14)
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
    print("Generated polished ZLab-style teaser figure in paper/figs/fig0_teaser.{pdf,png}", flush=True)


if __name__ == "__main__":
    main()
