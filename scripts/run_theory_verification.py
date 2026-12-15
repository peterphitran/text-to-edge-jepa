"""Run numerical verification of Theorems 1, 2a, 2b, and 3 on synthetic graphon/SBM worlds."""

from __future__ import annotations

import json
from pathlib import Path

from pgj.theory import (
    verify_theorem1_and_2a,
    verify_theorem2b_nuisance,
    verify_theorem3_heterophily_sweep,
)


def main() -> None:
    print("=== Verifying Theorem 1 (Davis-Kahan Kernel Mismatch) & Theorem 2a (Cold-Start Link RMSE) ===", flush=True)
    r12 = verify_theorem1_and_2a(num_worlds=300, seed=0)
    print(
        f"  Valid worlds: {r12['n_valid_worlds']} | "
        f"Thm 1 violations: {r12['theorem1_violations']} (max ratio={r12['theorem1_max_ratio']:.3f}, median={r12['theorem1_median_ratio']:.3f}) | "
        f"Thm 2a violations: {r12['theorem2a_violations']} (max ratio={r12['theorem2a_max_ratio']:.3f}, median={r12['theorem2a_median_ratio']:.3f})",
        flush=True,
    )

    print("\n=== Verifying Theorem 2b (Good-View vs Bad-View Nuisance Leakage) ===", flush=True)
    r2b = verify_theorem2b_nuisance(seed=0)
    print(f"  k-th world eigenvalue lambda_k = {r2b['lambda_k']:.3f} | Good-View world-explained fraction rho = {r2b['rho_good']:.3f}", flush=True)
    for beta, rho in zip(r2b["betas"], r2b["rho_bad"]):
        if abs(beta * 10 - round(beta * 10)) < 1e-6:
            marker = " <-- beta > lambda_k (nuisance steals dims!)" if beta > r2b["lambda_k"] else ""
            print(f"    Bad-View retention beta={beta:.2f} -> rho_bad={rho:.3f}{marker}", flush=True)

    print("\n=== Verifying Theorem 3 (Homophily-to-Heterophily Sweep: Identity vs Learned Predictor P_S) ===", flush=True)
    r3 = verify_theorem3_heterophily_sweep(n_nodes=800, n_blocks=4, dim=4, seed=0)
    print(f"  {'Homophily h':>11} | {'min_eig':>8} | {'Text-Cosine':>11} | {'Id-JEPA':>8} | {'Signed-JEPA':>11} | {'Neural-SIGReg+P_S':>17}", flush=True)
    print("  " + "-" * 79, flush=True)
    for row in r3["sweep"]:
        print(
            f"  {row['homophily']:>11.2f} | {row['min_eig']:>8.3f} | "
            f"{row['auc_text_cosine']:>11.3f} | {row['auc_identity_jepa']:>8.3f} | "
            f"{row['auc_signed_spectral_jepa']:>11.3f} | {row['auc_neural_sigreg_predictor_jepa']:>17.3f}",
            flush=True,
        )

    out_path = Path("outputs/theory_verification.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps({"thm1_2a": r12, "thm2b": r2b, "thm3": r3}, indent=2))
    print(f"\nSaved to {out_path}", flush=True)


if __name__ == "__main__":
    main()
