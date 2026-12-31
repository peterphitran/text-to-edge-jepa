"""Run scripts/run.py on Modal GPUs. Results land in a Modal volume, so the computer that starts them can disconnect.

    modal run --detach scripts/modal_run.py --jobs "cora:0:ours cora:0:deal wikics:0:deal:0.125"
    modal run --detach scripts/modal_run.py --jobs all       every graph, split and method (200 jobs), plus the edge test
    modal run scripts/modal_run.py --fetch                   copy finished results to outputs/
A job is graph:split:method or graph:split:method:share of edges kept.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import modal

ROOT, REMOTE = Path(__file__).resolve().parent.parent, "/root/project"
GRAPHS, METHODS = ["cora", "citeseer", "pubmed", "wikics", "bookhis"], ["ours", "ours-no-negatives", "plain", "deal"]
ALL = [f"{g}:{s}:{m}" for m in METHODS for g in GRAPHS for s in range(10)] + [f"wikics:{s}:{m}:{k}" for m in ("ours", "deal") for k in (0.4, 0.125) for s in range(3)]

image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_sync(str(ROOT))
    .workdir(REMOTE)
    .add_local_dir(ROOT / "pgj", f"{REMOTE}/pgj", ignore=["__pycache__"])
    .add_local_file(ROOT / "scripts/run.py", f"{REMOTE}/scripts/run.py")
)
app = modal.App("platonic-graph-jepa", image=image)
store = modal.Volume.from_name("platonic-graph-jepa", create_if_missing=True)


@app.function(gpu="L4", cpu=4.0, memory=32768, timeout=4 * 3600, max_containers=10, volumes={"/root/project/data": store})
def job(spec: str) -> str:
    sys.path.insert(0, REMOTE)
    from scripts.run import run

    graph, split, method, *keep = spec.split(":")
    result = json.dumps(run(graph, int(split), method, float(keep[0]) if keep else 1.0))
    out = Path(REMOTE) / "data/results" / (spec.replace(":", "_") + ".json")
    out.parent.mkdir(exist_ok=True)
    out.write_text(result)
    store.commit()
    return result


@app.function(timeout=24 * 3600)
def queue(specs: list[str]) -> None:
    for r in job.map(specs, order_outputs=False, return_exceptions=True):
        print(f"a job failed: {r!r}" if isinstance(r, Exception) else r, flush=True)


@app.local_entrypoint()
def main(jobs: str = "", fetch: bool = False) -> None:
    if jobs:
        queue.remote(ALL if jobs == "all" else jobs.split())
    if fetch:
        (ROOT / "outputs").mkdir(exist_ok=True)
        for e in store.listdir("/results"):
            (ROOT / "outputs" / Path(e.path).name).write_bytes(b"".join(store.read_file(e.path)))
