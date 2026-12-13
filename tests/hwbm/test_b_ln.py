"""Author B: LayerNorm closed forms, annihilating head, LN-mediated logits (contract section 8)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "hwbm"))

import hwbm_ln as ln  # noqa: E402


def J(d):
    return np.eye(d) - np.ones((d, d)) / d


def toy(d=16, n=7, seed=3):
    r = np.random.default_rng(seed)
    a = r.normal(size=(n, d)) * 2 + 1
    gamma = r.uniform(0.5, 1.5, d)
    beta = r.normal(size=d) * 0.1
    WU = r.normal(size=(36, d))
    B1 = r.normal(size=(d, 2))
    return r, a, gamma, beta, WU, B1


def test_sigma_hand_case():
    x = np.array([[1.0, -1.0, 1.0, -1.0]])
    assert ln.sigma(x, 0.0)[0] == pytest.approx(1.0, abs=1e-15)


def test_sigma_eps_and_shift_invariance():
    r, a, *_ = toy()
    s0 = ln.sigma(a, 1e-5)
    s1 = ln.sigma(a + 7.0, 1e-5)
    assert np.allclose(s0, s1, rtol=1e-12)
    ref = np.sqrt(((a - a.mean(1, keepdims=True)) ** 2).mean(1) + 1e-5)
    assert np.allclose(s0, ref, rtol=1e-13)


def test_ln_out_identity_case():
    a = np.array([[1.0, -1.0, 1.0, -1.0]])
    out = ln.ln_out(a, np.ones(4), np.zeros(4), 0.0)
    assert np.allclose(out, a, atol=1e-14)


def test_ln_out_scale_invariance_eps0():
    r, a, gamma, beta, *_ = toy()
    assert np.allclose(ln.ln_out(2 * a, gamma, beta, 0.0), ln.ln_out(a, gamma, beta, 0.0), atol=1e-12)


def test_ln_out_matches_torch_layer_norm():
    torch = pytest.importorskip("torch")
    r, a, gamma, beta, *_ = toy()
    eps = 1e-5
    ref = torch.nn.functional.layer_norm(
        torch.tensor(a), (a.shape[1],), torch.tensor(gamma), torch.tensor(beta), eps
    ).numpy()
    assert np.allclose(ln.ln_out(a, gamma, beta, eps), ref, rtol=1e-10, atol=1e-12)


def test_closed_form_logits_identity_head():
    a = np.array([[2.0, 0.0, 3.0, 4.0]])
    out = ln.closed_form_logits(a, np.eye(4), np.ones(4), np.zeros(4), 0.0)
    expect = (J(4) @ a[0]) / np.sqrt(((J(4) @ a[0]) ** 2).mean())
    assert np.allclose(out[0], expect, atol=1e-13)


def test_closed_form_logits_equals_ln_out_times_wu():
    r, a, gamma, beta, WU, _ = toy()
    z = ln.closed_form_logits(a, WU, gamma, beta, 1e-5)
    assert z.shape == (a.shape[0], 36)
    assert np.allclose(z, ln.ln_out(a, gamma, beta, 1e-5) @ WU.T, rtol=1e-12)


def test_softmax_and_agreement():
    assert np.allclose(ln.softmax(np.zeros((1, 2))), [[0.5, 0.5]])
    z = np.array([[1000.0, 1000.0, 999.0]])
    p = ln.softmax(z)
    assert np.isfinite(p).all() and p.sum() == pytest.approx(1.0)
    x = np.arange(6.0).reshape(2, 3)
    assert ln.relative_agreement(x, x) == 0.0
    assert ln.relative_agreement(x + 1e-3, x) == pytest.approx(1e-3 / 5.0, rel=1e-6)


def test_annihilating_head_kills_carrier_direction():
    r, a, gamma, beta, WU, B1 = toy()
    Wp = ln.annihilating_head(WU, gamma, B1)
    assert Wp.shape == WU.shape
    assert np.abs(Wp @ (gamma[:, None] * (J(16) @ B1))).max() < 1e-12


def test_annihilating_head_is_projection_of_wu():
    r, a, gamma, beta, WU, B1 = toy()
    Wp = ln.annihilating_head(WU, gamma, B1)
    G = gamma[:, None] * (J(16) @ B1)
    Pi = G @ np.linalg.pinv(G)
    assert np.allclose(Wp, WU @ (np.eye(16) - Pi), atol=1e-10)
    # idempotent: applying again changes nothing
    assert np.allclose(ln.annihilating_head(Wp, gamma, B1), Wp, atol=1e-10)


def test_annihilating_head_empty_span_returns_wu():
    r, a, gamma, beta, WU, _ = toy()
    assert np.allclose(ln.annihilating_head(WU, gamma, np.zeros((16, 2))), WU)


def test_ln_mediated_no_change_when_apm_equals_a():
    r, a, gamma, beta, WU, B1 = toy()
    Wp = ln.annihilating_head(WU, gamma, B1)
    got = ln.ln_mediated_logits(Wp, a, a.copy(), gamma, beta, 1e-5)
    assert np.allclose(got, ln.ln_out(a, gamma, beta, 1e-5) @ Wp.T, atol=1e-12)


def test_ln_mediated_scale_case_eps0():
    """eps = 0: LayerNorm is scale invariant, and the closed form (valid when Wp annihilates
    the patch direction gamma J (a_pm - a); here a_pm - a = a) agrees with the true patched
    computation. A head that does not annihilate the direction is outside the formula."""
    r, a, gamma, beta, WU, _ = toy()
    a1 = a[:1]
    Wp = ln.annihilating_head(WU, gamma, a1[0][:, None])
    got = ln.ln_mediated_logits(Wp, a1, 2 * a1, gamma, beta, 0.0)
    via2 = ln.ln_out(2 * a1, gamma, beta, 0.0) @ Wp.T
    assert np.allclose(got, via2, atol=1e-12)
    assert np.allclose(via2, Wp @ beta, atol=1e-12)  # the annihilated direction contributes 0
    assert np.allclose(ln.ln_out(2 * a1, gamma, beta, 0.0), ln.ln_out(a1, gamma, beta, 0.0), atol=1e-12)


def test_ln_mediated_equals_true_patched_computation():
    """Independent route: Wp applied to the real LayerNorm of the patched state."""
    r, a, gamma, beta, WU, B1 = toy()
    Wp = ln.annihilating_head(WU, gamma, B1)
    c = r.normal(size=(a.shape[0], 2))
    for dose in (0.1, -0.1):
        a_pm = a + dose * (c @ B1.T)
        eps = 1e-5
        got = ln.ln_mediated_logits(Wp, a, a_pm, gamma, beta, eps)
        truth = ln.ln_out(a_pm, gamma, beta, eps) @ Wp.T
        assert ln.relative_agreement(got, truth) < 1e-9


def test_direct_ln_patch_delta_annihilated():
    r, a, gamma, beta, WU, B1 = toy()
    Wp = ln.annihilating_head(WU, gamma, B1)
    c = r.normal(size=(a.shape[0], 2))
    sig = ln.sigma(a, 1e-5)
    delta = ln.direct_ln_patch_delta(gamma, J(16), B1, c, sig, 0.1)
    assert delta.shape == a.shape
    assert np.abs(delta @ Wp.T).max() < 1e-12
    expect = 0.1 * gamma * (J(16) @ B1 @ c.T).T / sig[:, None]
    assert np.allclose(delta, expect, atol=1e-13)


def test_pure_no_mutation():
    r, a, gamma, beta, WU, B1 = toy()
    snap = [x.copy() for x in (a, gamma, beta, WU, B1)]
    ln.annihilating_head(WU, gamma, B1)
    ln.closed_form_logits(a, WU, gamma, beta, 1e-5)
    for x, s in zip((a, gamma, beta, WU, B1), snap):
        assert np.array_equal(x, s)
