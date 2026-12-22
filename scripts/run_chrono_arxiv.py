"""Chronological cold start on ogbn-arxiv: papers up to 2017 are observed, 2018 papers are validation
nodes and papers from 2019 on are test nodes. Every edge touching a 2018-or-later paper is removed
before training, so a test paper is scored only against the 2017 graph.

The four comparisons run unchanged (run_gate_ablation_v2, run_two_tower_baseline, run_deal_comparison,
run_leap_comparison): this script only swaps in the arXiv loader and the year split. The split is fixed;
the 3 seeds change the 3,000 sampled validation and test edges, the negatives and all training randomness.

    uv run python scripts/run_chrono_arxiv.py --from-raw    # summarize outputs/chrono_arxiv_raw.json
"""

from __future__ import annotations

import json
import os
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pgj.data import ColdStartSplit, split_from_roles  # noqa: E402
from scripts import run_deal_comparison as dc  # noqa: E402
from scripts import run_gate_ablation_v2 as ga2  # noqa: E402
from scripts import run_leap_comparison as lc  # noqa: E402
from scripts import run_two_tower_baseline as tt  # noqa: E402

DATA = Path(os.environ.get("ARXIV_NPZ", ROOT / "data/raw/arxiv/arxiv_chrono.npz"))
OBS_LAST, VAL_YEAR = 2017, 2018
METHODS = ["gate", "gate_wide", "tower", "deal", "leap"]
SEEDS = [0, 1, 2]


@lru_cache(maxsize=1)
def _load() -> tuple[int, np.ndarray, np.ndarray, np.ndarray]:
    z = np.load(DATA)
    return int(z["num_nodes"]), z["edges"], z["emb"], z["year"]


def load_arxiv(name: str, text_encoder: str = "sbert", **_) -> tuple[int, np.ndarray, np.ndarray, None]:
    assert name == "arxiv" and text_encoder == "sbert", (name, text_encoder)
    n, edges, emb, _ = _load()
    return n, edges, emb, None


@lru_cache(maxsize=1)
def _chrono_split() -> ColdStartSplit:
    _, edges, _, year = _load()
    role = np.where(year <= OBS_LAST, 0, np.where(year == VAL_YEAR, 1, 2)).astype(np.int8)
    return split_from_roles(edges, role)


def chrono_split(num_nodes: int, undirected_edges: np.ndarray, **_) -> ColdStartSplit:
    return _chrono_split()


for _m in (ga2, tt, dc, lc):
    _m.load_tag_dataset = load_arxiv
    _m.make_cold_start_split = chrono_split


def run(method: str, seed: int) -> dict:
    if method == "gate":
        return ga2.run_seed("arxiv", seed)
    if method == "gate_wide":  # the gate chose tau0 = 20, the top of TAU_GRID, on every seed
        ga2.TAU_GRID = lc.TAU_WIDE
        return ga2.run_seed("arxiv", seed)
    if method == "tower":
        return tt.run_seed("arxiv", "sbert", seed)[0]
    if method == "deal":
        return dc.run_seed("arxiv", seed)
    if method == "leap":
        return lc.run_seed("arxiv", seed)
    raise ValueError(method)


def split_stats() -> dict:
    sp = _chrono_split()
    return {"obs_nodes": len(sp.obs_nodes), "val_nodes": len(sp.val_nodes), "test_nodes": len(sp.test_nodes),
            "obs_edges": len(sp.obs_edges), "val_new_old": len(sp.val_new_old), "test_new_old": len(sp.test_new_old),
            "test_new_new": len(sp.test_new_new), "isolated_obs": int((sp.obs_deg[sp.obs_nodes] == 0).sum())}


def summarize(raw: dict) -> dict:
    out = {"split": raw.get("split")}
    for key in ("gate", "gate_wide"):
        if raw.get(key):
            out[key] = ga2.summarize({"arxiv": raw[key]})["arxiv"]
    if raw.get("tower"):
        out["tower"] = tt.aggregate(raw["tower"])
    if raw.get("deal"):
        out["deal"] = dc.summarize({"arxiv": raw["deal"]})["arxiv"]
    if raw.get("leap"):
        out["leap"] = lc.summarize({"arxiv": raw["leap"]})["arxiv"]
    return out


def main() -> None:
    raw_path = ROOT / "outputs/chrono_arxiv_raw.json"
    raw = json.loads(raw_path.read_text())
    s = summarize(raw)
    (ROOT / "outputs/chrono_arxiv.json").write_text(json.dumps(s, indent=2))
    print("split", s["split"])
    for key in ("gate", "gate_wide"):
        if key in s:
            print(f"== {key}")
            ga2.print_summary({"arxiv": s[key]})
    if "deal" in s:
        dc.print_summary({"arxiv": s["deal"]})
    if "leap" in s:
        lc.print_summary({"arxiv": s["leap"]})
    if "tower" in s:
        for m, a in s["tower"].items():
            if not m.startswith("_"):
                print(f"  {m:<44} MRR={a['mrr']['mean']:.3f}±{a['mrr']['std']:.3f}")
        print("  ", {k: v for k, v in s["tower"].items() if k.startswith("_")})


if __name__ == "__main__":
    main()
