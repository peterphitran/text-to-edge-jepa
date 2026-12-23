"""Run scripts/run_review3.py on Modal, one L4 container per (dataset, seed).

    modal run scripts/modal_review3.py::smoke                        # Cora seed 0, all scorers
    modal run scripts/modal_review3.py --datasets cora,citeseer,pubmed,wikics,bookhis,arxiv-2015,arxiv-2016,arxiv-2017

Each finished split is written at once to outputs/review3_raw/<dataset>_seed<k>.json (splits already
there are skipped); summarize with  uv run python scripts/run_review3.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parent.parent
REMOTE = "/root/project"
GRAPHS = ["cora", "citeseer", "pubmed", "wikics", "bookhis"]
SEEDS = [0, 1, 2]
SCRIPTS = ["run_review3.py", "sigreg_settings.py", "run_gate_ablation_v2.py", "run_gate_ablation.py", "run_two_tower_baseline.py",
           "deal_baseline.py", "leap_baseline.py", "run_calibrated_fusion.py", "run_degree_breakdown.py", "run_degree_matched_negatives.py"]

image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_sync(str(ROOT))
    .env({"HF_HUB_OFFLINE": "1", "ARXIV_NPZ": "/vol/arxiv_chrono.npz"})
    .workdir(REMOTE)
)
for ds in GRAPHS:
    for name in ["processed_data", "sbert_x"]:
        for rel in [f"data/raw/{ds}/{name}.pt", f"data/raw/.cache/huggingface/download/{ds}/{name}.pt.metadata"]:
            image = image.add_local_file(ROOT / rel, f"{REMOTE}/{rel}")
image = image.add_local_file(ROOT / "outputs/leap_comparison.json", f"{REMOTE}/outputs/leap_comparison.json")
image = image.add_local_python_source("pgj")
for script in SCRIPTS:
    image = image.add_local_file(ROOT / "scripts" / script, f"{REMOTE}/scripts/{script}")
volume = modal.Volume.from_name("pgj-arxiv")
app = modal.App("pgj-review3", image=image)


@app.function(gpu="L4", cpu=8.0, memory=65536, timeout=20 * 3600, volumes={"/vol": volume})
def run_one(ds: str, seed: int) -> dict:
    sys.path.insert(0, REMOTE)
    from scripts import run_review3 as r3

    res = r3.run_seed(ds, seed, full_val=True)
    out = Path("/vol/review3")  # survives a lost local client: modal volume get pgj-arxiv review3 outputs/
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{ds}_seed{seed}.json").write_text(json.dumps(res))
    volume.commit()
    return res


def save(res: dict) -> Path:
    d = ROOT / "outputs/review3_raw"
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{res['ds']}_seed{res['seed']}.json"
    p.write_text(json.dumps(res))
    return p


@app.local_entrypoint()
def smoke() -> None:
    print("saved", save(run_one.remote("cora", 0)))


@app.local_entrypoint()
def main(datasets: str = "") -> None:
    chosen = datasets.split(",") if datasets else GRAPHS
    done = {p.stem for p in (ROOT / "outputs/review3_raw").glob("*.json")}
    jobs = [(ds, s) for ds in chosen for s in SEEDS if f"{ds}_seed{s}" not in done]
    print(f"{len(jobs)} jobs: {jobs}", flush=True)
    for r in run_one.starmap(jobs, order_outputs=False, return_exceptions=True):
        if isinstance(r, Exception):
            print(f"a job failed: {r!r}", flush=True)
            continue
        print(f"saved {save(r)} ({r['seconds']:.0f}s)", flush=True)


@app.local_entrypoint()
def launch(datasets: str = "") -> None:
    """Submit every missing split and exit; with `modal run --detach` the jobs keep running and save to the
    volume (modal volume get pgj-arxiv review3 <dir>), so they do not depend on this client staying alive."""
    chosen = datasets.split(",") if datasets else GRAPHS
    done = {p.stem for p in (ROOT / "outputs/review3_raw").glob("*.json")}
    jobs = [(ds, s) for ds in chosen for s in SEEDS if f"{ds}_seed{s}" not in done]
    for ds, s in jobs:
        print("spawned", ds, s, run_one.spawn(ds, s).object_id, flush=True)
