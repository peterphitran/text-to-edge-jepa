"""Does the embedding init scale explain why the matched harness's EmbTable + GoodView trails
train_sigreg_struct_jepa (init std 1.0 vs 0.5)? Same splits, negatives, scoring, and smoothing as
run_embtable_view_control.py, v2 settings (lr 3e-2, SIGReg weight 0.05), 480 steps. The init=1.0
cells reproduce train_sigreg_struct_jepa and are written out as paper Table 4."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from pgj.alignment import PlatonicAligner
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import evaluate_link_ranking
from pgj.struct_jepa import train_matched_view_control
from scripts.run_embtable_view_control import degree_smooth

CELLS = [
    ("AnonGCN", "anon_gcn", "bad", False),
    ("AnonGCN", "anon_gcn", "good", True),
    ("EmbTable", "emb_table", "bad", False),
    ("EmbTable", "emb_table", "good", True),
    ("EmbGCN", "emb_gcn", "bad", False),
    ("EmbGCN", "emb_gcn", "good", True),
]


def main() -> None:
    results: dict = {}
    for ds in ["cora", "wikics"]:
        num_nodes, edges, t_emb, _ = load_tag_dataset(ds, text_encoder="sbert")
        runs = []
        for seed in [0, 1, 2]:
            sp = make_cold_start_split(num_nodes, edges, obs_frac=0.70, val_frac=0.15, seed=seed)
            rng = np.random.default_rng(seed + 99)
            test_no = (
                sp.test_new_old[rng.choice(len(sp.test_new_old), size=3000, replace=False)]
                if len(sp.test_new_old) > 3000
                else sp.test_new_old
            )
            test_negs = sample_eval_negatives(test_no, sp.obs_nodes, sp.all_adj, 1, 0, num_neg=500, seed=seed + 1000)
            non_iso = np.where(sp.obs_deg[sp.obs_nodes] > 0)[0]
            run_r = {}
            for init_std in [0.5, 1.0]:
                for lbl, arch, view, unif in CELLS:
                    emb = train_matched_view_control(
                        num_nodes, sp.obs_edges, sp.obs_nodes, arch=arch, view=view, dim=128,
                        epochs=120, steps_per_epoch=4, lr=3e-2, sigreg_weight=0.05, seed=seed,
                        uniform_reg=unif, init_std=init_std,
                    )
                    emb = degree_smooth(emb, sp.obs_edges, sp.obs_nodes)
                    al = PlatonicAligner.fit(
                        emb[sp.obs_nodes], t_emb[sp.obs_nodes], non_iso,
                        mode="stiefel", text_whiten=False, struct_whiten=False, l2_norm=True,
                    )
                    name = f"{lbl} + {view.capitalize()}View{' (uniform SIGReg)' if unif else ''} init={init_std}"
                    run_r[name] = evaluate_link_ranking(*al.score_new_old(emb, t_emb, test_no, test_negs))
            runs.append(run_r)
            print(f"{ds} seed {seed} done", flush=True)
        agg = {m: {k: {"mean": float(np.mean([r[m][k] for r in runs])), "std": float(np.std([r[m][k] for r in runs]))}
                   for k in runs[0][m]} for m in runs[0]}
        results[ds] = agg
        print(f"\n{ds.upper()} SBERT (3 seeds, pure Q, 480 steps, v2 settings, +smooth)")
        for m, a in agg.items():
            print(f"  {m:<50} MRR={a['mrr']['mean']:.3f}±{a['mrr']['std']:.3f}  AUC={a['auc']['mean']:.3f}", flush=True)
        Path("outputs/init_scale_check.json").write_text(json.dumps(results, indent=2))
    write_table4(results)


TABLE4_ROWS = [
    ("AnonGCN + BadView (original BadView-SSL)", "AnonGCN + BadView init=1.0"),
    ("AnonGCN + GoodView", "AnonGCN + GoodView (uniform SIGReg) init=1.0"),
    ("EmbGCN + BadView", "EmbGCN + BadView init=1.0"),
    ("EmbGCN + GoodView", "EmbGCN + GoodView (uniform SIGReg) init=1.0"),
    ("EmbTable + BadView", "EmbTable + BadView init=1.0"),
    ("EmbTable + GoodView (SIGReg-JEPA)", "EmbTable + GoodView (uniform SIGReg) init=1.0"),
]


def write_table4(results: dict) -> None:
    """Write paper Table 4 from the init=1.0 cells, bolding the best mean per column."""
    cols = [(ds, met) for ds in ["cora", "wikics"] for met in ["mrr", "auc"]]
    best = {c: max(results[c[0]][key][c[1]]["mean"] for _, key in TABLE4_ROWS) for c in cols}
    lines = [
        "\\begin{table}[t]",
        "\\centering",
        "\\caption{Fully matched architecture $\\times$ view control (structure-only score, SBERT, mean $\\pm$ std over 3 seeds). "
        "Every cell uses the same trainer and budget (480 optimizer steps), learning rate ($3 \\times 10^{-2}$), SIGReg weight (0.05), "
        "embedding initialization scale (std 1.0), uniform-node SIGReg for good views, and the post-training degree-smoothed "
        "propagation step of SIGReg-JEPA. Under the bad view, EmbTable has no message passing, so it never observes edges during training.}",
        "\\label{tab:badview_factorial}",
        "\\footnotesize",
        "\\setlength{\\tabcolsep}{3.2pt}",
        "\\resizebox{\\columnwidth}{!}{%",
        "\\begin{tabular}{lrrrr}",
        "\\toprule",
        "Architecture and view & Cora MRR & Cora AUC & WikiCS MRR & WikiCS AUC \\\\",
        "\\midrule",
    ]
    for label, key in TABLE4_ROWS:
        cells = []
        for ds, met in cols:
            r = results[ds][key][met]
            val = f"{r['mean']:.3f}"
            if abs(r["mean"] - best[(ds, met)]) < 5e-4:
                val = f"\\textbf{{{val}}}"
            cells.append(f"{val} $\\pm$ {r['std']:.3f}" if met == "mrr" else val)
        lines.append(f"{label} & " + " & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}}", "\\end{table}"]
    Path("paper/tables/tab4_badview_factorial.tex").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
