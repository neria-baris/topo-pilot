"""Exploratory topological pilot audit, closed history cohorts only.

Run with Python 3.10+, NumPy, and CPU PyTorch supporting weights_only=True.
Pass the local archive parent, not the Git repository. No project imports,
training, calibration, new histories, network requests, or archive writes.
Use --oracle-only to omit Torch and model weights. Results are written to stdout.
"""
import argparse
import csv
import json
import os
import sys
from pathlib import Path

for var in ["OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"]:
    os.environ[var] = "2"
import numpy as np


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def process(sigma, stay):
    x, y = np.indices((12, 12)).reshape(2, -1).astype(float)
    cx, cy = 0.5 + 2 * np.indices((6, 6)).reshape(2, -1)
    def wrapped(z):
        return ((z + 6) % 12) - 6
    dist2 = wrapped(x[:, None] - cx)**2 + (y[:, None] - cy)**2
    E = np.exp(-dist2 / (2 * sigma**2))
    E /= E.sum(1, keepdims=True)
    adj = np.abs(wrapped(x[:, None] - x)) + np.abs(y[:, None] - y)
    T = (adj == 1) * ((1 - stay) / 4)
    T += np.diag(1 - T.sum(1))
    c, g = [np.exp(2j * np.pi * z / 12) for z in (x, cx)]
    v = T @ E @ g
    alpha, beta = [(v * np.conj(c**k)).mean() for k in (1, 7)]
    assert np.max(abs(v - alpha*c - beta*c**7)) < 1e-13
    assert abs(alpha.imag) + abs(beta.real) < 1e-14
    return T, E, c, g, alpha.real, beta.imag


def posterior(w, T, E):
    b = np.full((len(w), len(T)), 1/len(T))
    for col in w.T:
        b = (b @ T) * E.T[col]
        b /= b.sum(1, keepdims=True)
    return b


def lookup(art, checkpoint):
    path = art / "Checkpoint" / checkpoint
    extra = read(path / "extra.json")
    assert extra["step"] == 5000
    obs = art / "ObservationSet" / extra["observation_id"]
    ids = read(obs / "meta.json")["parent_ids"]
    emission, = [art / "EmissionSpec" / k for k in ids if (art / "EmissionSpec" / k).is_dir()]
    with np.load(emission / "payload.npz") as d:
        perm = d["symbol_perm"]
        E = d["E"][:, perm]
    return int(extra["run_id"].split("-")[-1]), path / "state.pt", perm, E


def logits(path, perm, w):
    import torch
    import torch.nn.functional as F
    torch.set_num_threads(2)
    d = torch.load(path, map_location="cpu", weights_only=True)["model"]
    def apply(x, key, norm=False):
        a, b = d[key + ".weight"], d[key + ".bias"]
        return F.layer_norm(x, (128,), a, b) if norm else F.linear(x, a, b)
    def batch(ids):
        x = d["tok_emb.weight"][ids] + d["pos_emb.weight"]
        for i in range(4):
            k = f"blocks.{i}."
            z = apply(x, k + "ln1", True)
            qkv = apply(z, k + "attn.qkv").chunk(3, dim=-1)
            q, key, v = [t.reshape(len(ids), 33, 4, 32).transpose(1, 2) for t in qkv]
            a = F.scaled_dot_product_attention(q, key, v, is_causal=True)
            x = x + apply(a.transpose(1, 2).reshape(x.shape), k + "attn.proj")
            z = apply(x, k + "ln2", True)
            x = x + apply(F.gelu(apply(z, k + "fc_in")), k + "fc_out")
        z = apply(x[:, -1], "ln_final", True)
        return F.linear(z, d["unembed.weight"]).numpy()
    with torch.inference_mode():
        ids = torch.tensor(np.column_stack((np.full(len(w), 36), perm[w])), dtype=torch.long)
        return np.vstack([batch(b) for b in ids.split(128)]).astype(float)[:, perm]


def phase(x):
    return x / np.maximum(np.abs(x), 1e-14)


def audit(root, oracle_only):
    spec = [
        ("original", root/"k4b-store", 1.25, .2, "c3358e3cb9c352fb 98b0e703a337d513 036b670743ffbbaf"),
        ("selected", root/"hwsc-store", 1.75, .2, "a4cb0279bee92f52 71b118ba2c5e12cc 69c86a578ae8c1bc"),
        ("slow", root/"hwsg-store/worlds/W12-q1-s1.25-p0.8333333333333334", 1.25, 5/6, "0a9488b1dc729dda 61122f9aa8bb2f98 3562b2f6e669b263"),
        ("noisier", root/"hwsg-store/worlds/W12-q1-s2.0-p0.2", 2., .2, "64255d0bbf2947d5 50abf26a28872ff8 4cef688f44d83737")
    ]
    for name, store, sigma, stay, checkpoints in spec:
        art = (store if name != "original" else root/"topo-pilot") / "artifacts"
        s8 = read(store/"stages/S8/RESULT.json")
        with np.load(store/"stages/S7/HIST_test_b0.npz") as a:
            w = a["canon32"]
        assert len(w) == 3072 and w.shape[1] == 32
        T, E, c, g, alpha, beta = process(sigma, stay)
        b4, b8, b = [posterior(w[:, -k:], T, E) for k in (4, 8, 32)]
        m4, m8, m = [z @ c for z in (b4, b8, b)]
        q4, q8, q = [z @ T @ E for z in (b4, b8, b)]
        r = m-m4
        def dot(u, v):
            return float((u.conj() * v).real.mean())
        def kl(p):
            return float((q * np.log(q/p)).sum(1).mean())
        def record(label, z, pred=None, chart=None):
            u = phase(z)
            assert np.min(abs(u)) > .9999999
            # Conditional mean zero under any predictor using K tokens only.
            # Subtraction of log qK reduces sampling noise without changing the mean.
            extras = {}
            for K, qk in ((4, q4), (8, q8)):
                a = ((q - qk) * np.log(pred / qk)).sum(1) if pred is not None else None
                extras[f"response_{K}"] = None if a is None else a.mean()
                extras[f"response_{K}_se"] = None if a is None else a.std(ddof=1)/np.sqrt(len(w))
                gain = (q * np.log(pred / qk)).sum(1) if pred is not None else None
                extras[f"gain_{K}"] = None if gain is None else gain.mean()
                extras[f"gain_{K}_se"] = None if gain is None else gain.std(ddof=1)/np.sqrt(len(w))
                if pred is not None:
                    penalty = (qk * np.log(qk / pred)).sum(1)
                    assert np.max(np.abs(gain - a + penalty)) < 1e-12
                    assert penalty.min() > -1e-12
            return dict(world=name, rows=len(w), sigma=sigma, stay=stay, source=label,
                        alpha=alpha, beta=beta, error_bound=abs(beta/alpha),
                        C4=dot(u, r), alignment_with_m32=dot(u, phase(m)),
                        expected_cosine=dot(u, m),
                        excess_cosine_loss=dot(phase(m)-u, m),
                        KL_nats=kl(pred) if pred is not None else None,
                        chart_C4_minus=chart["point_minus"] if chart else None,
                        chart_C4_plus=chart["point_plus"] if chart else None,
                        chart_rows=chart["support"]["n_supported"] if chart else None, **extras)
        ref = record("oracle32", m, q)
        key = next(iter(s8["ratios"]))
        ref_saved = s8["per_model"][key]["point_minus"] / s8["ratios"][key]["EX_minus_over_delta4_orc"]
        assert abs(ref["C4"] - ref_saved) < 1e-12
        assert np.max(abs(q@g / alpha - m)) <= abs(beta/alpha) + 1e-13
        l1, l7 = [1 - (1-stay)/2 * (1-np.cos(j*np.pi/6)) for j in (1,7)]
        z2 = b @ T @ T @ E @ g
        assert np.max(abs((z2-l7*(q@g))/(alpha*(l1-l7)) - m)) < 1e-12
        yield ref
        yield record("oracle32_output", q@g, q)
        yield record("oracle4", m4, q4)
        yield record("oracle8", m8, q8)
        z8 = g[w[:, -8:]].sum(axis=1)
        z8[abs(z8) < 1e-10] = g[0]
        yield record("unordered8", z8)
        if oracle_only:
            continue
        for ck in checkpoints.split():
            seed, path, perm, archived = lookup(art, ck)
            assert np.max(abs(archived-E)) < 1e-12
            if name == "selected":
                # Cross-check our independent forward pass against stored paired effects.
                folder = root/"hwsu-store/stages/E2"
                twins = [np.load(folder/f"HIST_test_a{i}_b0.npz")["canon32"][:128] for i in (1, 2)]
                l1p, l2p = [logits(path, perm, t) for t in twins]
                d = np.load(folder/"ORACLE_E2_test.npz")["d"][:128]
                expected = np.load(folder/"PAIR_E2_test.npz")[f"A_{seed}"][:128]
                observed = 0.5 * ((l1p-l2p)*d).sum(1)
                assert np.max(np.abs(observed-expected)) < 2e-5
            L = logits(path, perm, w)
            p = np.exp(L - L.max(1, keepdims=True))
            p /= p.sum(1, keepdims=True)
            assert kl(p) < .1, "Check token permutation and model"
            saved = s8["per_model"][str(seed)]
            assert saved["point_minus"] <= saved["point_plus"]
            yield record(f"model_output_{seed}", p@g, p, saved)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--oracle-only", action="store_true")
    args = parser.parse_args()
    writer = None
    for row in audit(args.archive, args.oracle_only):
        if writer is None:
            writer = csv.DictWriter(sys.stdout, fieldnames=row, lineterminator="\n")
            writer.writeheader()
        writer.writerow(row)
        sys.stdout.flush()
