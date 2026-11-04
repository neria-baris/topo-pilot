# ruff: noqa: F405
"""Job 0297 (verifier A): NUM-CERT against 60-digit references, eps_used = max(table, run)
(filter, eta, ridge, projections, I-projection).
Reference helpers: numcert_ref_a.py; bounds: hwbm_numbound."""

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


# ======================================================================= filtering moments
def _filter_case(seed, floor):
    rng = np.random.default_rng(seed)
    N, V = 144, 36
    T = rng.random((N, N)) ** 6
    T[rng.random((N, N)) < 0.6] = floor  # near-zero transitions
    T /= T.sum(axis=1, keepdims=True)
    E = np.exp(rng.normal(size=(N, V)) * 3.0)
    E[rng.random((N, V)) < 0.5] = floor
    E /= E.sum(axis=1, keepdims=True)
    pi = np.full(N, 1.0 / N)
    return T, E, pi, rng


@pytest.mark.parametrize("floor", [1e-3, 1e-14, 1e-30])
def test_filter_moments_and_predictive(table, eps_min, floor):
    """b32, the circular Fourier moments mu_1..6, kappa and the predictive q (c1_oracle route)."""
    c1o, orc = hb("c1_oracle"), hb("hwbm_oracle")
    T, E, pi, rng = _filter_case(7, floor)
    # tokens chosen among the LEAST likely symbols of the first states: near-zero normalisers
    tok = np.argsort(E.mean(axis=0))[:4][rng.integers(0, 4, size=(2, 32))]
    res = c1o.run_oracle(T, E, pi, tok)
    rows = orc.oracle_rows(T, E, pi, tok)
    eb, eq, emu, ek = 0.0, 0.0, 0.0, 0.0
    for r in range(2):
        b, q = ref_filter(T, E, pi, tok[r])
        eb = max(eb, maxerr(res["b32"][r], b))
        eq = max(eq, maxerr(res["q"][r], q))
        pib = [mp.fsum(b[x * 12 + y] for y in range(12)) for x in range(12)]
        re, im = ref_fourier(pib)
        emu = max(emu, max(abs(mp.mpf(float(rows["mu"][r, k].real)) - re[k]) for k in range(6)),
                  max(abs(mp.mpf(float(rows["mu"][r, k].imag)) - im[k]) for k in range(6)))
        kap = mp.sqrt(re[0] ** 2 + im[0] ** 2)
        ek = max(ek, abs(mp.mpf(float(rows["kappa"][r])) - kap))
    for nm, e in (("filter.b32", eb), ("filter.q", eq), ("filter.mu_1_6", float(emu)),
                  ("filter.kappa", float(ek))):
        check(f"{nm}[floor={floor:g}]", e, eps_min)


# ======================================================================= eta Newton
def _eta_targets():
    orc = hb("hwbm_oracle")
    out = [0j, 1e-9 + 0j, 3e-13j, 0.3 * np.exp(0.4j)]
    for psi in (0.0, np.pi / 12, np.pi / 24, 0.7):  # vertex, edge midpoint, generic directions
        for frac in (0.5, 0.9, 0.99):
            rad = float(orc.polygon_radial(np.array(psi)))
            out.append(frac * rad * np.exp(1j * psi))
    return np.array(out)


def test_eta_newton_moment_match(table, eps_min):
    """The float eta reproduces the target moment: |mean(eta_float) - target| in 60 digits."""
    orc = hb("hwbm_oracle")
    tg = _eta_targets()
    eta, conv, _ = orc.max_ent_eta(tg)
    assert conv.all()
    worst = 0.0
    for e, t in zip(eta, tg):
        mean, _ = ref_moment([mp.mpf(float(e[0])), mp.mpf(float(e[1]))])
        worst = max(worst, float(max(abs(mean[0] - mp.mpf(float(t.real))),
                                     abs(mean[1] - mp.mpf(float(t.imag))))))
    check("eta.moment_residual", worst, eps_min)


def test_eta_newton_parameter_error(eps_min):
    """The float eta against the 60-digit root, per row, vs hwbm_numbound.eta_bound."""
    orc, nb = hb("hwbm_oracle"), hb("hwbm_numbound")
    tg = _eta_targets()
    eta, conv, _ = orc.max_ent_eta(tg)
    err = np.array([max(abs(x[0] - mp.mpf(float(e[0]))), abs(x[1] - mp.mpf(float(e[1]))))
                    for e, x in ((e, ref_eta((float(t.real), float(t.imag)), e))
                                 for e, t in zip(eta, tg))], dtype=object).astype(float)
    bound = nb.eta_bound(eta, tg)
    bounded("eta.parameter", err, bound)
    print("NUMCERT_A eta.parameter table-min only would need", f"{err.max():.3e}")


def test_maxent_moments_k2_k3(eps_min):
    """maxent_moments(eta, 3) vs 60-digit exp-family moments at the same eta."""
    orc = hb("hwbm_oracle")
    eta = np.array([[0.0, 0.0], [3.0, -2.0], [40.0, 10.0], [-120.0, 80.0], [1e-9, 0.0]])
    got = orc.maxent_moments(eta, 3)
    worst = mp.mpf(0)
    for r, e in enumerate(eta):
        lg = [mp.mpf(float(e[0])) * mp.cos(2 * mp.pi * j / 12) + mp.mpf(float(e[1]))
              * mp.sin(2 * mp.pi * j / 12) for j in range(12)]
        m = max(lg)
        w = [mp.exp(g - m) for g in lg]
        z = mp.fsum(w)
        for k in range(1, 4):
            val = mp.fsum(w[j] / z * mp.exp(1j * k * 2 * mp.pi * j / 12) for j in range(12))
            worst = max(worst, abs(mp.mpc(got[r, k - 1].real, got[r, k - 1].imag) - val))
    check("maxent_moments", float(worst), eps_min)


# ======================================================================= ridge
def _ridge_data(seed, n=120, kind="mild"):
    rng = np.random.default_rng(seed)
    Z = rng.normal(size=(n, 5))
    X = Z.copy()
    if kind == "ill":  # near-collinear, constant, tiny-sd, large offset columns
        X[:, 1] = X[:, 0] + 1e-9 * rng.normal(size=n)
        X[:, 2] = 3.0  # constant: sd 0 -> scale 1
        X[:, 3] = 1e6 + 1e-3 * Z[:, 3]  # huge offset
        X[:, 4] = 1e-13 * Z[:, 4]  # sd <= 1e-12 -> scale 1
    Y = np.column_stack((Z[:, 0] - 0.5 * Z[:, 3] + 0.2 * rng.normal(size=n),
                         Z[:, 1] ** 2 * 0.3 + 0.1 * rng.normal(size=n)))
    return X, Y


@pytest.mark.parametrize("kind", ["mild", "ill"])
@pytest.mark.parametrize("lam", [1e-3, 1.0, 10.0])
def test_ridge_fit_predict(eps_min, kind, lam):
    prb = hb("hwbm_probes")
    X, Y = _ridge_data(3, kind=kind)
    from topo_pilot.analysis import x4f_scores

    m = prb.fit_ridge(X, Y, lam, x4f_scores.standardizer(X))
    Xn, _ = _ridge_data(4, n=30, kind=kind)
    got = prb.predict(m, Xn)
    ref = ref_ridge_predict(X, Xn, Y, lam)
    check(f"ridge.fit_predict[{kind},lam={lam:g}]", maxerr(got, ref), eps_min)


@pytest.mark.parametrize("kind", ["mild", "ill"])
def test_ridge_select_and_fit(eps_min, kind):
    prb = hb("hwbm_probes")
    X, Y = _ridge_data(11, kind=kind)
    plan = prb.make_plan(len(X))
    m = prb.select_and_fit(X, Y, plan)
    err = ref_ridge_cv(X, Y, plan.folds, plan.grid)
    lam_ref = plan.grid[min(range(len(err)), key=lambda i: err[i])]
    srt = sorted(float(e) for e in err)
    assert m.lam == lam_ref, f"lambda choice differs (gap {srt[1] - srt[0]:.3e})"
    Xn, _ = _ridge_data(12, n=30, kind=kind)
    check(f"ridge.select_and_fit[{kind}]", maxerr(prb.predict(m, Xn), ref_ridge_predict(
        X, Xn, Y, m.lam)), eps_min)


# ======================================================================= projections
def test_project_disk(eps_min):
    prb = hb("hwbm_probes")
    mod = np.array([0.0, 1e-300, 0.5, 1 - 2**-53, 1.0, 1 + 2**-52, 1 + 1e-9, 2.0, 7.3, 1e200])
    ang = np.linspace(0.1, 6.0, len(mod))
    m = mod * np.exp(1j * ang)
    m[0] = 0j
    got = prb.project_disk(m)
    rr, ri = ref_project_disk(m)
    e = max(maxerr(got.real, rr), maxerr(got.imag, ri))
    check("project_disk", e, eps_min)


def test_project_simplex(eps_min):
    prb = hb("hwbm_probes")
    rng = np.random.default_rng(5)
    rows = [rng.normal(size=6), rng.normal(size=6) * 1e8, np.full(6, 1.0 / 6),
            np.array([1.0 + 1e-16, 1.0, 1.0 - 1e-16, 0.0, 0.0, 0.0]),
            np.array([1e-300, 0, 0, 0, 0, 1.0]), np.array([0.5, 0.5, 0.5, -3.0, 2e-17, 2e-17]),
            np.array([5.0, 4.9999999999999, 4.99999999999, 0.1, 0.0, -1.0])]
    p = np.array(rows)
    check("project_simplex", maxerr(prb.project_simplex(p), ref_project_simplex(p)), eps_min)
    check("clip_unit", maxerr(prb.clip_unit(p), np.clip(M(p), 0, 1)), eps_min)


# ======================================================================= I-projection
@pytest.mark.parametrize("kind", ["smooth", "sparse"])
@pytest.mark.parametrize("s", [1.1, 0.9])
def test_i_projection(eps_min, kind, s):
    orc = hb("hwbm_oracle")
    rng = np.random.default_rng(21)
    B = rng.random((3, 144)) ** 2
    if kind == "sparse":  # near-zero cells and empty axial columns
        B[rng.random(B.shape) < 0.6] = 1e-200
        B[:, 5::12] = 0.0
        B[2] = 1e-6 * rng.random(144)
        B[2, [0, 36, 72, 108]] = [1.0, 0.9, 0.8, 0.7]
    B /= B.sum(axis=1, keepdims=True)
    bs, conv, res = orc.i_projection_rows(B, s)
    assert conv.all(), (kind, s, res)
    worst = 0.0
    for r in range(len(B)):
        ref, _ = ref_iproj(B[r], s)
        worst = max(worst, maxerr(bs[r], ref))
    check(f"i_projection[{kind},s={s}]", worst, eps_min)


def test_predictive_rows(eps_min):
    orc = hb("hwbm_oracle")
    T, E, _, rng = _filter_case(2, 1e-20)
    b = rng.random((2, 144))
    b /= b.sum(axis=1, keepdims=True)
    got = orc.predictive_rows(b, T, E)
    ref = np.array([[mp.fsum(M(b[r]) @ M(T)[:, j] * M(E)[j, v] for j in range(144))
                     for v in range(36)] for r in range(2)], dtype=object)
    check("predictive_rows", maxerr(got, ref), eps_min)



@pytest.mark.parametrize("kind", ["mild", "ill"])
@pytest.mark.parametrize("lam", [1e-3, 1.0, 10.0])
def test_ridge_fit_error_bound(kind, lam):
    """ridge_fit_err: float fit_ridge prediction vs the exact (60-digit) ridge prediction, and
    predict_err: the prediction of the float map vs the exact evaluation of that map."""
    prb, nb = hb("hwbm_probes"), hb("hwbm_numbound")
    from topo_pilot.analysis import x4f_scores

    X, Y = _ridge_data(3, kind=kind)
    m = prb.fit_ridge(X, Y, lam, x4f_scores.standardizer(X))
    Xn, _ = _ridge_data(4, n=30, kind=kind)
    got = prb.predict(m, Xn)
    bounded(f"ridge.fit_err[{kind},lam={lam:g}]", errs(got, ref_ridge_predict(X, Xn, Y, lam)),
            nb.ridge_fit_err(X, Y, m, Xn))
    bounded(f"ridge.predict_err[{kind},lam={lam:g}]", errs(got, ref_ridge_map_predict(m, Xn)),
            nb.predict_err(m, Xn))


def test_project_err_blocks():
    """project_err (disk, simplex, clip) with exact inputs: the float projection error."""
    prb, nb = hb("hwbm_probes"), hb("hwbm_numbound")
    mod = np.array([0.0, 0.5, 1 - 2**-53, 1 + 2**-52, 1 + 1e-9, 2.0, 7.3, 1e150])
    m = mod * np.exp(1j * np.linspace(0.1, 6.0, len(mod)))
    F2 = np.column_stack((m.real, m.imag))
    got = prb.project_disk(m)
    rr, ri = ref_project_disk(m)
    e = np.maximum(errs(got.real, rr), errs(got.imag, ri))
    bounded("project_disk.block", e, nb.project_err("mu1", F2, np.zeros_like(F2))[:, 0])
    p = np.random.default_rng(5).normal(size=(6, 5)) * np.array([1, 1e3, 1e-3, 1, 1e8, 1])[:, None]
    bounded("project_simplex.block", errs(prb.project_simplex(p), ref_project_simplex(p)),
            nb.project_err("pi", p, np.zeros_like(p)))
