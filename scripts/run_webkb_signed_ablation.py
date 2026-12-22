"""Does signed recovery help on WebKB? A 2x2 with alignment and fusion held fixed.

Varies two choices of the Spectral (adjacency) encoder on Wisconsin, Cornell and Texas:
  modes      'algebraic' keeps the k largest eigenvalues (unsigned); 'magnitude' keeps the k largest |eigenvalues|
  predictor  'identity' scores <s_u, s_hat_v>; 'P_S' uses the symmetric ridge link operator fit on E_obs
Every cell uses the same GCV-Ridge-Polar alignment and the same degree-adaptive fusion (tau0 chosen
on validation), on Table 2's protocol (5 seeds, 100 negatives, k = min(32, non-isolated - 2)).
'magnitude + P_S' is Table 2's "Signed + P_S".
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
from pgj.baselines import score_text_cosine  # noqa: E402
from pgj.data import make_cold_start_split, sample_eval_negatives  # noqa: E402
from pgj.metrics import evaluate_link_ranking  # noqa: E402
from pgj.struct_jepa import compute_spectral_struct_jepa  # noqa: E402
from scripts.run_final_benchmarks import select_bayes_tau0_on_val  # noqa: E402

GRAPHS = ["Wisconsin", "Cornell", "Texas"]
SEEDS = [0, 1, 2, 3, 4]
CELLS = [("algebraic", "identity"), ("algebraic", "P_S"), ("magnitude", "identity"), ("magnitude", "P_S")]


def run() -> dict:
    out: dict = {}
    for name in GRAPHS:
        dw = WebKB(root=str(ROOT / "data/pyg_webkb"), name=name)[0]
        ei = dw.edge_index.numpy()
        u, v = np.minimum(ei[0], ei[1]), np.maximum(ei[0], ei[1])
        edges = np.unique(np.stack([u[u != v], v[u != v]], axis=1), axis=0)
        xw = dw.x.numpy().astype(np.float32)
        runs = []
        for seed in SEEDS:
            sp = make_cold_start_split(int(dw.num_nodes), edges, seed=seed)
            if len(sp.test_new_old) == 0:
                continue
            val_negs = sample_eval_negatives(sp.val_new_old, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=100, seed=seed + 500)
            negs = sample_eval_negatives(sp.test_new_old, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=100, seed=seed + 1000)
            non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]
            k_use = min(32, len(non_iso) - 2)
            r = {"Text cosine": evaluate_link_ranking(*score_text_cosine(xw, sp.test_new_old, negs, 1, 0))}
            for modes, pred in CELLS:
                s, _ = compute_spectral_struct_jepa(int(dw.num_nodes), sp.obs_edges, sp.obs_nodes, dim=k_use, mode="adj", signed=modes == "magnitude")
                link_op = None
                if pred == "P_S":
                    p = fit_learned_link_operator(s / (np.linalg.norm(s, axis=1, keepdims=True) + 1e-12), sp.obs_edges, ridge=1.0)
                    link_op = 0.5 * (p + p.T)
                al, _ = fit_gcv_ridge_aligner(s[sp.obs_nodes], xw[sp.obs_nodes], non_iso, polar=True, link_op=link_op)
                tau0 = select_bayes_tau0_on_val(al, s, xw, sp.obs_deg, sp.obs_nodes, sp.val_new_old, val_negs, seed)
                r[f"{modes} + {pred} (structure)"] = evaluate_link_ranking(*al.score_new_old(s, xw, sp.test_new_old, negs))
                r[f"{modes} + {pred} (fused)"] = evaluate_link_ranking(
                    *al.score_new_old_bayes_fused(s, xw, sp.obs_deg, sp.obs_nodes, sp.test_new_old, negs, tau0=tau0, seed=seed)
                )
            runs.append(r)
        out[name] = {
            m: {met: {"mean": float(np.mean([x[m][met] for x in runs])), "std": float(np.std([x[m][met] for x in runs])),
                      "seeds": [float(x[m][met]) for x in runs]} for met in ["mrr", "auc"]}
            for m in runs[0]
        }
        print(f"\n{name}")
        for m, v in out[name].items():
            print(f"  {m:<34} MRR {v['mrr']['mean']:.3f} ± {v['mrr']['std']:.3f}   AUC {v['auc']['mean']:.3f} ± {v['auc']['std']:.3f}", flush=True)
    return out


def write_table(res: dict) -> None:
    """paper/tables/tab11_webkb_signed.tex: fused MRR (and structure-only MRR) for each cell."""
    labels = {("algebraic", "identity"): "Largest $\\lambda$, identity (unsigned)", ("algebraic", "P_S"): "Largest $\\lambda$, $P_S$",
              ("magnitude", "identity"): "Largest $|\\lambda|$, identity", ("magnitude", "P_S"): "Largest $|\\lambda|$, $P_S$ (signed, \\method)"}
    rows = ["Text cosine & " + " & ".join(f"{res[g]['Text cosine']['mrr']['mean']:.3f} & --" for g in GRAPHS) + " \\\\"]
    for cell in CELLS:
        name = f"{cell[0]} + {cell[1]}"
        rows.append(labels[cell] + " & " + " & ".join(
            f"{res[g][name + ' (fused)']['mrr']['mean']:.3f} $\\pm$ {res[g][name + ' (fused)']['mrr']['std']:.3f} & {res[g][name + ' (structure)']['mrr']['mean']:.3f}"
            for g in GRAPHS) + " \\\\")
    tex = (
        "\\begin{table}[t]\n\\centering\n"
        "\\caption{Signed versus unsigned structure on WebKB with alignment and fusion held fixed (MRR, 5 seeds, 100 negatives; "
        "fused $\\pm$ std, then structure-only). Rows change which spectral modes the encoder keeps and whether the link score uses the "
        "learned symmetric operator $P_S$; every row uses GCV-Ridge-Polar alignment and degree-adaptive fusion. Keeping modes by magnitude "
        "helps only together with $P_S$, as Theorem~\\ref{thm:heterophily} predicts. Signed scoring raises mean fused MRR over the unsigned "
        "encoder on all three graphs, in 11 of 15 seed-level comparisons, but does not raise ROC-AUC consistently.}\n"
        "\\label{tab:webkb_signed}\n\\footnotesize\n\\setlength{\\tabcolsep}{3pt}\n\\resizebox{\\columnwidth}{!}{%\n"
        "\\begin{tabular}{lrrrrrr}\n\\toprule\n"
        " & \\multicolumn{2}{c}{Wisconsin} & \\multicolumn{2}{c}{Cornell} & \\multicolumn{2}{c}{Texas} \\\\\n"
        "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}\n"
        "Modes, link score & Fused & Struct. & Fused & Struct. & Fused & Struct. \\\\\n\\midrule\n"
        + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}}\n\\end{table}\n"
    )
    (ROOT / "paper/tables/tab11_webkb_signed.tex").write_text(tex)
    print(tex)


def main() -> None:
    out = ROOT / "outputs/webkb_signed_ablation.json"
    if "--table" in sys.argv:
        write_table(json.loads(out.read_text()))
        return
    res = run()
    out.write_text(json.dumps(res, indent=2))
    write_table(res)


if __name__ == "__main__":
    main()
