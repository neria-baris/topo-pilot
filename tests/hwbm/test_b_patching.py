"""Author B: dose states, radial intervention statistics, eligibility, placebo, support (sections 7, 9, 10)."""

from __future__ import annotations

import inspect
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "hwbm"))

import hwbm_config  # noqa: E402,F401  (sets sys.path for reused modules)
import hwbm_decide as decide  # noqa: E402
import hwbm_intervention as iv  # noqa: E402
import hwbm_placebo as pl  # noqa: E402
import hwbm_support as sup  # noqa: E402

B1_4 = np.array([[1.0, 0], [0, 1.0], [0, 0], [0, 0]])


# ---------------- dose states ----------------
def test_dose_states_hand_case():
    a = np.array([[2.0, 0.0, 3.0, 4.0]])
    c = np.array([[2.0, 0.0]])
    ap, am = iv.dose_states(a, np.zeros(4), B1_4, c, 0.1)
    assert np.allclose(ap, [[2.2, 0, 3, 4]]) and np.allclose(am, [[1.8, 0, 3, 4]])


def test_dose_zero_is_bitwise_natural():
    a = np.array([[2.0, 0.3, 3.0, 4.0]])
    c = np.array([[2.0, 0.3]])
    ap, am = iv.dose_states(a, np.zeros(4), B1_4, c, 0.0)
    assert np.array_equal(ap, a) and np.array_equal(am, a)


def test_dose_is_required_positional():
    p = inspect.signature(iv.dose_states).parameters["dose"]
    assert p.default is inspect.Parameter.empty


def test_dose_scales_radius_keeps_perp_and_phase():
    r = np.random.default_rng(1)
    B1 = np.linalg.qr(r.normal(size=(6, 2)))[0]
    a0 = r.normal(size=6)
    a = r.normal(size=(5, 6))
    c = (a - a0) @ B1
    ap, am = iv.dose_states(a, a0, B1, c, 0.1)
    assert np.allclose((ap - a0) @ B1, 1.1 * c) and np.allclose((am - a0) @ B1, 0.9 * c)

    def perp(x):
        return (x - a0) - ((x - a0) @ B1) @ B1.T

    assert np.allclose(perp(ap), perp(a)) and np.allclose(perp(am), perp(a))


# ---------------- eligibility / coverage ----------------
QP = np.array([0.7, 0.2, 0.1])
QN = np.array([0.6, 0.3, 0.1])
QM = np.array([0.5, 0.3, 0.2])
T1 = np.array([True])
K1 = np.array([0.3])


def test_eligibility_hand_case():
    assert iv.eligibility(QP[None], QN[None], QM[None], K1, T1).tolist() == [True]
    assert iv.eligibility(QP[None], QM[None], QN[None], K1, T1).tolist() == [False]


def test_eligibility_each_condition_alone_fails():
    assert not iv.eligibility(QP[None], QN[None], QM[None], np.array([0.0]), T1)[0]
    assert not iv.eligibility(QP[None], QN[None], QM[None], K1, np.array([False]))[0]
    qm2 = np.array([[0.3, 0.4, 0.3]])  # argmax moves under the minus dose
    assert not iv.eligibility(QP[None], QN[None], qm2, K1, T1)[0]
    qn2 = np.array([[0.4, 0.4, 0.2]])  # tied argmax, not unique
    assert not iv.eligibility(QP[None], qn2, QM[None], K1, T1)[0]


def test_eligibility_rowwise():
    k2, t2 = np.array([0.3, 0.3]), np.array([True, True])
    got = iv.eligibility(np.array([QP, QP]), np.array([QN, QM]), np.array([QM, QN]), k2, t2)
    assert got.tolist() == [True, False]  # row 0 is the hand case, row 1 swaps nat and minus
    got = iv.eligibility(np.array([QP, QP]), np.array([QN, QN]), np.array([QM, QM]), k2, t2)
    assert got.tolist() == [True, True]


def test_coverage_mean():
    assert iv.coverage(np.array([True, False, False, True])) == 0.5


def test_coverage_tiers_and_floor():
    assert "high" in decide.causal_sentence(0.85, 0.9)
    assert "low" in decide.causal_sentence(0.50, 0.6)
    assert decide.causal_sentence(0.10, 0.9) is None
    assert "high" in decide.causal_sentence(0.80, 0.9)
    assert "low" in decide.causal_sentence(0.20, 0.9)
    assert decide.causal_sentence(0.1999, 0.9) is None
    assert "low" in decide.causal_sentence(0.7999, 0.9)
    assert "only to histories satisfying the registered oracle eligibility" in decide.causal_sentence(0.5, 0.6)


# ---------------- A_rad and companions ----------------
def test_a_rad_hand_cases():
    d = np.array([[0.1, -0.1, 0.0]])
    z = np.zeros((1, 3))
    assert iv.a_rad(np.array([[0.05, -0.05, 0.0]]), z, d, z, T1) == pytest.approx(0.5)
    assert iv.a_rad(d, z, d, z, T1) == pytest.approx(1.0)
    assert iv.a_rad(-d, z, d, z, T1) == pytest.approx(-1.0)


def test_a_rad_ratio_of_sums_and_mask():
    d1, d2 = np.array([[0.2, -0.2]]), np.array([[0.1, -0.1]])
    qp, qm = np.vstack([d1, d2]), np.zeros((2, 2))
    pp, pm = np.vstack([d1, d2 * 0.0]), np.zeros((2, 2))
    assert iv.a_rad(pp, pm, qp, qm, np.array([True, True])) == pytest.approx(0.08 / 0.10)
    assert iv.a_rad(pp, pm, qp, qm, np.array([False, True])) == pytest.approx(0.0)


def test_a_rad_zero_denominator_nan():
    z = np.zeros((2, 3))
    assert np.isnan(iv.a_rad(z, z, z, z, np.array([True, True])))


def test_entropy_agreement_and_mode_retention():
    pp, pn, pm = np.array([QP, QM]), np.array([QN, QN]), np.array([QM, QP])
    m = np.array([True, True])
    assert iv.entropy_agreement(pp, pn, pm, m) == 0.5
    assert iv.mode_retention(pp, pn, pm, m) == 1.0
    pm2 = np.array([QM, [0.2, 0.6, 0.2]])
    assert iv.mode_retention(pp, pn, pm2, m) == 0.5
    assert iv.entropy_agreement(pp, pn, pm, np.array([True, False])) == 1.0


def test_placebo_effects_equal_dose_when_same():
    d = np.array([[0.1, -0.1, 0.0]])
    z = np.zeros((1, 3))
    a = iv.a_rad(d, z, d, z, T1)
    A = iv.placebo_effects(np.repeat(d[None], 32, 0), np.repeat(z[None], 32, 0), d - z, T1)
    assert A.shape == (32,) and np.allclose(A, a)


def test_phase_arm_chord():
    cp, cm = iv.phase_arm(np.array([[1.0, 0, 0, 0]]), np.zeros(4), B1_4, np.array([[1.0, 0.0]]), 0.1)
    t = 2 * np.arcsin(0.05)
    assert np.allclose(np.asarray(cp)[0, :2], [np.cos(t), np.sin(t)], atol=1e-12)
    assert np.allclose(np.asarray(cm)[0, :2], [np.cos(t), -np.sin(t)], atol=1e-12)


# ---------------- placebo frames ----------------
def frames(master=621103, world="W12-q1-s1.75-p0.2", model="m1", count=32):
    B1 = np.random.default_rng(5).normal(size=(128, 2))
    return B1, pl.placebo_frames(B1, master, world, model, count)


def test_placebo_frames_orthonormal_and_orthogonal_to_carrier():
    B1, Q = frames()
    assert Q.shape == (32, 128, 2)
    for q in Q:
        assert np.abs(q.T @ q - np.eye(2)).max() < 1e-12
        assert np.abs(B1.T @ q).max() < 1e-12


def test_placebo_frames_bitwise_deterministic_and_distinct():
    _, Q = frames()
    assert np.array_equal(Q, frames()[1])
    assert not np.allclose(Q[0], Q[1])
    assert not np.allclose(Q[0], frames(model="m2")[1][0])
    assert not np.allclose(Q[0], frames(master=621104)[1][0])


def test_placebo_frame_p_stream_independent_of_count():
    assert np.array_equal(frames(count=32)[1][:4], frames(count=4)[1])


def test_placebo_master_has_no_default():
    assert inspect.signature(pl.placebo_frames).parameters["master"].default is inspect.Parameter.empty


def test_placebo_arms_hand_case():
    a = np.array([[2.0, 0.0, 3.0, 4.0]])
    c = np.array([[2.0, 0.0]])
    Q = np.array([[0, 0], [0, 0], [1.0, 0], [0, 1.0]])
    out = pl.placebo_arms(a, np.zeros(4), B1_4, c, Q, 0.1)
    delta = 0.2 * np.array([0, 0, 0.6, 0.8])
    assert np.allclose(out["plus"][0], a[0] + delta) and np.allclose(out["minus"][0], a[0] - delta)
    assert not out["fallback"][0]


def test_placebo_arms_zero_projection_fallback():
    a = np.array([[2.0, 0.0, 0.0, 0.0]])
    c = np.array([[2.0, 0.0]])
    Q = np.array([[0, 0], [0, 0], [1.0, 0], [0, 1.0]])
    out = pl.placebo_arms(a, np.zeros(4), B1_4, c, Q, 0.1)
    assert out["fallback"][0]
    assert np.allclose(out["plus"][0] - a[0], [0, 0, 0.2, 0])


def test_fallback_rate_and_degenerate():
    f = np.zeros((32, 1000), bool)
    f[3, 0] = True
    assert pl.fallback_rate(f) == pytest.approx(0.001)
    assert not pl.placebo_degenerate(0.001)
    f[3, 1] = True
    assert pl.placebo_degenerate(pl.fallback_rate(f))


# ---------------- support gate ----------------
@pytest.fixture(scope="module")
def n2():
    import c2_code

    r = np.random.default_rng(11)
    w = np.tile(np.arange(36), 40)
    means = r.normal(size=(36, 4)) * 5
    fit = c2_code.n2_fit(means[w] + r.normal(size=(w.size, 4)), w)
    assert fit["status"] == "PASS"
    return fit


def mk(fit, n_far, n=100):
    w = np.arange(n) % 36
    st = fit["mu"][w].copy()
    st[:n_far] += 1000.0
    return w, st


M100 = np.ones(100, bool)


def test_arm_fraction_zero_at_class_means(n2):
    w, st = mk(n2, 0)
    assert sup.arm_fraction(n2, w, st, M100) == 0.0


def test_support_cap_arithmetic(n2):
    w, nat = mk(n2, 0)
    ok = mk(n2, 5)[1]
    g = sup.support_gate(n2, w, nat, {"a_plus": ok, "a_minus": ok}, M100)
    assert g["status"] == "PASS" and float(g["cap"]) == pytest.approx(0.05) and g["dose_ok"]
    bad = mk(n2, 6)[1]
    g = sup.support_gate(n2, w, nat, {"a_plus": bad, "a_minus": ok}, M100)
    assert g["status"] == "INCONCLUSIVE/SUPPORT" and not g["dose_ok"]


def test_support_cap_follows_natural_fraction(n2):
    w, nat = mk(n2, 4)
    arm6, arm7 = mk(n2, 6)[1], mk(n2, 7)[1]
    g = sup.support_gate(n2, w, nat, {"a_plus": arm6, "a_minus": arm6}, M100)
    assert float(g["F_D"]) == pytest.approx(0.04) and float(g["cap"]) == pytest.approx(0.06)
    assert g["status"] == "PASS"  # equality passes under exact fractions
    g = sup.support_gate(n2, w, nat, {"a_plus": arm7, "a_minus": arm6}, M100)
    assert g["status"] == "INCONCLUSIVE/SUPPORT"


def test_support_placebo_failures_only_listed(n2):
    w, nat = mk(n2, 0)
    bad = mk(n2, 30)[1]
    g = sup.support_gate(n2, w, nat, {"a_plus": nat, "a_minus": nat, "placebo_p1_plus": bad}, M100)
    assert g["status"] == "PASS"
    assert g["placebo_unsupported"] == ["placebo_p1_plus"]
    assert g["arms"]["placebo_p1_plus"]["ok"] is False
