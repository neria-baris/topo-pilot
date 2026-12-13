"""Recompute oracle scales and compare short-window controls in topo-pilot.

Usage: python history_audit.py PATH_TO_PROJECT_PARENT > history_audit.csv
Requires Python 3.10+ and NumPy. The path must contain the original local
k4b-store, hwsc-store, hwsg-store and hwsu-store. No project code is imported.
Read only the finished endpoint data, never sealed or validation data.

Exploratory reanalysis on reused test histories. Suffix lengths, decay factors,
and pooling rules were explored after seeing results. Standard errors are
descriptive iid row (or pair) errors for fixed fitted models and charts.
These are diagnostic controls with access to the true observation map or
the known HMM, not baselines trained under the transformers' constraints.
"""
from __future__ import annotations

import csv
import json
import os
import sys
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import numpy as np


WORLDS = (
    ("w0", "k4b-store", 1.25, 0.2),
    ("w*", "hwsc-store", 1.75, 0.2),
    ("lo", "hwsg-store/worlds/W12-q1-s1.25-p0.8333333333333334", 1.25, 5/6),
    ("mid", "hwsg-store/worlds/W12-q1-s2.0-p0.2", 2.0, 0.2),
)
WINDOWS = (4, 5, 6, 7, 8, 9, 10, 12, 16, 32)
FIELDS = ("world", "n", "metric", "source", "mean", "mean_se", "oracle_mean",
          "ratio", "ratio_se", "zero_resultants", "mean_cos_to_full_phase")


def coords(n):
    return np.indices((n, n)).reshape(2, -1).T


STATES = coords(12)
CENTERS = 0.5 + 2 * coords(6)
PHASE = np.exp(2j * np.pi * STATES[:, 0] / 12)
TOKEN = np.exp(2j * np.pi * CENTERS[:, 0] / 12)


def distances(points):
    d = np.abs(STATES[:, None] - points[None, :])
    d[:, :, 0] = np.minimum(d[:, :, 0], 12 - d[:, :, 0])
    return d


def law(sigma, p):
    t = (distances(STATES).sum(axis=2) == 1) * ((1 - p) / 4)
    t += np.diag(1 - t.sum(axis=1))
    e = np.exp(-(distances(CENTERS)**2).sum(axis=2) / (2 * sigma**2))
    return t, e / e.sum(axis=1, keepdims=True)


def filter_suffix(h, k, t, e):
    # Uniform stationary state law at the first observation in the suffix.
    b = e.T[h[:, -k]]
    for j in range(1 - k, 0):
        b = (b @ t) * e.T[h[:, j]]
        b /= b.sum(axis=1, keepdims=True)
    return b / b.sum(axis=1, keepdims=True)


def unit(z):
    # Fix a deterministic, order-independent phase in exact or numerical ties.
    value = np.where(np.abs(z) < 1e-10, TOKEN[0], z)
    return value / np.abs(value)


def dot(a, b):
    return np.real(a * np.conj(b))


def histories(path):
    with np.load(path, allow_pickle=False) as a:
        return a["canon32"]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def se(x):
    return x.std(ddof=1) / np.sqrt(len(x))


def emit(writer, world, metric, source, oracle, values, **extra):
    mean = np.mean(values)
    ratio = mean / oracle.mean()
    obj = dict(world=world, n=len(oracle), metric=metric, source=source, mean=mean,
               ratio=ratio, oracle_mean=oracle.mean(), **extra)
    if np.ndim(values):
        obj.update(mean_se=se(values), ratio_se=se(values - ratio * oracle) / oracle.mean())
    writer.writerow(obj)


def phase_audit(writer, path, name, sigma, p):
    report = read_json(path / "stages/S8/RESULT.json")
    h = histories(path / "stages/S7/HIST_test_b0.npz")
    if len(h) != report["N"]:
        raise ValueError("History count differs from the report")
    t, e = law(sigma, p)
    m = {k: filter_suffix(h, k, t, e) @ PHASE for k in WINDOWS}
    r = m[32] - m[4]
    u = unit(m[32])
    oracle = dot(u, r)
    np.testing.assert_allclose(
        [oracle.mean(), np.abs(r).mean()],
        [report["controls"]["delta4_orc"]["all"]["point"], report["fresh_B4"]["point"]],
        atol=1e-12, rtol=0,
    )
    for key, result in report["per_model"].items():
        # The published model point estimate, not a new forward pass.
        emit(writer, name, "Delta4", "reported_" + key, oracle, result["point_minus"])

    def control(label, z):
        emit(writer, name, "Delta4", label, oracle, dot(unit(z), r),
             zero_resultants=int((np.abs(z) < 1e-10).sum()),
             mean_cos_to_full_phase=dot(unit(z), u).mean())

    for k in WINDOWS:
        control(f"Bayes_suffix_{k}", m[k])
    for k in (5, 6, 8, 12):
        control(f"unordered_{k}", TOKEN[h[:, -k:]].sum(axis=1))
    for a in (0.5, 2/3, 0.7, 0.75, 0.8, 0.9):
        control(f"decay_{a:.6g}", TOKEN[h] @ a**np.arange(h.shape[1] - 1, -1, -1))
    control("residual_bound", r)


def pair_audit(writer, path):
    h1, h2 = (histories(path / f"HIST_test_a{i}_b0.npz") for i in (1, 2))
    np.testing.assert_array_equal(h1[:, -4:], h2[:, -4:])
    t, e = law(1.75, 0.2)

    def predict(h, k):
        return filter_suffix(h, k, t, e) @ t @ e

    q1, q2 = predict(h1, 32), predict(h2, 32)
    delta = q1 - q2

    def score(a, b):
        return 0.5 * (delta * np.log(a / b)).sum(axis=1)

    oracle = score(q1, q2)
    with np.load(path / "ORACLE_E2_test.npz", allow_pickle=False) as ref:
        np.testing.assert_allclose(oracle, ref["G"], atol=1e-12, rtol=0)
        np.testing.assert_allclose(delta, ref["d"], atol=1e-12, rtol=0)
    report = read_json(path / "REPORT.json")
    with np.load(path / "PAIR_E2_test.npz", allow_pickle=False) as ref:
        for key, estimate in report["descriptives"]["theta_hat"].items():
            values = ref["A_" + key]
            np.testing.assert_allclose(values.mean() / oracle.mean(), estimate, atol=1e-12, rtol=0)
            emit(writer, "w*", "response", "stored_" + key, oracle, values)
    for k in WINDOWS:
        values = score(predict(h1, k), predict(h2, k))
        emit(writer, "w*", "response", f"Bayes_suffix_{k}", oracle, values)


def main(root):
    writer = csv.DictWriter(sys.stdout, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    for name, directory, sigma, p in WORLDS:
        phase_audit(writer, root / directory, name, sigma, p)
    pair_audit(writer, root / "hwsu-store/stages/E2")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
