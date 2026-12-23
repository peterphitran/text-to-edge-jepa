"""Run scripts/run_leap_repro.py on Modal, one L4 container per seed; writes outputs/leap_repro.json.

    modal run scripts/modal_leap_repro.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import modal


ROOT = Path(__file__).resolve().parent.parent
REMOTE = "/root/project"
SEEDS = [0, 1, 2]

image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_sync(str(ROOT))
    .workdir(REMOTE)
    .add_local_file(ROOT / "data/pyg_planetoid/PubMed/processed/data.pt", f"{REMOTE}/data/pyg_planetoid/PubMed/processed/data.pt")
    .add_local_python_source("pgj")
    .add_local_file(ROOT / "scripts/run_leap_repro.py", f"{REMOTE}/scripts/run_leap_repro.py")
    .add_local_file(ROOT / "scripts/leap_baseline.py", f"{REMOTE}/scripts/leap_baseline.py")
)
app = modal.App("pgj-leap-repro", image=image)


@app.function(gpu="L4", cpu=4.0, memory=16384, timeout=6 * 3600)
def run_one(seed: int, negatives: str) -> dict:
    sys.path.insert(0, REMOTE)
    from scripts import run_leap_repro as lr

    return lr.run_seed(seed, negatives)


@app.local_entrypoint()
def main() -> None:
    from statistics import mean, pstdev

    jobs = [(s, neg) for neg in ("ours", "released") for s in SEEDS]
    runs = list(run_one.starmap(jobs))
    summary = {"runs": runs, "reported": {"auc": [94.9, 0.6], "ap": [92.8, 0.3]}}
    for neg in ("ours", "released"):
        for k in ("auc", "ap"):
            v = [100 * r[k] for r in runs if r["negatives"] == neg]
            summary[f"{neg} {k}"] = [mean(v), pstdev(v)]
            print(f"{neg} negatives {k}: ours {mean(v):.1f} +- {pstdev(v):.1f}  reported {summary['reported'][k]}")
    (ROOT / "outputs/leap_repro.json").write_text(json.dumps(summary, indent=2))
