"""Generate unified 5-TAG (all 16 configs) + WebKB summary figure directly from Qualia table C-ede5ecba521a."""

from __future__ import annotations

import asyncio
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import qualia
from qualia import colors


async def load_rows() -> list[dict]:
    snap = await qualia.table(table_id="C-ede5ecba521a").read()
    return snap["rows"]


def _lookup(rows: list[dict], dataset: str, encoder: str, method: str) -> tuple[float, float]:
    for r in rows:
        if r["dataset"] == dataset and r["encoder"] == encoder and r["method"] == method:
            return float(r["mrr"]), float(r["mrr_std"])
    raise KeyError(f"Missing row: {dataset} | {encoder} | {method}")


def make_figure(rows: list[dict], fig_dir: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(13.8, 5.2), constrained_layout=True)

    # ------------------------------------------------------------------
    # Panel (a): All 5 TAGs headline Bayes MRR (strongest encoder each)
    # ------------------------------------------------------------------
    ax = axes[0]
    headline = [
        ("CORA", "llmgpt_text-embedding-3-large", "Cora\n(OpenAI-3)"),
        ("CITESEER", "llmgpt_text-embedding-3-large", "CiteSeer\n(OpenAI-3)"),
        ("WIKICS", "llmicl_primary", "WikiCS\n(LLM2Vec)"),
        ("PUBMED", "roberta", "PubMed\n(RoBERTa)"),
        ("BOOKHIS", "roberta", "BookHis\n(RoBERTa)"),
    ]
    methods_a = [
        ("Text-Cosine", "Text-Cosine", colors.theme_gray),
        ("SIGReg-JEPA v1 [Bayes]", "SIGReg v1", colors.theme_orange),
        ("SIGReg-JEPA v2 (Unif+GCV-RP) [Bayes]", "SIGReg v2", colors.theme_blue),
        ("Spectral-PPR v2 (GCV-RP) [Bayes]", "Spectral-PPR v2", colors.theme_green),
    ]
    x = np.arange(len(headline))
    w = 0.19
    for i, (m_key, label, col) in enumerate(methods_a):
        vals = [_lookup(rows, ds, enc, m_key) for ds, enc, _ in headline]
        means = [v[0] for v in vals]
        stds = [v[1] for v in vals]
        ax.bar(x + (i - 1.5) * w, means, width=w, yerr=stds, capsize=2.0, label=label, color=col, alpha=0.92)
    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, _, lbl in headline], fontsize=8.3)
    ax.set_ylabel("Cold-Start Link MRR (Bayes)")
    ax.set_ylim(0.0, 0.62)
    ax.set_title("(a) Five Text-Attributed Graphs (Best Encoder)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=False, fontsize=8.3)
    ax.grid(axis="y", alpha=0.3)

    # ------------------------------------------------------------------
    # Panel (b): Pure Cold-Start MRR jump v1 -> v2 across all 16 configs
    # ------------------------------------------------------------------
    ax = axes[1]
    all_16 = [
        ("WIKICS", "llmicl_primary", "WikiCS · LLM2Vec"),
        ("WIKICS", "llmgpt_text-embedding-3-large", "WikiCS · OpenAI-3"),
        ("WIKICS", "roberta", "WikiCS · RoBERTa"),
        ("WIKICS", "sbert", "WikiCS · SBERT"),
        ("CORA", "llmgpt_text-embedding-3-large", "Cora · OpenAI-3"),
        ("CORA", "roberta", "Cora · RoBERTa"),
        ("CORA", "sbert", "Cora · SBERT"),
        ("CITESEER", "llmgpt_text-embedding-3-large", "CiteSeer · OpenAI-3"),
        ("CITESEER", "roberta", "CiteSeer · RoBERTa"),
        ("CITESEER", "sbert", "CiteSeer · SBERT"),
        ("CITESEER", "llmicl_primary", "CiteSeer · LLM2Vec"),
        ("PUBMED", "llmicl_primary", "PubMed · LLM2Vec"),
        ("PUBMED", "roberta", "PubMed · RoBERTa"),
        ("PUBMED", "sbert", "PubMed · SBERT"),
        ("BOOKHIS", "roberta", "BookHis · RoBERTa"),
        ("BOOKHIS", "sbert", "BookHis · SBERT"),
    ]
    y = np.arange(len(all_16))
    v1_means = [_lookup(rows, ds, enc, "SIGReg-JEPA v1 [Pure]")[0] for ds, enc, _ in all_16]
    v2_means = [_lookup(rows, ds, enc, "SIGReg-JEPA v2 (Unif+GCV-RP) [Pure]")[0] for ds, enc, _ in all_16]

    for yi, m1, m2 in zip(y, v1_means, v2_means):
        ax.plot([m1, m2], [yi, yi], color=colors.theme_blue, linewidth=1.9, alpha=0.75, zorder=2)
    ax.scatter(v1_means, y, color=colors.theme_orange, s=36, label="SIGReg v1 (Pure Q)", zorder=3)
    ax.scatter(v2_means, y, color=colors.theme_blue, s=40, marker="D", label="SIGReg v2 (Unif+GCV-RP)", zorder=4)

    for yi, m1, m2 in zip(y, v1_means, v2_means):
        ax.text(m2 + 0.008, yi, f"+{m2 - m1:.3f}", va="center", ha="left", fontsize=7.9, color=colors.theme_blue)

    ax.set_yticks(y)
    ax.set_yticklabels([lbl for _, _, lbl in all_16], fontsize=8.3)
    ax.invert_yaxis()
    ax.set_xlabel("Pure Cold-Start Link MRR (Q only)")
    ax.set_xlim(0.20, 0.61)
    ax.set_title("(b) Pure Alignment Gain (All 16 Configs)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=False, fontsize=8.2)
    ax.grid(axis="x", alpha=0.3)

    # ------------------------------------------------------------------
    # Panel (c): Heterophilic WebKB (5 seeds, MRR)
    # ------------------------------------------------------------------
    ax = axes[2]
    webkb = [
        ("WebKB-Wisconsin", "Wisconsin"),
        ("WebKB-Cornell", "Cornell"),
        ("WebKB-Texas", "Texas"),
    ]
    methods_c = [
        ("Text-Cosine", "Text-Cosine", colors.theme_gray),
        ("Signed+P_S v1 [Pure]", "Signed+P_S v1", colors.theme_orange),
        ("Bilevel+P* v2 (Sym+GCV-RP) [Bayes]", "Bilevel v2 (Bayes)", colors.theme_cyan),
        ("Signed+P_S v2 (GCV-RP) [Bayes]", "Signed+P_S v2 (Bayes)", colors.theme_blue),
    ]
    xc = np.arange(len(webkb))
    wc = 0.19
    for i, (m_key, label, col) in enumerate(methods_c):
        vals = [_lookup(rows, ds, "BoW-1703", m_key) for ds, _ in webkb]
        means = [v[0] for v in vals]
        stds = [v[1] for v in vals]
        ax.bar(xc + (i - 1.5) * wc, means, width=wc, yerr=stds, capsize=2.2, label=label, color=col, alpha=0.92)
    ax.set_xticks(xc)
    ax.set_xticklabels([lbl for _, lbl in webkb], fontsize=8.6)
    ax.set_ylabel("Cold-Start Link MRR (5 Seeds)")
    ax.set_ylim(0.0, 0.45)
    ax.set_title("(c) Heterophilic WebKB Graphs")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=False, fontsize=8.2)
    ax.grid(axis="y", alpha=0.3)

    qualia.style(fig)
    qualia.save_figure(fig, fig_dir / "pgj_v2_full_summary.svg")
    fig.savefig(fig_dir / "pgj_v2_full_summary.png", dpi=180, bbox_inches="tight")
    paper_figs = Path("paper/figs")
    if paper_figs.exists():
        fig.savefig(paper_figs / "fig4_main_comparison.pdf", bbox_inches="tight")
        fig.savefig(paper_figs / "fig4_main_comparison.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


async def main() -> None:
    rows = await load_rows()
    fig_dir = Path("outputs/figures")
    fig_dir.mkdir(parents=True, exist_ok=True)
    make_figure(rows, fig_dir)
    print(f"Saved complete 16-config 5-TAG summary figure to {fig_dir / 'pgj_v2_full_summary.svg'}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
