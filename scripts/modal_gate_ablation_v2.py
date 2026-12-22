"""Run scripts/run_gate_ablation_v2.py on Modal, one GPU container per (dataset, seed).

    modal run scripts/modal_gate_ablation_v2.py           # all datasets and seeds
    modal run scripts/modal_gate_ablation_v2.py::smoke    # Cora seed 0 only

Saves per-seed results to outputs/gate_ablation_v2_raw.json; then summarize with
    uv run python scripts/run_gate_ablation_v2.py --from-raw
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parent.parent
REMOTE = "/root/project"
DATASETS = ["cora", "citeseer", "pubmed", "wikics", "bookhis"]
SEEDS = [0, 1, 2]
SCRIPTS = ["sigreg_settings.py", "run_gate_ablation_v2.py", "run_gate_ablation.py", "run_calibrated_fusion.py", "run_degree_breakdown.py", "run_degree_matched_negatives.py"]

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

app = modal.App("pgj-gate-ablation-v2", image=image)


@app.function(gpu="L4", cpu=4.0, memory=16384, timeout=2 * 3600)
def run_one(ds: str, seed: int) -> dict:
    sys.path.insert(0, REMOTE)
    from scripts import run_gate_ablation_v2 as ga

    return ga.run_seed(ds, seed)


@app.local_entrypoint()
def smoke() -> None:
    r = run_one.remote("cora", 0)
    for enc, e in r["encoders"].items():
        print(enc, e["chosen"])
        for neg, rr in e["rr"].items():
            print("  ", neg, {k: round(sum(v) / len(v), 3) for k, v in rr.items()})
        for row in e["reliability"]:
            print("   ", {k: row[k] for k in ("bucket", "lda_structure_share", "gate_structure_share") if k in row})


@app.local_entrypoint()
def main(datasets: str = "") -> None:
    """--datasets pubmed,bookhis reruns only those and keeps the others already saved."""
    chosen = datasets.split(",") if datasets else DATASETS
    jobs = [(ds, s) for ds in chosen for s in SEEDS]
    out = ROOT / "outputs/gate_ablation_v2_raw.json"
    per_seed: dict[str, list[dict]] = json.loads(out.read_text()) if datasets and out.exists() else {}
    for ds in chosen:
        per_seed[ds] = []
    for (ds, _), r in zip(jobs, run_one.starmap(jobs, order_outputs=True)):
        per_seed[ds].append(r)
    per_seed = {ds: per_seed[ds] for ds in DATASETS if ds in per_seed}
    out.write_text(json.dumps(per_seed))
    print(f"saved raw per-seed results to {out}", flush=True)
