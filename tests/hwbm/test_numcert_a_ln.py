# ruff: noqa: F405
"""Job 0297 (verifier A): NUM-CERT against 60-digit references, eps_used = max(table, run)
(LayerNorm closed form). Reference helpers: numcert_ref_a.py; bounds: hwbm_numbound."""

from __future__ import annotations  # noqa: I001

import sys
from pathlib import Path

import mpmath as mp
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from numcert_common_a import LOG, bounded, check, xf  # noqa: F401
from numcert_ref_a import *  # noqa: F403
from test_a_common import hb


@pytest.fixture(scope="module")
def eps_min(numcert_table):
    return min(numcert_table["eps"].values())


@pytest.fixture(scope="module")
def table(numcert_table):
    return numcert_table["eps"]


# ======================================================================= LN closed form
def _ln_case(kind, rng, d=128):
    a = rng.normal(size=(4, d))
    if kind == "offset":
        a = 1e3 + a
    elif kind == "near_const":
        a = 7.0 + 1e-9 * a
    elif kind == "huge_offset":
        a = 1e6 + 1e-3 * a
    return a


@pytest.mark.parametrize("kind", ["plain", "offset", "near_const", "huge_offset", "offset_1e6"])
@pytest.mark.parametrize("eps", [1e-5, 1e-12])
def test_ln_out_and_logits(kind, eps):
    """ln_out, sigma and closed_form_logits against ln_bound / logits_bound (a-posteriori)."""
    ln, nb = hb("hwbm_ln"), hb("hwbm_numbound")
    rng = np.random.default_rng(9)
    a = _ln_case(kind, rng) if kind != "offset_1e6" else 1e6 + rng.normal(size=(4, 128))
    g, be, WU = 1 + 0.3 * rng.normal(size=128), 0.2 * rng.normal(size=128), rng.normal(
        size=(36, 128))
    got_u, got_l = ln.ln_out(a, g, be, eps), ln.closed_form_logits(a, WU, g, be, eps)
    blk, lb = nb.ln_bound(a, g, be, eps), nb.logits_bound(a, WU, g, be, eps)
    eu, es, el = [], [], []
    for r in range(len(a)):
        u, sig = ref_ln(a[r], g, be, eps)
        eu.append(errs(got_u[r], u))
        es.append(abs(float(ln.sigma(a[r:r + 1], eps)[0]) - float(sig)))
        W = M(WU)
        lg = np.array([mp.fsum(u[j] * W[v, j] for j in range(128)) for v in range(36)],
                      dtype=object)
        el.append(errs(got_l[r], lg))
    bounded(f"ln.ln_out[{kind},eps={eps:g}]", np.array(eu), blk["d_out"])
    bounded(f"ln.sigma[{kind},eps={eps:g}]", np.array(es), blk["d_sigma"])
    nonexec = bounded(f"ln.logits[{kind},eps={eps:g}]", np.array(el), lb)
    if kind == "huge_offset":
        assert nonexec  # declared non-executable (family INCONCLUSIVE/NUMERICAL), not a pass


def test_softmax_extreme(eps_min):
    ln, nb = hb("hwbm_ln"), hb("hwbm_numbound")
    z = np.array([[0.0, -745.0, 700.0, 1e-30, -1e5, 30.0], [1e5, 1e5 - 1e-3, 0, 0, 0, 0]])
    ref = np.array([ref_softmax(r) for r in z])
    check("ln.softmax", maxerr(ln.softmax(z), ref), eps_min)
    bounded("ln.softmax.block", errs(ln.softmax(z), ref), nb.softmax_bound(z))


def test_ln_mediated_and_head_and_direct(eps_min):
    ln, nb = hb("hwbm_ln"), hb("hwbm_numbound")
    rng = np.random.default_rng(31)
    d, n, eps = 128, 5, 1e-5
    a = rng.normal(size=(n, d))
    B1 = rng.normal(size=(d, 2))
    g, be, WU = 1 + 0.3 * rng.normal(size=d), 0.2 * rng.normal(size=d), rng.normal(size=(36, d))
    c = rng.normal(size=(n, 2))
    a_pm = a + 0.1 * (c @ B1.T)
    Wp = ln.annihilating_head(WU, g, B1)
    # annihilating head: W' = WU (I - Pi), Pi the projector on span(diag(g) J B1) in 60 digits
    A = mp.matrix([[M(g)[i] * (M(B1)[i, j] - mp.fsum(M(B1)[:, j]) / d) for j in range(2)]
                   for i in range(d)])
    Pi = A * (A.T * A) ** -1 * A.T
    Wm = mp.matrix(M(WU).tolist())
    Wref = Wm - Wm * Pi
    got = np.array(Wp)
    e_head = max(abs(mp.mpf(float(got[i, j])) - Wref[i, j]) for i in range(36) for j in range(d))
    check("ln.annihilating_head", float(e_head), eps_min)
    got_m = ln.ln_mediated_logits(Wp, a, a_pm, g, be, eps)
    worst = 0.0
    for r in range(n):
        u, s0 = ref_ln(a[r], g, be, eps)
        _, s1 = ref_ln(a_pm[r], g, be, eps)
        Wq = mp.matrix(M(Wp).tolist())
        bv = mp.matrix(M(be).tolist())
        ur = mp.matrix([u[j] - M(be)[j] for j in range(d)])
        ref = Wq * bv + (s0 / s1) * (Wq * ur)
        worst = max(worst, max(abs(mp.mpf(float(got_m[r, v])) - ref[v]) for v in range(36)))
    check("ln.ln_mediated_logits", float(worst), eps_min)
    med = nb.ln_mediated_bound(Wp, a, a_pm, g, be, eps).max()
    bounded("ln.ln_mediated.block", float(worst), med)
    J = np.eye(d) - 1.0 / d
    sig = np.array([float(ref_ln(a[r], g, be, eps)[1]) for r in range(n)])
    got_d = ln.direct_ln_patch_delta(g, J, B1, c, sig, 0.1)
    Jm = mp.matrix(M(J).tolist())
    wd = 0.0
    for r in range(n):
        jb = Jm * mp.matrix([mp.fsum(M(c[r])[k] * M(B1)[i, k] for k in range(2))
                             for i in range(d)])
        _, s0 = ref_ln(a[r], g, be, eps)
        wd = max(wd, max(abs(mp.mpf(float(got_d[r, i])) - mp.mpf("0.1") * M(g)[i] * jb[i]
                             / mp.mpf(float(sig[r]))) for i in range(d)))
    check("ln.direct_ln_patch_delta", float(wd), eps_min)

