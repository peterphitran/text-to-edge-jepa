"""Run scripts/run_two_tower_baseline.py on Modal, one GPU container per (dataset, encoder, seed).

    modal run scripts/modal_two_tower.py
    modal run scripts/modal_two_tower.py::cost          # time each method (outputs/cost_comparison.json)
    uv run python scripts/modal_two_tower.py --aggregate   # rewrite outputs/two_tower_baseline.json

Per-seed results are written to outputs/two_tower_runs/ and tower vectors to outputs/two_tower_z/.
"""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REMOTE = "/root/project"
PLAN = [
    ("cora", "sbert"),
    ("citeseer", "sbert"),
    ("citeseer", "llmgpt_text-embedding-3-large"),
    ("wikics", "sbert"),
    ("wikics", "llmicl_primary"),
    ("pubmed", "sbert"),
    ("bookhis", "sbert"),
]
SEEDS = [0, 1, 2]
RUNS_DIR = ROOT / "outputs/two_tower_runs"
Z_DIR = ROOT / "outputs/two_tower_z"

if __name__ == "__main__" and "--aggregate" in sys.argv:
    sys.path.insert(0, str(ROOT / "scripts"))
    import run_two_tower_baseline as tt

    per_seed = {
        (ds, enc): [json.loads((RUNS_DIR / f"{ds}_{enc}_seed{s}.json").read_text()) for s in SEEDS] for ds, enc in PLAN
    }
    tt.write_results(per_seed, ROOT / "outputs/two_tower_baseline.json")
    sys.exit(0)

import modal  # noqa: E402  (only the Modal run needs it; aggregation runs in the project venv)

image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_sync(str(ROOT))
    .env({"HF_HUB_OFFLINE": "1"})
    .workdir(REMOTE)
)
for ds in sorted({d for d, _ in PLAN}):
    cache = f"data/raw/.cache/huggingface/download/{ds}"
    for name in ["processed_data"] + sorted({f"{e}_x" for d, e in PLAN if d == ds}):
        for rel in [f"data/raw/{ds}/{name}.pt", f"{cache}/{name}.pt.metadata"]:
            image = image.add_local_file(ROOT / rel, f"{REMOTE}/{rel}")
image = image.add_local_python_source("pgj")
for script in ["run_two_tower_baseline.py", "run_cost_comparison.py", "sigreg_settings.py"]:
    image = image.add_local_file(ROOT / "scripts" / script, f"{REMOTE}/{script}")

app = modal.App("pgj-two-tower", image=image)


@app.function(gpu="L4", cpu=4.0, memory=16384, timeout=4 * 3600)
def run_one(ds: str, enc: str, seed: int) -> tuple[str, bytes]:
    import numpy as np

    sys.path.insert(0, REMOTE)
    import run_two_tower_baseline as tt

    r, z = tt.run_seed(ds, enc, seed)
    buf = io.BytesIO()
    np.save(buf, z)
    return json.dumps(r, default=float), buf.getvalue()


@app.function(gpu="L4", cpu=4.0, memory=16384, timeout=2 * 3600)
def cost_one(ds: str, enc: str, seed: int) -> dict:
    sys.path.insert(0, REMOTE)
    import run_cost_comparison as rc

    return rc.measure(ds, enc, seed)


@app.local_entrypoint()
def cost() -> None:
    """Time each method on three splits of each dataset, one L4 container per (dataset, split)."""
    configs = [(ds, "sbert") for ds in ["cora", "citeseer", "pubmed", "wikics", "bookhis"]]
    jobs = [(ds, enc, seed) for ds, enc in configs for seed in SEEDS]
    runs: dict[str, list[dict]] = {}
    for (ds, enc, _), r in zip(jobs, cost_one.starmap(jobs, order_outputs=True)):
        runs.setdefault(f"{ds}/{enc}", []).append(r)
    (ROOT / "outputs/cost_comparison_seeds.json").write_text(json.dumps(runs, indent=2))
    print("saved outputs/cost_comparison_seeds.json", flush=True)


@app.local_entrypoint()
def smoke() -> None:
    r_json, _ = run_one.remote("cora", "sbert", 0)
    print(r_json)


@app.local_entrypoint()
def main(only: str = "") -> None:
    """--only pubmed,bookhis runs just those datasets; aggregate afterwards with --aggregate."""
    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    Z_DIR.mkdir(parents=True, exist_ok=True)
    keep = set(only.split(",")) if only else None
    jobs = [(ds, enc, seed) for ds, enc in PLAN for seed in SEEDS if keep is None or ds in keep]
    for (ds, enc, seed), (r_json, z_bytes) in zip(jobs, run_one.starmap(jobs, order_outputs=True)):
        (RUNS_DIR / f"{ds}_{enc}_seed{seed}.json").write_text(r_json)
        (Z_DIR / f"{ds}_{enc}_seed{seed}.npy").write_bytes(z_bytes)
        print(f"saved {ds}/{enc} seed {seed}", flush=True)


