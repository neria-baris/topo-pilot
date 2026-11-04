"""Author A (job 0271): carrier algebra, D / D_eta fits, probes (folds, ridge, projections)."""

from __future__ import annotations  # noqa: I001

import numpy as np
import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate


def _planted(n=400, d=128, seed=0):
    rng = np.random.default_rng(seed)
    phi = rng.uniform(0, 2 * np.pi, n)
    E = np.linalg.qr(rng.normal(size=(d, 8)))[0]
    a = 5 * E[:, 6][None] + np.cos(phi)[:, None] * E[:, 0] + np.sin(phi)[:, None] * E[:, 1]
    a = a + 0.3 * (np.cos(2 * phi)[:, None] * E[:, 2] + np.sin(2 * phi)[:, None] * E[:, 3])
    a = a + 0.2 * (np.cos(3 * phi)[:, None] * E[:, 4] + np.sin(3 * phi)[:, None] * E[:, 5])
    return a, phi, E


def test_fit_carrier_exact_planted():
    c = hb("hwbm_carrier")
    a, phi, E = _planted()
    car = c.fit_carrier(a, phi, np.ones(len(phi), bool))
    assert np.allclose(car.a0, 5 * E[:, 6], atol=1e-10)
    assert car.B1.shape == (128, 2) and car.B.shape == (128, 6)
    assert np.abs(car.B1_pinv @ car.B1 - np.eye(2)).max() < 1e-12
    assert np.allclose(car.B1[:, 0], E[:, 0], atol=1e-10) and np.allclose(car.B1[:, 1], E[:, 1], atol=1e-10)
    # N is orthogonal to B1 and orthonormal
    assert np.abs(car.B1.T @ car.N).max() < 1e-10
    assert np.abs(car.N.T @ car.N - np.eye(car.N.shape[1])).max() < 1e-10
    assert car.N.shape[1] == 4


def test_fit_carrier_unidentifiable():
    c = hb("hwbm_carrier")
    rng = np.random.default_rng(1)
    phi = rng.uniform(0, 2 * np.pi, 100)
    a = rng.normal(size=(100, 128)) * 1e-3 + 1.0  # no phase dependence
    # force a rank deficiency: phase never varies
    with raises_gate("INCONCLUSIVE/CARRIER_UNIDENTIFIABLE"):
        c.fit_carrier(a, np.zeros(100), np.ones(100, bool))
    _ = phi


def test_carrier_coords_identities_and_toy():
    c = hb("hwbm_carrier")
    a, phi, _ = _planted(seed=2)
    car = c.fit_carrier(a, phi, np.ones(len(phi), bool))
    cc = c.carrier_coords(car, a)
    assert np.abs(car.B1.T @ cc["a_perp"]).max() < 1e-10
    assert np.abs(cc["a_par"] + cc["a_perp"] - (a - car.a0)).max() < 1e-10
    P = car.B1 @ car.B1_pinv
    assert np.abs(P @ P - P).max() < 1e-10 and np.abs(P - P.T).max() < 1e-10
    assert cc["c"].shape == (len(phi), 2)
    # inputs not mutated
    a2 = a.copy()
    c.carrier_coords(car, a)
    assert np.array_equal(a, a2)


def test_fit_D_known():
    c = hb("hwbm_carrier")
    rng = np.random.default_rng(3)
    cc = rng.normal(size=(300, 2))
    mu = 0.5 * (cc[:, 0] + 1j * cc[:, 1])
    assert np.allclose(c.fit_D(cc, mu), 0.5 * np.eye(2), atol=1e-12)
    mu = cc[:, 0] - 1j * cc[:, 1]
    assert np.allclose(c.fit_D(cc, mu), np.diag([1.0, -1.0]), atol=1e-12)
    assert np.allclose(c.fit_D_eta(cc, 2 * cc), 2 * np.eye(2), atol=1e-12)
    # general 2x2 recovered, no intercept (a constant offset would bias a with-intercept-free fit)
    M = np.array([[0.3, -0.2], [0.1, 0.4]])
    Y = cc @ M.T
    assert np.allclose(c.fit_D(cc, Y[:, 0] + 1j * Y[:, 1]), M, atol=1e-12)
    with raises_gate("INCONCLUSIVE/CARRIER_UNIDENTIFIABLE"):
        c.fit_D(np.stack([cc[:, 0], cc[:, 0]], 1), cc[:, 0] + 0j)


def test_moment_estimate():
    c = hb("hwbm_carrier")
    z, mu_hat, r = c.moment_estimate(np.eye(2), np.array([[3.0, 4.0], [0.0, 0.0]]), 1.0)
    assert z[0] == 3 + 4j and r[0] == pytest.approx(5.0)
    assert mu_hat[0] == pytest.approx(np.arctan2(4, 3))
    assert mu_hat[1] == 0.0 and r[1] == 0.0  # zero rule
    z2, m2, _ = c.moment_estimate(np.eye(2), np.array([[1e-14, 0.0]]), 1.0)
    assert m2[0] == 0.0


def test_contiguous_folds():
    p = hb("hwbm_probes")
    f = p.contiguous_folds(10, 5)
    assert [list(h) for _, h in f] == [[0, 1], [2, 3], [4, 5], [6, 7], [8, 9]]
    for tr, he in f:
        assert set(tr).isdisjoint(he) and len(tr) + len(he) == 10
    f = p.contiguous_folds(13, 5)
    sizes = [len(h) for _, h in f]
    assert max(sizes) - min(sizes) <= 1 and sum(sizes) == 13
    assert sorted(np.concatenate([h for _, h in f]).tolist()) == list(range(13))
    for _, h in f:
        assert np.all(np.diff(h) == 1)


def test_fit_ridge_known_and_closed_form():
    p = hb("hwbm_probes")
    X = np.array([[-1.0], [1.0]])
    Y = np.array([[-1.0], [1.0]])
    m = p.fit_ridge(X, Y, 1.0, (np.zeros(1), np.ones(1)))
    pred = p.predict(m, np.array([[1.0], [0.0], [-1.0]]))
    assert pred[:, 0] == pytest.approx([2 / 3, 0.0, -2 / 3], abs=1e-12)
    # random check against closed form, with CAL standardisation
    rng = np.random.default_rng(4)
    X = rng.normal(size=(60, 4)) * [1, 2, 3, 0.5] + 2
    Y = X @ rng.normal(size=(4, 3)) + 1.5
    mean, sd = X.mean(0), X.std(0)
    m = p.fit_ridge(X, Y, 0.1, (mean, sd))
    Xc = (X - mean) / sd
    Yc = Y - Y.mean(0)
    Wref = np.linalg.solve(Xc.T @ Xc + 0.1 * np.eye(4), Xc.T @ Yc)
    ref = Xc @ Wref + Y.mean(0)
    assert np.allclose(p.predict(m, X), ref, atol=1e-10)
    # constant column: sd <= 1e-12 -> scale 1 (no division blowup)
    Xk = np.column_stack([X, np.full(60, 3.0)])
    m2 = p.fit_ridge(Xk, Y, 0.1, (Xk.mean(0), Xk.std(0)))
    assert np.all(np.isfinite(p.predict(m2, Xk)))


def test_projections():
    p = hb("hwbm_probes")
    out = p.project_disk(np.array([3 + 4j, 0.3 + 0.1j]))
    assert abs(out[0] - (0.6 + 0.8j)) < 1e-15 and out[1] == 0.3 + 0.1j
    s = p.project_simplex(np.array([[0.5, 0.5, 0.5], [2.0, 0.0, 0.0], [0.2, 0.3, 0.5]]))
    assert np.allclose(s[0], 1 / 3) and np.allclose(s[1], [1, 0, 0]) and np.allclose(s[2], [0.2, 0.3, 0.5])
    # brute force Euclidean projection check: sum 1, nonneg
    z = np.random.default_rng(5).normal(size=(20, 6))
    s = p.project_simplex(z)
    assert np.all(s >= -1e-15) and np.allclose(s.sum(1), 1)
    for i in range(20):
        cand = np.random.default_rng(i).dirichlet(np.ones(6), size=200)
        assert np.all(((cand - z[i]) ** 2).sum(1) >= ((s[i] - z[i]) ** 2).sum() - 1e-12)
    assert np.allclose(p.clip_unit(np.array([-0.5, 0.3, 1.7])), [0, 0.3, 1])
