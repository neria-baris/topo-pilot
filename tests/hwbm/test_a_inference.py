"""Author A (job 0271): bootstrap indices, simultaneous bounds, VAL report, projected power, rung rule."""

from __future__ import annotations  # noqa: I001

import math
from statistics import NormalDist

import numpy as np
import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb

PHI = NormalDist().cdf


def test_index_stream():
    i = hb("hwbm_inference")
    a = [x.copy() for x in i.index_stream(7, 5, np.random.default_rng(1))]
    b = [x.copy() for x in i.index_stream(7, 5, np.random.default_rng(1))]
    assert len(a) == 5 and all(np.array_equal(x, y) for x, y in zip(a, b))
    assert all(x.shape == (7,) and x.min() >= 0 and x.max() < 7 for x in a)
    ref = np.random.default_rng(1)
    assert np.array_equal(a[0], ref.integers(0, 7, size=7))  # c1_means idiom
    assert all(np.all(x == 0) for x in i.index_stream(1, 3, np.random.default_rng(2)))


def test_bootstrap_theta():
    i = hb("hwbm_inference")
    data = np.array([0.0, 1.0])
    f = lambda idx: np.array([data[idx].mean()])  # noqa: E731
    out = i.bootstrap_theta(f, 2, 4000, np.random.default_rng(3))
    assert out.shape == (4000, 1)
    assert out.std(ddof=1) == pytest.approx(0.5 / math.sqrt(2), rel=0.05)
    assert i.bootstrap_theta(f, 2, 1, np.random.default_rng(3)).shape == (1, 1)


def _q95_inverted(x):
    x = np.sort(x)
    n = len(x)
    return x[math.ceil(0.95 * n) - 1]


def test_simultaneous_bounds_single_coordinate():
    i = hb("hwbm_inference")
    boot = np.tile([-1.0, 0.0, 1.0], 100).reshape(-1, 1) + 0.5
    hat = np.array([0.5])
    r = i.simultaneous_bounds(hat, boot, np.zeros(1), alpha=0.05)
    se = boot.std(ddof=1)
    assert r["se"][0] == pytest.approx(se)
    hw = _q95_inverted(np.abs(boot[:, 0] - 0.5))
    assert (r["upper"][0] - r["lower"][0]) / 2 == pytest.approx(hw, rel=1e-12)
    assert r["c_alpha"] == pytest.approx(hw / se, rel=1e-12)


def test_simultaneous_bounds_max_over_coordinates_and_eps():
    i = hb("hwbm_inference")
    rng = np.random.default_rng(4)
    boot = rng.normal(size=(2000, 4)) * [0.1, 0.2, 0.05, 0.3] + [1, 2, 3, 4]
    hat = boot.mean(0)
    eps = np.array([0.0, 0.01, 0.02, 0.0])
    r = i.simultaneous_bounds(hat, boot, eps, alpha=0.05)
    se = boot.std(0, ddof=1)
    T = np.abs((boot - hat) / se).max(1)
    c = _q95_inverted(T)
    assert r["c_alpha"] == pytest.approx(c, rel=1e-12)
    assert np.allclose(r["upper"], hat + c * se + eps, atol=1e-12)
    assert np.allclose(r["lower"], hat - c * se - eps, atol=1e-12)
    # simultaneous widening >= marginal
    assert c > 1.64
    # eps widens exactly additively
    r0 = i.simultaneous_bounds(hat, boot, np.zeros(4), alpha=0.05)
    assert np.allclose(r["upper"] - r0["upper"], eps, atol=1e-12)
    b0 = boot.copy()
    i.simultaneous_bounds(hat, boot, eps, alpha=0.05)
    assert np.array_equal(b0, boot)


def test_simultaneous_bounds_se_zero_rule():
    i = hb("hwbm_inference")
    rng = np.random.default_rng(5)
    boot = np.column_stack([rng.normal(size=500) * 0.1, np.full(500, 2.0), 3 + 1e-14 * rng.normal(size=500)])
    hat = np.array([0.0, 2.0, 3.0])
    eps = np.array([0.0, 0.03, 0.04])
    r = i.simultaneous_bounds(hat, boot, eps, alpha=0.05)
    flags = list(r["flag"])
    assert flags[0] in (None, "") or flags[0] is None
    assert flags[1] == "SE_ZERO" and flags[2] == "SE_ZERO"
    assert r["upper"][1] - 2.0 == pytest.approx(0.03) and 2.0 - r["lower"][1] == pytest.approx(0.03)
    assert r["upper"][2] - 3.0 == pytest.approx(0.04)
    # excluded coordinates do not enter the max: equals the single-coordinate result
    r1 = i.simultaneous_bounds(hat[:1], boot[:, :1], eps[:1], alpha=0.05)
    assert r["c_alpha"] == pytest.approx(r1["c_alpha"], rel=1e-12)


def test_centred_val_report_keys_and_value():
    i = hb("hwbm_inference")
    rng = np.random.default_rng(6)
    boot = rng.normal(size=(1000, 3)) * [0.1, 0.2, 0.3] + [5, 6, 7]
    hat = boot.mean(0)
    r = i.centred_val_report(boot, hat)
    assert set(r) == {"se_V", "c_alpha_V", "zero_se"}
    se = boot.std(0, ddof=1)
    assert np.allclose(r["se_V"], se)
    c = _q95_inverted((np.abs(boot - hat) / se).max(1))
    assert r["c_alpha_V"] == pytest.approx(c, rel=1e-12)
    # the estimate is nowhere in the output
    assert not any(isinstance(v, (float, np.floating)) and abs(v - 5.0) < 1e-6 for v in np.atleast_1d(r["se_V"]))


def test_projected_halfwidth_and_power():
    i = hb("hwbm_inference")
    assert float(i.projected_halfwidth(0.01, 3.0, 0.0, 16384)) == pytest.approx(0.015)
    assert float(i.projected_halfwidth(0.01, 3.0, 0.002, 4096)) == pytest.approx(0.032)
    se, c = 0.01, 3.0
    for N in (8192, 16384):
        seN = se * math.sqrt(4096 / N)
        assert float(i.projected_power(c * seN, 0.0, se, c, N)) == pytest.approx(0.5, abs=1e-9)
        z = c + 0.8416212335729143
        assert float(i.projected_power(z * seN + 0.003, 0.003, se, c, N)) == pytest.approx(0.80, abs=1e-6)
        d = 0.05
        assert float(i.projected_power(d, 0.01, se, c, N)) == pytest.approx(PHI((d - 0.01) / seN - c), abs=1e-9)
    assert float(i.projected_power(0.01, 0.01, se, c, 8192)) == 0.0
    assert float(i.projected_power(0.005, 0.01, se, c, 8192)) == 0.0
    assert float(i.projected_power(0.05, 0.0, 1e-13, c, 8192)) == 1.0


def _rung_args(passing_at):
    """3 families x 1 statistic; passing_at maps family -> smallest passing rung (None = never)."""
    fams = {f: [f"s_{f}"] for f in passing_at}
    se = {}
    for f, rung in passing_at.items():
        # choose se_V so that the power/width pass from `rung` upwards: width = c*se*sqrt(4096/N)
        se[f"s_{f}"] = {None: 0.5, 8192: 0.01, 16384: 0.022, 32768: 0.032}[rung]
    return fams, se


@pytest.mark.parametrize("pa,expect", [
    ({"a": 8192, "b": 8192}, 8192),
    ({"a": 8192, "b": 32768}, 32768),
    ({"a": 16384, "b": 8192}, 16384),
    ({"a": None, "b": None}, None),
])
def test_rung_rule(pa, expect):
    i = hb("hwbm_inference")
    fams, se = _rung_args(pa)
    names = [s for v in fams.values() for s in v]
    c = dict.fromkeys(names, 3.0)
    eps = dict.fromkeys(names, 0.0)
    delta = dict.fromkeys(names, 0.05)
    # power 0.8 needs se(N) <= 0.05/3.8416 = 0.013; width 3*se(N) <= 0.05 is then also met
    out = i.rung_rule(fams, se, c, eps, delta, 0.05)
    assert out["N_star"] == expect or (expect is None and out["N_star"] is None)
    assert set(out["N_f"]) == set(pa)
