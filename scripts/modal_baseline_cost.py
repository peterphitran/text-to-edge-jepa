"""Time DEAL and LEAP (and, on arXiv, PGJ and the two-tower) on Modal, one L4 container per (graph, seed),
with the same resources as the cost runs in scripts/modal_two_tower.py.

    modal run scripts/modal_baseline_cost.py::main

Reads the settings each comparison chose from outputs/deal_comparison_raw.json, outputs/leap_comparison_raw.json
and outputs/chrono_arxiv_raw.json; saves outputs/baseline_cost_seeds.json.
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
SCRIPTS = ["run_baseline_cost.py", "run_cost_comparison.py", "run_chrono_arxiv.py", "sigreg_settings.py", "run_gate_ablation_v2.py",
           "run_gate_ablation.py", "run_two_tower_baseline.py", "run_deal_comparison.py", "deal_baseline.py", "run_leap_comparison.py",
           "leap_baseline.py", "run_calibrated_fusion.py", "run_degree_breakdown.py", "run_degree_matched_negatives.py"]

image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_sync(str(ROOT))
    .env({"HF_HUB_OFFLINE": "1", "ARXIV_NPZ": "/vol/arxiv_chrono.npz"})
    .workdir(REMOTE)
)
for ds in DATASETS:
    for name in ["processed_data", "sbert_x"]:
        for rel in [f"data/raw/{ds}/{name}.pt", f"data/raw/.cache/huggingface/download/{ds}/{name}.pt.metadata"]:
            image = image.add_local_file(ROOT / rel, f"{REMOTE}/{rel}")
image = image.add_local_python_source("pgj")
for script in SCRIPTS:
    image = image.add_local_file(ROOT / "scripts" / script, f"{REMOTE}/scripts/{script}")
volume = modal.Volume.from_name("pgj-arxiv")
app = modal.App("pgj-baseline-cost", image=image)


def _measure(ds: str, seed: int, deal_cfg: dict, leap_cfg: dict) -> dict:
    sys.path.insert(0, REMOTE)
    if ds == "arxiv":
        from scripts import run_chrono_arxiv as ca
        from scripts import run_cost_comparison as rc

        rc.load_tag_dataset, rc.make_cold_start_split = ca.load_arxiv, ca.chrono_split
    from scripts import run_baseline_cost as bc

    return bc.measure(ds, seed, deal_cfg, leap_cfg)


@app.function(gpu="L4", cpu=4.0, memory=16384, timeout=8 * 3600)
def cost_one(ds: str, seed: int, deal_cfg: dict, leap_cfg: dict) -> dict:
    return _measure(ds, seed, deal_cfg, leap_cfg)


@app.function(gpu="L4", cpu=4.0, memory=65536, timeout=12 * 3600, volumes={"/vol": volume})
def cost_arxiv(ds: str, seed: int, deal_cfg: dict, leap_cfg: dict) -> dict:
    return _measure(ds, seed, deal_cfg, leap_cfg)


@app.local_entrypoint()
def main(only: str = "") -> None:
    """--only wikics:2,arxiv:0 reruns those (graph, seed) pairs and replaces them in the saved file."""
    deal = json.loads((ROOT / "outputs/deal_comparison_raw.json").read_text())
    leap = json.loads((ROOT / "outputs/leap_comparison_raw.json").read_text())
    chrono = json.loads((ROOT / "outputs/chrono_arxiv_raw.json").read_text())
    deal["arxiv"], leap["arxiv"] = chrono["deal"], chrono["leap"]
    jobs = [(ds, s, deal[ds][s]["chosen"]["deal_cfg"], leap[ds][s]["chosen"]["leap_cfg"]) for ds in [*DATASETS, "arxiv"] for s in SEEDS]
    if only:
        keep = {(ds, int(sd)) for ds, sd in (x.split(":") for x in only.split(","))}
        jobs = [j for j in jobs if (j[0], j[1]) in keep]
    small = [j for j in jobs if j[0] != "arxiv"]
    big = [j for j in jobs if j[0] == "arxiv"]
    handles = [cost_one.spawn(*j) for j in small] + [cost_arxiv.spawn(*j) for j in big]
    path = ROOT / "outputs/baseline_cost_seeds.json"
    out: dict[str, list] = json.loads(path.read_text()) if only and path.exists() else {}
    for (ds, seed, *_), h in zip(small + big, handles):
        try:
            r = h.get()
        except Exception as e:  # keep what finished
            print(f"{ds} seed {seed} failed: {e!r}", flush=True)
            continue
        r["seed"] = seed
        out[ds] = [x for x in out.get(ds, []) if x.get("seed", -1) != seed] + [r]
    path.write_text(json.dumps(out, indent=2))
    print("saved outputs/baseline_cost_seeds.json", {k: len(v) for k, v in out.items()}, flush=True)
