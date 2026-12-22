"""Run scripts/run_chrono_arxiv.py on Modal, one GPU container per (method, seed), reading the
arXiv data that scripts/modal_arxiv_prepare.py saved to the pgj-arxiv volume.

    modal run scripts/modal_chrono_arxiv.py::stats                  # split sizes only
    modal run scripts/modal_chrono_arxiv.py::main --methods gate,tower,deal,leap

Merges results into outputs/chrono_arxiv_raw.json; summarize with
    uv run python scripts/run_chrono_arxiv.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parent.parent
REMOTE = "/root/project"
SEEDS = [0, 1, 2]
SCRIPTS = ["run_chrono_arxiv.py", "sigreg_settings.py", "run_gate_ablation_v2.py", "run_gate_ablation.py", "run_two_tower_baseline.py",
           "run_deal_comparison.py", "deal_baseline.py", "run_leap_comparison.py", "leap_baseline.py", "run_calibrated_fusion.py",
           "run_degree_breakdown.py", "run_degree_matched_negatives.py"]

image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_sync(str(ROOT))
    .env({"HF_HUB_OFFLINE": "1", "ARXIV_NPZ": "/vol/arxiv_chrono.npz"})
    .workdir(REMOTE)
    .add_local_python_source("pgj")
)
for script in SCRIPTS:
    image = image.add_local_file(ROOT / "scripts" / script, f"{REMOTE}/scripts/{script}")
volume = modal.Volume.from_name("pgj-arxiv")
app = modal.App("pgj-chrono-arxiv", image=image)


@app.function(gpu="L4", cpu=8.0, memory=65536, timeout=12 * 3600, volumes={"/vol": volume})
def run_one(method: str, seed: int) -> dict:
    sys.path.insert(0, REMOTE)
    from scripts import run_chrono_arxiv as ca

    return ca.run(method, seed)


@app.function(cpu=4.0, memory=32768, timeout=3600, volumes={"/vol": volume})
def split_stats() -> dict:
    sys.path.insert(0, REMOTE)
    from scripts import run_chrono_arxiv as ca

    return ca.split_stats()


@app.local_entrypoint()
def stats() -> None:
    print(split_stats.remote())


@app.local_entrypoint()
def main(methods: str = "gate,tower,deal,leap") -> None:
    chosen = methods.split(",")
    out = ROOT / "outputs/chrono_arxiv_raw.json"
    raw: dict = json.loads(out.read_text()) if out.exists() else {}
    raw["split"] = split_stats.remote()
    print("split", raw["split"], flush=True)
    jobs = [(m, s) for m in chosen for s in SEEDS]
    results: dict[str, list] = {m: [] for m in chosen}
    for (m, _), r in zip(jobs, run_one.starmap(jobs, order_outputs=True, return_exceptions=True)):
        if isinstance(r, Exception):
            print(f"{m} failed: {r!r}", flush=True)
            continue
        results[m].append(r)
    for m, rs in results.items():
        if len(rs) == len(SEEDS):
            raw[m] = rs
        else:
            print(f"{m}: only {len(rs)} of {len(SEEDS)} seeds finished; not saved", flush=True)
    out.write_text(json.dumps(raw))
    print(f"saved {[m for m in chosen if m in raw]} to {out}", flush=True)
