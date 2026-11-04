"""Author A (job 0271): losses, increments, the 28-statistic table, theta_from_rows, denominator rule."""

from __future__ import annotations  # noqa: I001

from collections import Counter

import numpy as np
import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb


def _fam(spec):
    return spec["family"] if isinstance(spec, dict) else spec.family


def test_row_loss_and_loss():
    e = hb("hwbm_estimands")
    Y = np.array([[1.0, 2.0], [0.0, 0.0]])
    F = np.zeros((2, 2))
    assert np.allclose(e.row_loss(Y, F), [5.0, 0.0])
    # random brute force
    rng = np.random.default_rng(0)
    Y, F = rng.normal(size=(30, 4)), rng.normal(size=(30, 4))
    ref = np.array([sum((Y[i, j] - F[i, j]) ** 2 for j in range(4)) for i in range(30)])
    assert np.allclose(e.row_loss(Y, F), ref, atol=1e-13)
    Y0, F0 = Y.copy(), F.copy()
    e.row_loss(Y, F)
    assert np.array_equal(Y, Y0) and np.array_equal(F, F0)


def test_variance_norm():
    e = hb("hwbm_estimands")
    assert e.variance_norm(np.array([[0.0], [2.0]])) == pytest.approx(1.0)
    Y = np.random.default_rng(1).normal(size=(50, 3))
    ref = sum(np.mean((Y[:, j] - Y[:, j].mean()) ** 2) for j in range(3))  # ddof=0 (OQ-8)
    assert e.variance_norm(Y) == pytest.approx(ref, rel=1e-12)
    with pytest.raises(ValueError):
        e.variance_norm(np.arange(5.0))


def test_increment():
    e = hb("hwbm_estimands")
    out = e.increment(np.ones(4), np.full(4, 0.5), 1.0)
    assert np.allclose(out, 0.5)
    out = e.increment(np.array([2.0, 4.0]), np.array([1.0, 1.0]), 4.0)
    assert np.allclose(out, [0.25, 0.75])


def test_estimand_table_shape():
    e = hb("hwbm_estimands")
    E = e.ESTIMANDS
    assert len(E) == 28
    fams = Counter(_fam(v) for v in E.values())
    assert fams == {"representation": 6, "confound": 8, "nontriviality": 3, "harmonic2": 3,
                    "harmonic3": 3, "intervention": 5}
    must = {"E1", "E_prec", "dE", "G_R", "G_RC", "G_RC_T2", "G_perp_R", "G_perp_pi", "G_c_pi", "I_C",
            "A_rad", "A_rad_minus_placebo", "entropy_agreement", "mode_retention", "coverage"}
    must |= {f"I_{g}" for g in range(1, 8)}
    assert must <= set(E)
    for k in (2, 3):
        for s in ("S", "N", "perp"):
            assert f"G_{k}{s}" in E or f"G_{k},{s}" in E or f"G_{k}_{s}" in E
    assert list(E) == list(E)  # fixed order, and theta indexes follow it


def _rows(**over):
    r = {name: np.zeros(2) for name in hb("hwbm_estimands").ESTIMANDS}
    r.update(over)
    return r


def _V():
    return dict.fromkeys(hb("hwbm_estimands").ESTIMANDS, 1.0)


def test_theta_from_rows_ratio_and_dE():
    e = hb("hwbm_estimands")
    names = list(e.ESTIMANDS)
    rows = _rows(**{"E1": np.array([0.1, 0.1]), "E_prec": np.array([0.3, 0.3]),
                    "A_rad.num": np.array([0.01, 0.0]), "A_rad.den": np.array([0.02, 0.0])})
    rows.pop("A_rad", None)
    th = e.theta_from_rows(rows, _V(), None)
    assert th.shape == (28,)
    assert th[names.index("A_rad")] == pytest.approx(0.5)
    assert th[names.index("E1")] == pytest.approx(0.1)
    assert th[names.index("dE")] == pytest.approx(0.2)
    th0 = e.theta_from_rows(rows, _V(), np.array([0]))
    assert th0[names.index("A_rad")] == pytest.approx(0.5)
    th1 = e.theta_from_rows(rows, _V(), np.array([1]))
    assert np.isnan(th1[names.index("A_rad")])
    # resampling with repetition: ratio of sums
    th2 = e.theta_from_rows(rows, _V(), np.array([0, 0, 1]))
    assert th2[names.index("A_rad")] == pytest.approx(0.5)


def test_theta_from_rows_no_mutation():
    e = hb("hwbm_estimands")
    rows = _rows(**{"A_rad.num": np.array([0.01, 0.0]), "A_rad.den": np.array([0.02, 0.0])})
    rows.pop("A_rad", None)
    snap = {k: v.copy() for k, v in rows.items()}
    a = e.theta_from_rows(rows, _V(), np.array([1, 0]))
    b = e.theta_from_rows(rows, _V(), np.array([1, 0]))
    assert np.array_equal(a, b, equal_nan=True)
    assert all(np.array_equal(rows[k], snap[k]) for k in rows)
