"""Run scripts/run_calibrated_fusion.py on Modal, one GPU container per (dataset, seed).

    modal run scripts/modal_calibrated_fusion.py           # all datasets and seeds
    modal run scripts/modal_calibrated_fusion.py::smoke    # Cora seed 0 only

Saves per-seed results to outputs/calibrated_fusion_raw.json; then summarize with
    uv run python scripts/run_calibrated_fusion.py --from-raw
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parent.parent
REMOTE = "/root/project"
DATASETS = ["cora", "citeseer", "pubmed", "wikics"]
SEEDS = [0, 1, 2]
SCRIPTS = ["run_calibrated_fusion.py", "run_degree_breakdown.py", "run_degree_matched_negatives.py"]

image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_sync(str(ROOT))
    .env({"HF_HUB_OFFLINE": "1"})
    .workdir(REMOTE)
)
for ds in DATASETS:
    for name in ["processed_data", "sbert_x"]:
        for rel in [f"data/raw/{ds}/{name}.pt", f"data/raw/.cache/huggingface/download/{ds}/{name}.pt.metadata"]:
            image = image.add_local_file(ROOT / rel, f"{REMOTE}/{rel}")
image = image.add_local_python_source("pgj")
for script in SCRIPTS:
    image = image.add_local_file(ROOT / "scripts" / script, f"{REMOTE}/scripts/{script}")

app = modal.App("pgj-calibrated-fusion", image=image)


@app.function(gpu="L4", cpu=4.0, memory=16384, timeout=2 * 3600)
def run_one(ds: str, seed: int) -> dict:
    sys.path.insert(0, REMOTE)
    from scripts import run_calibrated_fusion as cf

    return cf.run_seed(ds, seed)


@app.local_entrypoint()
def smoke() -> None:
    r = run_one.remote("cora", 0)
    print("tau0", r["tau0"])
    for neg, rr in r["rr"].items():
        print(neg, {k: round(sum(v) / len(v), 3) for k, v in rr.items()})


@app.local_entrypoint()
def main() -> None:
    jobs = [(ds, s) for ds in DATASETS for s in SEEDS]
    per_seed: dict[str, list[dict]] = {}
    for (ds, _), r in zip(jobs, run_one.starmap(jobs, order_outputs=True)):
        per_seed.setdefault(ds, []).append(r)
    out = ROOT / "outputs/calibrated_fusion_raw.json"
    out.write_text(json.dumps(per_seed))
    print(f"saved raw per-seed results to {out}", flush=True)
