# Platonic Graph Alignment with JEPAs (`pgj`)

Code and theory notes for **Platonic Graph Alignment with Joint-Embedding Predictive Architectures for Cold-Start Inductive Link Prediction**.

Preprint: [Zenodo (DOI: 10.5281/zenodo.25229679)](https://doi.org/10.5281/zenodo.25229679)

## Overview

Attributed homogeneous graphs expose two separate modalities observing one latent relational world: pure graph topology and node text. Rather than training a joint message-passing GNN with negative edge sampling (which degrades when unseen nodes arrive with zero edges), we train a topology-only good-view Structural JEPA (`Spectral-PPR`, uniform-marginal `SIGReg-JEPA`, or symmetric differentiable bilevel `SIGReg + P*(Z)` for heterophilic graphs) and align it to a frozen text encoder via a closed-form **GCV-Ridge-Polar Stiefel** projection `Q` (`Q Q^T = I_k`, zero manual whitening toggles), paired with zero-leakage Bayesian degree-adaptive score fusion.

## Repository Layout

* `pgj/`: Core library (`data.py`, `struct_jepa.py`, `alignment.py`, `unpaired.py`, `baselines.py`, `metrics.py`, `theory.py`).
* `scripts/`: Reproducible experiment runners (`run_theory_verification.py`, `run_final_benchmarks.py`, `run_updated_benchmarks.py`, `run_pubmed_bookhis_v2.py`, `run_remaining_table1_v2.py`, `run_subspace_and_matched_factorial.py`, `run_pillar2_hard_regimes.py`), figure builders (`make_figures.py`, `plot_v2_results.py`, `plot_full_table1_summary.py`), and LaTeX table exporters (`sync_paper_tables.py`, `export_v2_latex_tables.py`).
* `docs/`: Formal theorem notes (`theory.md`), complete PGJ v2 academic revision pack (`pgj-v2-paper-updates.md`), ready-to-compile LaTeX tables (`tables/`), and writeup (`blog-draft.md`).

## Quick Start

```bash
uv sync
uv run python scripts/run_theory_verification.py
uv run python scripts/run_final_benchmarks.py
uv run python scripts/run_subspace_and_matched_factorial.py
uv run python scripts/run_pillar2_hard_regimes.py
uv run python scripts/export_v2_latex_tables.py
uv run python scripts/plot_full_table1_summary.py
```

## Citation

```bibtex
@misc{tran2026platonicgraphjepa,
  title     = {Platonic Graph Alignment with Joint-Embedding Predictive Architectures for Cold-Start Inductive Link Prediction},
  author    = {Tran, Peter},
  year      = {2026},
  month     = dec,
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25229679},
  url       = {https://doi.org/10.5281/zenodo.25229679}
}
```
