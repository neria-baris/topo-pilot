"""Author A (job 0271): circular moments, max-ent eta, polygon cap, I-projection, harmonics.

References are brute-force numpy/Fraction code written here; nothing is trusted from the module.
"""

from __future__ import annotations  # noqa: I001

import math
from fractions import Fraction

import numpy as np
import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate

TH = 2 * np.pi * np.arange(12) / 12
U = np.stack([np.cos(TH), np.sin(TH)])  # [2,12]


def ref_mu(pi, k):
    return sum(pi[..., x] * complex(math.cos(k * TH[x]), math.sin(k * TH[x])) for x in range(12))


def ref_pi_eta(eta):
    w = np.exp(eta[0] * U[0] + eta[1] * U[1])
    return w / w.sum()


def onehot(x, n=1):
    p = np.zeros((n, 12))
    p[:, x] = 1.0
    return p


def test_fourier_point_mass_and_uniform():
    o = hb("hwbm_oracle")
    m = o.fourier_moments(onehot(3))
    assert m.shape == (1, 6) and m.dtype == np.complex128
    assert abs(m[0, 0] - 1j) < 1e-15
    u = o.fourier_moments(np.full((1, 12), 1 / 12))
    assert np.abs(u[0, :5]).max() < 1e-15
    assert abs(u[0, 5].imag) < 1e-15


def test_fourier_two_point_mass_and_k6_real():
    o = hb("hwbm_oracle")
    p = np.zeros((1, 12))
    p[0, 0] = p[0, 6] = 0.5
    m = o.fourier_moments(p)
    assert abs(m[0, 0]) < 1e-15 and abs(m[0, 1] - 1) < 1e-15
    q = np.random.default_rng(1).dirichlet(np.ones(12), size=7)
    m = o.fourier_moments(q)
    for k in range(1, 7):
        ref = np.array([ref_mu(q[i], k) for i in range(7)])
        assert np.abs(m[:, k - 1] - ref).max() < 1e-13
    assert np.abs(m[:, 5].imag).max() < 1e-15


def test_fourier_no_mutation_and_determinism():
    o = hb("hwbm_oracle")
    q = np.random.default_rng(2).dirichlet(np.ones(12), size=4)
    q0 = q.copy()
    a, b = o.fourier_moments(q), o.fourier_moments(q)
    assert np.array_equal(q, q0) and np.array_equal(a, b)


def test_cell_marginal_onehot():
    o = hb("hwbm_oracle")
    b = np.zeros((1, 144))
    b[0, 3 * 12 + 5] = 1.0  # toy built here; contract indexing x*12+y (OQ-2)
    p = o.cell_marginal(b)
    assert p.shape == (1, 12) and p[0, 3] == 1.0 and p.sum() == 1.0
    with pytest.raises(ValueError):
        o.cell_marginal(np.zeros((1, 143)))


def test_kappa_psibar_and_zero_rule():
    o = hb("hwbm_oracle")
    k, ps = o.kappa_psibar(np.array([0.3 + 0.4j, 1e-13 + 0j, 0j, -1 + 0j]))
    assert abs(k[0] - 0.5) < 1e-15 and abs(ps[0] - math.atan2(0.4, 0.3)) < 1e-15
    assert k[1] == pytest.approx(1e-13) and ps[1] == 0.0
    assert ps[2] == 0.0
    assert abs(ps[3] - math.pi) < 1e-15  # (-pi, pi]


def test_transition_multiplier_known_and_exact():
    o = hb("hwbm_oracle")
    for k in range(0, 7):
        assert o.transition_multiplier(1.0, k) == pytest.approx(1.0, abs=1e-15)
    assert o.transition_multiplier(0.2, 6) == pytest.approx(0.2, abs=1e-14)
    assert o.transition_multiplier(0.2, 3) == pytest.approx(0.6, abs=1e-14)
    cos_exact = {0: 1, 2: Fraction(1, 2), 3: 0, 4: Fraction(-1, 2), 6: -1, 8: Fraction(-1, 2), 9: 0, 10: Fraction(1, 2)}
    for p in (Fraction(1, 5), Fraction(1, 3), Fraction(0), Fraction(1)):
        n = (1 - p) / 4
        for k, c in cos_exact.items():
            assert o.transition_multiplier_exact(p, k) == 1 - 2 * n * (1 - Fraction(c))
    assert o.transition_multiplier_exact(Fraction(1, 5), 6) == Fraction(1, 5)
    for k in (1, 5, 7):
        with pytest.raises(ValueError):
            o.transition_multiplier_exact(Fraction(1, 5), k)
    for k in (2, 3, 4):
        exact = float(o.transition_multiplier_exact(Fraction(1, 5), k))
        assert o.transition_multiplier(0.2, k) == pytest.approx(exact, abs=1e-14)


def test_multiplier_vs_brute_force_T():
    """O-1 on a toy kernel: stay w.p. p else one of 4 neighbours; axial moves reflect (circular coord kept)."""
    o = hb("hwbm_oracle")
    p = 0.2
    n = (1 - p) / 4
    T = np.zeros((144, 144))
    for x in range(12):
        for y in range(12):
            i = x * 12 + y
            T[i, i] += p
            T[i, ((x + 1) % 12) * 12 + y] += n
            T[i, ((x - 1) % 12) * 12 + y] += n
            T[i, x * 12 + min(y + 1, 11)] += n
            T[i, x * 12 + max(y - 1, 0)] += n
    out = o.check_multiplier_against_T(T, p)
    assert max(out.values()) < 1e-12
    for k in range(1, 7):
        f = np.repeat(np.exp(1j * k * TH), 12)
        lam = 1 - 2 * n * (1 - math.cos(2 * math.pi * k / 12))
        assert np.abs(T @ f - lam * f).max() < 1e-12
    with raises_gate("FAIL_TECHNICAL/ORACLE"):
        o.check_multiplier_against_T(np.eye(144), 0.2)
    assert max(o.check_multiplier_against_T(np.eye(144), 1.0).values()) == 0.0


def test_polygon_radial():
    o = hb("hwbm_oracle")
    ps = np.array([0.0, math.pi / 12, math.pi / 6, 0.3, 0.3 + math.pi / 6, 0.45])
    h = o.polygon_radial(ps)
    assert h[0] == pytest.approx(1.0, abs=1e-15)
    assert h[1] == pytest.approx(0.9659258262890683, abs=1e-15)
    assert h[3] == pytest.approx(h[4], abs=1e-13)
    # brute force: intersect the ray with the chord between neighbouring vertices
    for psi, hv in zip(ps, h):
        j = math.floor(psi / (math.pi / 6) + 1e-12)
        v1 = np.array([math.cos(j * math.pi / 6), math.sin(j * math.pi / 6)])
        v2 = np.array([math.cos((j + 1) * math.pi / 6), math.sin((j + 1) * math.pi / 6)])
        d = np.array([math.cos(psi), math.sin(psi)])
        A = np.stack([d, v1 - v2], axis=1)
        t = np.linalg.solve(A, v1)[0]
        assert hv == pytest.approx(t, abs=1e-12)
        assert math.cos(math.pi / 12) - 1e-12 <= hv <= 1 + 1e-12


def test_cap_moment():
    o = hb("hwbm_oracle")
    c = o.cap_moment(np.array([1 + 0j, 0.5 + 0j, 0j]))
    assert abs(c[0] - 0.99) < 1e-14 and abs(c[1] - 0.5) < 1e-15 and c[2] == 0
    rng = np.random.default_rng(3)
    z = rng.uniform(-1, 1, 200) + 1j * rng.uniform(-1, 1, 200)
    z = z[np.abs(z) > 1e-3]
    cz = o.cap_moment(z)
    h = o.polygon_radial(np.arctan2(z.imag, z.real))
    assert np.all(np.abs(cz) <= 0.99 * h + 1e-12)
    inside = np.abs(z) <= 0.99 * h
    assert np.allclose(cz[inside], z[inside], atol=1e-15)
    assert np.allclose(np.angle(cz), np.angle(z), atol=1e-12)


def test_max_ent_eta_known():
    o = hb("hwbm_oracle")
    eta, conv, it = o.max_ent_eta(np.array([0j]))
    assert eta.shape == (1, 2) and conv[0] and it[0] == 0 and np.all(eta == 0)
    eta, conv, it = o.max_ent_eta(np.array([1e-3 + 0j]))
    assert conv[0] and eta[0, 0] == pytest.approx(2e-3, rel=0.01) and abs(eta[0, 1]) < 1e-12


@pytest.mark.parametrize("eta0", [(1.0, 0.0), (0.0, -2.0), (1.5, 0.7), (-0.3, 0.2), (4.0, 3.0)])
def test_max_ent_eta_round_trip(eta0):
    o = hb("hwbm_oracle")
    pi = ref_pi_eta(np.array(eta0))
    mu = complex(pi @ U[0], pi @ U[1])
    eta, conv, it = o.max_ent_eta(np.array([mu]))
    assert conv[0] and it[0] <= 200
    assert np.abs(eta[0] - np.array(eta0)).max() < 1e-9


def test_max_ent_eta_moment_match_on_capped_random():
    o = hb("hwbm_oracle")
    rng = np.random.default_rng(4)
    z = rng.uniform(-0.9, 0.9, 40) + 1j * rng.uniform(-0.9, 0.9, 40)
    zc = o.cap_moment(z)
    eta, conv, it = o.max_ent_eta(zc)
    assert conv.all() and (it <= 200).all()
    for i in range(len(z)):
        pi = ref_pi_eta(eta[i])
        assert abs(complex(pi @ U[0], pi @ U[1]) - zc[i]) < 1e-12


def test_max_ent_eta_polygon_boundary():
    """Capped vertex moment 0.99: iterations bounded by 200; uncapped vertex cannot converge."""
    o = hb("hwbm_oracle")
    eta, conv, it = o.max_ent_eta(np.array([0.99 + 0j]))
    assert (it <= 200).all()
    if conv[0]:
        pi = ref_pi_eta(eta[0])
        assert abs(pi @ U[0] - 0.99) < 1e-10
    # the uncapped vertex has an infinite eta: any reported convergence is at a huge finite eta
    eta, conv, it = o.max_ent_eta(np.array([1.0 + 0j]))
    assert (not conv[0]) or np.abs(eta[0]).max() > 30
    # a moment outside the polygon has no max-entropy solution at all; the caller raises
    # FAIL_TECHNICAL/NUMERICAL on conv False (hwbm_carrier.model_rowset)
    eta, conv, it = o.max_ent_eta(np.array([1.5 + 0j, 0.99 + 0j]))
    assert (not conv[0]) and conv[1]


def test_maxent_moments():
    o = hb("hwbm_oracle")
    assert np.abs(o.maxent_moments(np.zeros((1, 2)), 6)).max() < 1e-15
    eta = np.array([[0.7, -0.4], [2.0, 1.0]])
    m = o.maxent_moments(eta, 4)
    assert m.shape == (2, 4)
    for i in range(2):
        pi = ref_pi_eta(eta[i])
        for k in range(1, 5):
            assert abs(m[i, k - 1] - ref_mu(pi, k)) < 1e-13


def _toy_b(w0, w6):
    b = np.zeros(144)
    b[0 * 12 + 0] = w0
    b[6 * 12 + 0] = w6
    return b


def test_i_projection_two_cell_closed_form():
    o = hb("hwbm_oracle")
    b = _toy_b(0.75, 0.25)
    r1 = o.i_projection(b, 1.0)
    assert r1["feasible"] and r1["iterations"] == 0 and r1["residual"] == 0
    assert np.allclose(r1["b_s"], b, atol=1e-15)
    for s, w0 in ((1.1, 0.775), (0.9, 0.725), (0.0, 0.5)):
        r = o.i_projection(b, s)
        assert r["feasible"]
        assert r["b_s"][0] == pytest.approx(w0, abs=1e-9)
        assert r["b_s"][72] == pytest.approx(1 - w0, abs=1e-9)
    r = o.i_projection(_toy_b(1.0, 0.0), 1.1)
    assert r["feasible"] is False and r["b_s"] is None


def test_i_projection_constraints_random():
    o = hb("hwbm_oracle")
    b = np.random.default_rng(5).dirichlet(np.ones(144) * 0.3)
    B = b.reshape(12, 12)
    mu = (B.sum(1) * np.exp(1j * TH)).sum()
    for s in (0.9, 1.1):
        r = o.i_projection(b, s)
        assert r["feasible"]
        bs = r["b_s"].reshape(12, 12)
        assert bs.min() >= 0 and abs(bs.sum() - 1) < 1e-10
        assert abs((bs.sum(1) * np.exp(1j * TH)).sum() - s * mu) < 1e-9
        assert np.abs(bs.sum(0) - B.sum(0)).max() < 1e-9  # axial marginal kept
        assert r["residual"] < 1e-9


def test_harmonic_basis():
    o = hb("hwbm_oracle")
    h = o.harmonic_basis(np.array([math.pi / 2]), 2)
    assert h.shape == (1, 4)
    assert np.allclose(h[0], [0, 1, -1, 0], atol=1e-15)
    ang = np.random.default_rng(6).uniform(-3, 3, 5)
    h = o.harmonic_basis(ang, 3)
    for k in range(1, 4):
        assert np.allclose(h[:, 2 * (k - 1)], np.cos(k * ang), atol=1e-14)
        assert np.allclose(h[:, 2 * (k - 1) + 1], np.sin(k * ang), atol=1e-14)
    assert np.allclose(o.harmonic_basis(np.zeros(1), 1)[0], [1, 0])
