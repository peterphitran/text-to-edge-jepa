"""Run pgj.methods.run on Modal GPUs. Results land in a Modal volume, so the computer that starts them can disconnect.

Run it from the root of the repo:

    modal run --detach scripts/modal_run.py --jobs "cora:0:ours cora:0:deal wikics:0:deal:0.125"
    modal run --detach scripts/modal_run.py --jobs all       every graph, split and method (200 jobs), plus the edge test
    modal run scripts/modal_run.py --fetch                   copy finished results to outputs/
A job is graph:split:method or graph:split:method:share of edges kept.
"""

from __future__ import annotations

import json
from pathlib import Path

import modal

from pgj import GRAPHS, METHODS

ROOT, REMOTE = Path(__file__).resolve().parent.parent, "/root/project"
SPLITS, EDGE_TEST_SPLITS = 10, 3
EDGE_TEST_SHARES = (0.4, 0.125)
HOUR = 3600

image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_sync(str(ROOT))
    .env({"PYTHONPATH": REMOTE})
    .workdir(REMOTE)
    .add_local_dir(ROOT / "pgj", f"{REMOTE}/pgj", ignore=["__pycache__"])
)
app = modal.App("platonic-graph-jepa", image=image)
store = modal.Volume.from_name("platonic-graph-jepa", create_if_missing=True)


def all_jobs() -> list[str]:
    main_table = [f"{graph}:{split}:{method}" for method in METHODS for graph in GRAPHS for split in range(SPLITS)]
    edge_test = [
        f"wikics:{s}:{method}:{share}"
        for method in ("ours", "deal")
        for share in EDGE_TEST_SHARES
        for s in range(EDGE_TEST_SPLITS)
    ]
    return main_table + edge_test


@app.function(gpu="L4", cpu=4.0, memory=32768, timeout=4 * HOUR, max_containers=10, volumes={f"{REMOTE}/data": store})
def job(spec: str) -> str:
    from pgj.methods import run

    graph, split, method, *share = spec.split(":")
    result = json.dumps(run(graph, int(split), method, float(share[0]) if share else 1.0))
    out = Path(REMOTE) / "data/results" / (spec.replace(":", "_") + ".json")
    out.parent.mkdir(exist_ok=True)
    out.write_text(result)
    store.commit()
    return result


@app.function(timeout=24 * HOUR)
def queue(specs: list[str]) -> None:
    for result in job.map(specs, order_outputs=False, return_exceptions=True):
        print(f"a job failed: {result!r}" if isinstance(result, Exception) else result, flush=True)


def fetch_results() -> None:
    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    for entry in store.listdir("/results"):
        (out / Path(entry.path).name).write_bytes(b"".join(store.read_file(entry.path)))


@app.local_entrypoint()
def main(jobs: str = "", fetch: bool = False) -> None:
    if jobs:
        queue.remote(all_jobs() if jobs == "all" else jobs.split())
    if fetch:
        fetch_results()
