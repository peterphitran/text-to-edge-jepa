"""Controlled cold-start attribute-noise and missing-feature stress test.

Evaluates degradation of Text-Cosine, Sup-MLP, DEAL-Fused, Platonic Spectral-Pure (Q),
and Platonic Spectral-Bayes when unseen zero-edge test nodes arrive with:
  1. Isotropic Gaussian noise (relative norm sigma in {0.0, 0.5, 1.0, 2.0, 3.0})
  2. Random missing feature coordinates (mask fraction p in {0.0, 0.5, 0.75, 0.90, 0.95})

Tests the orthogonal-subspace denoising hypothesis: projecting d_T -> k via Q (k << d_T)
attenuates isotropic noise energy by k / d_T relative to full-dim Text-Cosine.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

from pgj.alignment import PlatonicAligner
from pgj.baselines import (
    score_deal_new_old,
    score_text_cosine,
    train_deal_encoders,
)
from pgj.data import load_tag_dataset, make_cold_start_split, sample_eval_negatives
from pgj.metrics import evaluate_link_ranking
from pgj.struct_jepa import compute_spectral_struct_jepa

import torch
import torch.nn as nn
import torch.nn.functional as F


CONFIGS = [
    ("cora", "sbert"),
    ("cora", "llmgpt_text-embedding-3-large"),
    ("wikics", "llmicl_primary"),
]
SEEDS = [0, 1, 2]
DIM = 128
NUM_NEG = 500
NOISE_LEVELS = [0.0, 0.5, 1.0, 2.0, 3.0]
MASK_LEVELS = [0.0, 0.5, 0.75, 0.90, 0.95]


def _train_mlp_model(text_emb, obs_nodes, obs_edges, hidden_dim=256, out_dim=128, epochs=150, lr=3e-3, seed=0):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    mu = text_emb[obs_nodes].mean(axis=0, keepdims=True)
    sd = text_emb[obs_nodes].std(axis=0, keepdims=True) + 1e-6
    x_all = torch.tensor((text_emb - mu) / sd, dtype=torch.float32, device=dev)

    class LinkMLP(nn.Module):
        def __init__(self, in_d, hid_d, out_d):
            super().__init__()
            self.net = nn.Sequential(
                nn.Linear(in_d, hid_d), nn.GELU(), nn.Dropout(0.2), nn.Linear(hid_d, out_d)
            )
        def forward(self, x):
            return F.normalize(self.net(x), dim=-1)

    model = LinkMLP(x_all.shape[1], hidden_dim, out_dim).to(dev)
    temp = nn.Parameter(torch.tensor(5.0, device=dev))
    opt = torch.optim.AdamW(list(model.parameters()) + [temp], lr=lr, weight_decay=1e-4)
    u_pos = torch.tensor(obs_edges[:, 0], dtype=torch.long, device=dev)
    v_pos = torch.tensor(obs_edges[:, 1], dtype=torch.long, device=dev)
    n_e = len(obs_edges)
    model.train()
    for _ in range(epochs):
        nu = torch.tensor(rng.choice(obs_nodes, size=n_e * 3, replace=True), dtype=torch.long, device=dev)
        nv = torch.tensor(rng.choice(obs_nodes, size=n_e * 3, replace=True), dtype=torch.long, device=dev)
        z = model(x_all)
        pl = (z[u_pos] * z[v_pos]).sum(-1) * temp
        nl = (z[nu] * z[nv]).sum(-1) * temp
        loss = (
            F.binary_cross_entropy_with_logits(pl, torch.ones_like(pl))
            + F.binary_cross_entropy_with_logits(nl, torch.zeros_like(nl))
        )
        opt.zero_grad(); loss.backward(); opt.step()
    model.eval()
    return model, mu, sd, dev


def _train_deal_model(text_emb, obs_nodes, obs_edges, hidden_dim=256, out_dim=128, epochs=200, lr=3e-3, seed=0):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    n_all = len(text_emb)
    n_obs = len(obs_nodes)
    node_to_local = np.full(n_all, -1, dtype=np.int64)
    node_to_local[obs_nodes] = np.arange(n_obs, dtype=np.int64)
    mu = text_emb[obs_nodes].mean(axis=0, keepdims=True)
    sd = text_emb[obs_nodes].std(axis=0, keepdims=True) + 1e-6
    x_obs = torch.tensor((text_emb[obs_nodes] - mu) / sd, dtype=torch.float32, device=dev)

    class AttrEncoder(nn.Module):
        def __init__(self, in_d, hid_d, out_d):
            super().__init__()
            self.net = nn.Sequential(
                nn.Linear(in_d, hid_d), nn.ELU(), nn.Dropout(0.2), nn.Linear(hid_d, out_d)
            )
        def forward(self, x):
            return F.normalize(self.net(x), dim=-1)

    h_a = AttrEncoder(text_emb.shape[1], hidden_dim, out_dim).to(dev)
    h_s = nn.Embedding(n_obs, out_dim).to(dev)
    nn.init.normal_(h_s.weight, std=0.1)
    gamma = nn.Parameter(torch.tensor(6.0, device=dev))
    bias = nn.Parameter(torch.tensor(0.0, device=dev))
    opt = torch.optim.AdamW(list(h_a.parameters()) + list(h_s.parameters()) + [gamma, bias], lr=lr, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs, eta_min=lr * 0.05)

    u_loc = node_to_local[obs_edges[:, 0]]
    v_loc = node_to_local[obs_edges[:, 1]]
    u_pos = torch.tensor(u_loc, dtype=torch.long, device=dev)
    v_pos = torch.tensor(v_loc, dtype=torch.long, device=dev)
    n_e = len(obs_edges)
    obs_deg_loc = np.bincount(np.concatenate([u_loc, v_loc]), minlength=n_obs)
    non_iso_t = torch.tensor(np.where(obs_deg_loc > 0)[0], dtype=torch.long, device=dev)

    def _pl(z1, z2, nu, nv):
        ps = (z1[u_pos] * z2[v_pos]).sum(-1) * gamma + bias
        ns = (z1[nu] * z2[nv]).sum(-1) * gamma + bias
        return F.binary_cross_entropy_with_logits(ps, torch.ones_like(ps)) + F.binary_cross_entropy_with_logits(ns, torch.zeros_like(ns))

    h_a.train(); h_s.train()
    for _ in range(epochs):
        nu = torch.tensor(rng.integers(0, n_obs, size=n_e * 3), dtype=torch.long, device=dev)
        nv = torch.tensor(rng.integers(0, n_obs, size=n_e * 3), dtype=torch.long, device=dev)
        za = h_a(x_obs)
        zs = F.normalize(h_s.weight, dim=-1)
        loss = _pl(zs, zs, nu, nv) + _pl(za, za, nu, nv) + 0.5 * (_pl(zs, za, nu, nv) + _pl(za, zs, nu, nv)) + 0.2 * (1.0 - (zs[non_iso_t] * za[non_iso_t]).sum(-1)).mean()
        opt.zero_grad(); loss.backward(); opt.step(); sched.step()

    h_a.eval(); h_s.eval()
    with torch.no_grad():
        zs_obs = F.normalize(h_s.weight, dim=-1).cpu().numpy().astype(np.float64)
        zs_obs[obs_deg_loc == 0] = 0.0
        z_struct = np.zeros((n_all, out_dim), dtype=np.float64)
        z_struct[obs_nodes] = zs_obs
    return h_a, z_struct, mu, sd, dev


def _embed_nn(model, text_emb, mu, sd, dev):
    with torch.no_grad():
        x = torch.tensor((text_emb - mu) / sd, dtype=torch.float32, device=dev)
        return model(x).cpu().numpy().astype(np.float64)


def run() -> None:
    t0 = time.time()
    out = {}

    for ds_name, enc_name in CONFIGS:
        key = f"{ds_name}/{enc_name}"
        num_nodes, edges, text_emb, _ = load_tag_dataset(ds_name, text_encoder=enc_name)
        d_t = text_emb.shape[1]
        print(f"\n=== {key} (d_T={d_t}, k={DIM}, sqrt(k/d_T)={np.sqrt(DIM/d_t):.2f}) ===", flush=True)

        noise_acc = {s: {m: [] for m in ["Text-Cosine", "Sup-MLP", "DEAL-Fused", "Spectral-Pure", "Spectral-Bayes"]} for s in NOISE_LEVELS}
        mask_acc = {p: {m: [] for m in ["Text-Cosine", "Sup-MLP", "DEAL-Fused", "Spectral-Pure", "Spectral-Bayes"]} for p in MASK_LEVELS}

        for seed in SEEDS:
            split = make_cold_start_split(num_nodes, edges, seed=seed)
            obs_local_non_iso = np.where(split.obs_deg[split.obs_nodes] > 0)[0]
            val_negs = sample_eval_negatives(split.val_new_old, split.obs_nodes, split.all_adj, 1, 0, NUM_NEG, 100 + seed)
            test_negs = sample_eval_negatives(split.test_new_old, split.obs_nodes, split.all_adj, 1, 0, NUM_NEG, 200 + seed)

            # Train all models ONCE on clean V_obs
            s_spec, _ = compute_spectral_struct_jepa(num_nodes, split.obs_edges, split.obs_nodes, dim=DIM)
            al_spec = PlatonicAligner.fit(
                s_spec[split.obs_nodes], text_emb[split.obs_nodes], obs_local_non_iso,
                text_whiten=False, struct_whiten=False,
            )
            # Tune tau0 & DEAL alpha strictly on clean val_new_old
            best_tau, best_mrr = 3.0, -1.0
            for tau0 in [0.5, 1.0, 2.0, 4.0, 8.0, 16.0]:
                vp, vn = al_spec.score_new_old_bayes_fused(
                    s_spec, text_emb, split.obs_deg, split.obs_nodes, split.val_new_old, val_negs, tau0=tau0, seed=seed
                )
                m = evaluate_link_ranking(vp, vn)["mrr"]
                if m > best_mrr:
                    best_mrr, best_tau = m, tau0

            mlp_model, mlp_mu, mlp_sd, mlp_dev = _train_mlp_model(text_emb, split.obs_nodes, split.obs_edges, seed=seed)
            deal_ha, deal_zs, deal_mu, deal_sd, deal_dev = _train_deal_model(text_emb, split.obs_nodes, split.obs_edges, seed=seed)
            deal_za_clean = _embed_nn(deal_ha, text_emb, deal_mu, deal_sd, deal_dev)
            best_alpha, best_dm = 0.5, -1.0
            for a in [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]:
                vp, vn = score_deal_new_old(deal_za_clean, deal_zs, split.val_new_old, val_negs, alpha_struct=a)
                m = evaluate_link_ranking(vp, vn)["mrr"]
                if m > best_dm:
                    best_dm, best_alpha = m, a

            # Per-coordinate RMS of observed text for scale-invariant Gaussian noise (noise_norm == sigma * signal_norm)
            sig_norm = float(np.mean(np.linalg.norm(text_emb[split.obs_nodes], axis=1)))
            coord_std = sig_norm / np.sqrt(d_t)

            def _eval_corrupted(t_corr: np.ndarray, bucket: dict):
                tc_p, tc_n = score_text_cosine(t_corr, split.test_new_old, test_negs, 1, 0)
                bucket["Text-Cosine"].append(evaluate_link_ranking(tc_p, tc_n)["mrr"])

                z_mlp = _embed_nn(mlp_model, t_corr, mlp_mu, mlp_sd, mlp_dev)
                mp = np.sum(z_mlp[split.test_new_old[:, 1]] * z_mlp[split.test_new_old[:, 0]], axis=1)
                mn = np.einsum("ek,enk->en", z_mlp[split.test_new_old[:, 1]], z_mlp[test_negs])
                bucket["Sup-MLP"].append(evaluate_link_ranking(mp, mn)["mrr"])

                z_da = _embed_nn(deal_ha, t_corr, deal_mu, deal_sd, deal_dev)
                dp, dn = score_deal_new_old(z_da, deal_zs, split.test_new_old, test_negs, alpha_struct=best_alpha)
                bucket["DEAL-Fused"].append(evaluate_link_ranking(dp, dn)["mrr"])

                sp_p, sp_n = al_spec.score_new_old(s_spec, t_corr, split.test_new_old, test_negs)
                bucket["Spectral-Pure"].append(evaluate_link_ranking(sp_p, sp_n)["mrr"])

                sb_p, sb_n = al_spec.score_new_old_bayes_fused(
                    s_spec, t_corr, split.obs_deg, split.obs_nodes, split.test_new_old, test_negs, tau0=best_tau, seed=seed
                )
                bucket["Spectral-Bayes"].append(evaluate_link_ranking(sb_p, sb_n)["mrr"])

            # 1. Gaussian noise sweep on unseen test nodes ONLY
            for sigma in NOISE_LEVELS:
                rng = np.random.default_rng(1000 + seed * 31 + int(sigma * 100))
                t_c = text_emb.copy()
                if sigma > 0:
                    noise = rng.normal(0.0, sigma * coord_std, size=(len(split.test_nodes), d_t)).astype(np.float32)
                    t_c[split.test_nodes] = t_c[split.test_nodes] + noise
                _eval_corrupted(t_c, noise_acc[sigma])

            # 2. Missing feature coordinate masking sweep on unseen test nodes ONLY
            for p_mask in MASK_LEVELS:
                rng = np.random.default_rng(2000 + seed * 31 + int(p_mask * 100))
                t_c = text_emb.copy()
                if p_mask > 0:
                    keep = (rng.random((len(split.test_nodes), d_t)) >= p_mask).astype(np.float32)
                    t_c[split.test_nodes] = t_c[split.test_nodes] * keep
                _eval_corrupted(t_c, mask_acc[p_mask])

        out[key] = {
            "d_T": d_t,
            "noise": {str(s): {m: float(np.mean(v)) for m, v in d.items()} for s, d in noise_acc.items()},
            "mask": {str(p): {m: float(np.mean(v)) for m, v in d.items()} for p, d in mask_acc.items()},
        }
        print("  Gaussian noise (sigma -> MRR):")
        for s in NOISE_LEVELS:
            r = out[key]["noise"][str(s)]
            print(f"    sigma={s:3.1f} | TC={r['Text-Cosine']:.3f} MLP={r['Sup-MLP']:.3f} DEAL={r['DEAL-Fused']:.3f} PureQ={r['Spectral-Pure']:.3f} Bayes={r['Spectral-Bayes']:.3f}", flush=True)
        print("  Missing feature coords (p_mask -> MRR):")
        for p_m in MASK_LEVELS:
            r = out[key]["mask"][str(p_m)]
            print(f"    mask={int(p_m*100):2d}% | TC={r['Text-Cosine']:.3f} MLP={r['Sup-MLP']:.3f} DEAL={r['DEAL-Fused']:.3f} PureQ={r['Spectral-Pure']:.3f} Bayes={r['Spectral-Bayes']:.3f}", flush=True)

    out_path = Path("outputs/attribute_noise_stress.json")
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nDone in {time.time() - t0:.1f}s -> {out_path}", flush=True)


if __name__ == "__main__":
    run()
