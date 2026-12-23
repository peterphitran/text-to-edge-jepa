"""Do the WebKB results depend on the arbitrary completion of a rank-deficient polar factor?

Reruns Table 2's two fused WebKB rows (Signed + P_S and Bilevel + P*, GCV-Ridge-Polar, degree-adaptive fusion,
5 seeds, 100 negatives) twice: with the full thin-SVD polar factor Q = U V^T, and with the effective-rank map
that keeps only the r directions with nonzero singular value. Also records k, the anchor count m and r.

    uv run python scripts/run_webkb_rank_check.py      # writes outputs/webkb_rank_check.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from torch_geometric.datasets import WebKB

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pgj.alignment import fit_gcv_ridge_aligner, fit_learned_link_operator  # noqa: E402
from pgj.data import make_cold_start_split, sample_eval_negatives  # noqa: E402
from pgj.metrics import evaluate_link_ranking  # noqa: E402
from pgj.struct_jepa import compute_spectral_struct_jepa, train_bilevel_sigreg_predictor_jepa  # noqa: E402
from scripts.run_final_benchmarks import select_bayes_tau0_on_val  # noqa: E402

GRAPHS = ["Wisconsin", "Cornell", "Texas"]
SEEDS = [0, 1, 2, 3, 4]


def main() -> None:
    out: dict = {}
    for name in GRAPHS:
        dw = WebKB(root=str(ROOT / "data/pyg_webkb"), name=name)[0]
        ei = dw.edge_index.numpy()
        u, v = np.minimum(ei[0], ei[1]), np.maximum(ei[0], ei[1])
        edges = np.unique(np.stack([u[u != v], v[u != v]], axis=1), axis=0)
        xw = dw.x.numpy().astype(np.float32)
        rows = []
        for seed in SEEDS:
            sp = make_cold_start_split(int(dw.num_nodes), edges, seed=seed)
            if len(sp.test_new_old) == 0:
                continue
            val_negs = sample_eval_negatives(sp.val_new_old, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=100, seed=seed + 500)
            negs = sample_eval_negatives(sp.test_new_old, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=100, seed=seed + 1000)
            non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]
            k_use = min(32, len(non_iso) - 2)
            s_sg, _ = compute_spectral_struct_jepa(int(dw.num_nodes), sp.obs_edges, sp.obs_nodes, dim=k_use, mode="adj", signed=True)
            p = fit_learned_link_operator(s_sg / (np.linalg.norm(s_sg, axis=1, keepdims=True) + 1e-12), sp.obs_edges, ridge=1.0)
            s_neu, p_neu = train_bilevel_sigreg_predictor_jepa(int(dw.num_nodes), sp.obs_edges, sp.obs_nodes, dim=k_use, epochs=150,
                                                               seed=seed, symmetric_predictor=True)
            row = {"seed": seed}
            for label, s, op in (("Signed + P_S", s_sg, 0.5 * (p + p.T)), ("Bilevel + P*", s_neu, p_neu)):
                for eff in (False, True):
                    al, diag = fit_gcv_ridge_aligner(s[sp.obs_nodes], xw[sp.obs_nodes], non_iso, polar=True, link_op=op, effective_rank=eff)
                    tau0 = select_bayes_tau0_on_val(al, s, xw, sp.obs_deg, sp.obs_nodes, sp.val_new_old, val_negs, seed)
                    r = evaluate_link_ranking(*al.score_new_old_bayes_fused(s, xw, sp.obs_deg, sp.obs_nodes, sp.test_new_old, negs, tau0=tau0, seed=seed))
                    row[f"{label} ({'effective rank' if eff else 'full polar'})"] = {"mrr": float(r["mrr"]), "auc": float(r["auc"])}
                row[f"{label} rank"] = {"k": int(diag["k"]), "m": int(diag["m"]), "r": int(diag["polar_rank"])}
            rows.append(row)
            print(name, seed, {k: v for k, v in row.items() if "rank" in k}, flush=True)
        out[name] = rows
        for key in [k for k in rows[0] if "(" in k]:
            print(f"  {name:<10} {key:<34} MRR {np.mean([r[key]['mrr'] for r in rows]):.4f}", flush=True)
    (ROOT / "outputs/webkb_rank_check.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
