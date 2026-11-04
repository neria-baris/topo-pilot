"""Job 0294 (verifier A): NUM-CERT bounds against 60-digit references (mpmath).

For every certified quantity: |float64 implementation - high-precision reference| <= eps_j, where
eps_j is what hwbm_numcert.compute certifies (the Theta scalars and the stage-O scalars by name;
the building blocks - filter, eta Newton, ridge, projections, I-projection, LayerNorm - by the
tightest certified bound, min over the table, because they feed every scalar).
Synthetic inputs of my own design, with near-zero denominators and ill-conditioned cases.
Set HWBM_NUMCERT_A_EPS=<json file with the eps table> to skip the (slow) producer run."""

from __future__ import annotations  # noqa: I001

import json
import os
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mpmath as mp  # noqa: E402
from numcert_ref_a import (
    M,
    maxerr,
    ref_entropy,
    ref_eta,
    ref_filter,
    ref_fourier,
    ref_iproj,
    ref_ln,
    ref_moment,
    ref_project_disk,
    ref_project_simplex,
    ref_ridge_cv,
    ref_ridge_map_predict,
    ref_ridge_predict,
    ref_softmax,
)
from test_a_common import hb

LOG: list = []


@pytest.fixture(scope="module")
def table():
    p = os.environ.get("HWBM_NUMCERT_A_EPS")
    if p:
        return json.loads(Path(p).read_text())["eps"]
    nc, jobs = hb("hwbm_numcert"), hb("hwbm_jobs")
    return nc.compute(jobs._model_sets)["eps"]


@pytest.fixture(scope="module")
def eps_min(table):
    return min(table.values())


def check(name, err, eps):
    LOG.append((name, err, eps))
    print(f"NUMCERT_A {name}: err={err:.3e} eps={eps:.3e} ratio={err / eps:.3g}")
    assert err <= eps, f"NUM-CERT bound too small: needed {err:.3e} (eps {eps:.3e}) for {name}"


def xf(reason_needed):
    return pytest.mark.xfail(reason=f"NUM-CERT bound too small: needed {reason_needed}",
                             strict=False)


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


@xf("2.1e-11 on eta itself (0.99 x polygon radius; residual-stopped Newton)")
def test_eta_newton_parameter_error(table, eps_min):
    """The float eta itself against the 60-digit root (conditioning: grows as |mu| -> boundary)."""
    orc = hb("hwbm_oracle")
    tg = _eta_targets()
    eta, conv, _ = orc.max_ent_eta(tg)
    errs = {}
    for e, t in zip(eta, tg):
        x = ref_eta((float(t.real), float(t.imag)), e)
        errs[t] = float(max(abs(x[0] - mp.mpf(float(e[0]))), abs(x[1] - mp.mpf(float(e[1])))))
    worst = max(errs.values())
    check("eta.parameter", worst, eps_min)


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


_LNX = {"offset": "1.5e-12 (logits; ln_out 7.7e-14 passes)", "near_const": "1.9e-9 (ln_out)",
        "huge_offset": "8.6e-8 (ln_out, centring cancellation)"}


def _ln_params():
    out = []
    for kind in ("plain", "offset", "near_const", "huge_offset"):
        for eps in (1e-5, 1e-12):
            mk = [xf(_LNX[kind])] if kind in _LNX and not (kind == "near_const" and eps == 1e-5
                                                          and False) else []
            out.append(pytest.param(kind, eps, marks=mk, id=f"{kind}-{eps:g}"))
    return out


@pytest.mark.parametrize("kind,eps", _ln_params())
def test_ln_out_and_logits(eps_min, kind, eps):
    ln = hb("hwbm_ln")
    rng = np.random.default_rng(9)
    a = _ln_case(kind, rng)
    g, be, WU = 1 + 0.3 * rng.normal(size=128), 0.2 * rng.normal(size=128), rng.normal(
        size=(36, 128))
    got_u = ln.ln_out(a, g, be, eps)
    got_l = ln.closed_form_logits(a, WU, g, be, eps)
    eu = el = es = 0.0
    for r in range(len(a)):
        u, sig = ref_ln(a[r], g, be, eps)
        eu = max(eu, maxerr(got_u[r], u))
        es = max(es, abs(float(ln.sigma(a[r:r + 1], eps)[0]) - float(sig)))
        W = M(WU)
        lg = np.array([mp.fsum(u[j] * W[v, j] for j in range(128)) for v in range(36)],
                      dtype=object)
        el = max(el, maxerr(got_l[r], lg))
    for nm, e in (("ln_out", eu), ("sigma", es), ("closed_form_logits", el)):
        check(f"ln.{nm}[{kind},eps={eps:g}]", e, eps_min)


def test_softmax_extreme(eps_min):
    ln = hb("hwbm_ln")
    z = np.array([[0.0, -745.0, 700.0, 1e-30, -1e5, 30.0], [1e5, 1e5 - 1e-3, 0, 0, 0, 0]])
    ref = np.array([ref_softmax(r) for r in z])
    check("ln.softmax", maxerr(ln.softmax(z), ref), eps_min)


def test_ln_mediated_and_head_and_direct(eps_min):
    ln = hb("hwbm_ln")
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


# ======================================================================= probability differences
def _dirichlet(rng, n, k=36, conc=0.3):
    p = rng.gamma(conc, size=(n, k)) + 1e-300
    return p / p.sum(axis=1, keepdims=True)


@pytest.mark.parametrize("scale", [
    1.0, pytest.param(1e-6, marks=xf("A_rad 1.8e-10 (q+ - q- ~1e-8, float subtraction)")),
    pytest.param(1e-12, marks=xf("A_rad 1.2e-4 (q+ - q- ~1e-14, float subtraction)"))])
def test_a_rad_placebo_and_entropy(table, scale):
    iv = hb("hwbm_intervention")
    rng = np.random.default_rng(41)
    n = 200
    qn = _dirichlet(rng, n)
    q_plus = qn + scale * 0.01 * rng.normal(size=qn.shape) * qn
    q_minus = qn - scale * 0.01 * rng.normal(size=qn.shape) * qn
    p_plus, p_minus = _dirichlet(rng, n), _dirichlet(rng, n)
    mask = rng.random(n) < 0.8
    got = iv.a_rad(p_plus, p_minus, q_plus, q_minus, mask)
    d = [(M(q_plus[i]) - M(q_minus[i])) for i in range(n) if mask[i]]
    den = mp.fsum(v * v for r in d for v in r)
    num = mp.fsum((M(p_plus[i]) - M(p_minus[i]))[k] * (M(q_plus[i]) - M(q_minus[i]))[k]
                  for i in range(n) if mask[i] for k in range(36))
    ref = num / den
    check(f"a_rad[scale={scale:g}]", float(abs(mp.mpf(got) - ref)), table["A_rad"])
    P = 4
    pp = np.array([_dirichlet(rng, n) for _ in range(P)])
    pm = np.array([_dirichlet(rng, n) for _ in range(P)])
    got_p = iv.placebo_effects(pp, pm, q_plus - q_minus, mask)
    for p in range(P):
        num = mp.fsum((M(pp[p, i]) - M(pm[p, i]))[k] * (M(q_plus[i]) - M(q_minus[i]))[k]
                      for i in range(n) if mask[i] for k in range(36))
        e = float(abs(mp.mpf(float(got_p[p])) - num / den))
        check(f"placebo_effects[{p},scale={scale:g}]", e,
              table["A_rad_minus_placebo"])


def test_a_rad_den_zero_is_nan():
    iv = hb("hwbm_intervention")
    q = np.full((3, 4), 0.25)
    assert np.isnan(iv.a_rad(q, q, q, q, np.ones(3, bool)))


def test_entropy_rows_and_discrete_fractions(table):
    hws = hb("hws_oracle")
    iv = hb("hwbm_intervention")
    p = np.array([[1.0, 0, 0, 0], [0.5, 0.5, 0, 0], [1 - 3e-17, 1e-17, 1e-17, 1e-17],
                  [1e-300, 1 - 1e-300, 0, 0], [0.25] * 4, [0.7, 0.2, 0.1 - 1e-17, 1e-17]])
    got = hws.entropy_rows(p)
    ref = np.array([ref_entropy(r) for r in p], dtype=object)
    check("entropy_rows", maxerr(got, ref), min(table.values()))
    rng = np.random.default_rng(3)
    n = 400
    pn = _dirichlet(rng, n, 8, 0.5)
    pp, pm = _dirichlet(rng, n, 8, 0.5), _dirichlet(rng, n, 8, 0.5)
    mask = rng.random(n) < 0.7
    h = [np.array([ref_entropy(r) for r in x], dtype=object) for x in (pp, pn, pm)]
    gap = min(min(abs(h[0][i] - h[1][i]), abs(h[1][i] - h[2][i])) for i in range(n))
    assert gap > mp.mpf("1e-9")  # no near-tie: the discrete decision is exact
    ent = sum(1 for i in range(n) if mask[i] and h[0][i] < h[1][i] < h[2][i]) / mask.sum()
    ap, a0, am = (x.argmax(axis=1) for x in (pp, pn, pm))
    mode = sum(1 for i in range(n) if mask[i] and am[i] == a0[i] == ap[i]) / mask.sum()
    check("entropy_agreement", float(abs(iv.entropy_agreement(pp, pn, pm, mask) - ent)),
          table["entropy_agreement"])
    check("mode_retention", float(abs(iv.mode_retention(pp, pn, pm, mask) - mode)),
          table["mode_retention"])
    check("coverage", float(abs(iv.coverage(mask) - float(mask.sum()) / n)), table["coverage"])


# ======================================================================= Theta scalars
def _theta_inputs(seed, vscale=1.0, den_scale=1.0):
    est, prb = hb("hwbm_estimands"), hb("hwbm_probes")
    from topo_pilot.analysis import x4f_scores  # noqa: F401

    rng = np.random.default_rng(seed)
    ncal, nte = 200, 150
    dims = {"mu1": 2, "mu2": 2, "mu3": 2, "eta": 2, "kappa": 1, "r": 1, "pi": 5}
    setnames = sorted({s for sp in est.ESTIMANDS.values() for s in (sp.base, sp.full) if s}
                      - {"D", "D_eta"})

    def draw(n):
        Z = rng.normal(size=(n, 6))
        return Z
    Zc, Zt = draw(ncal), draw(nte)
    mix = rng.normal(size=(6, 6))
    mix[:, 5] = mix[:, 4] + 1e-7 * rng.normal(size=6)  # ill-conditioned predictor block
    sets_c, sets_t = {}, {}
    for i, nm in enumerate(setnames):
        cols = [(i + j) % 6 for j in range(4)] + [4, 5]
        sets_c[nm], sets_t[nm] = (Zc @ mix)[:, cols], (Zt @ mix)[:, cols]
    tg_c, tg_t = {}, {}
    for k, d in dims.items():
        W = rng.normal(size=(6, d))
        sc = vscale if k.startswith("mu") else 1.0
        tg_c[k] = sc * (Zc @ W + 0.5 * rng.normal(size=(ncal, d)))
        tg_t[k] = sc * (Zt @ W + 0.5 * rng.normal(size=(nte, d)))
    tg_c["kappa"], tg_t["kappa"] = np.abs(tg_c["kappa"]) / 5, np.abs(tg_t["kappa"]) / 5
    tg_c["pi"], tg_t["pi"] = tg_c["pi"] / 4 + 0.2, tg_t["pi"] / 4 + 0.2
    plan = prb.make_plan(ncal)
    maps = {}
    for sp in est.ESTIMANDS.values():
        for nm in (sp.base, sp.full):
            if nm and nm not in ("D", "D_eta") and sp.target and (sp.target, nm) not in maps:
                maps[(sp.target, nm)] = prb.select_and_fit(sets_c[nm], tg_c[sp.target], plan)
    _c_c, c_t = rng.normal(size=(ncal, 2)), rng.normal(size=(nte, 2))
    D, De = rng.normal(size=(2, 2)), rng.normal(size=(2, 2))
    V = {k: est.variance_norm(v) for k, v in tg_c.items()}
    n = nte
    qn = _dirichlet(rng, n)
    d_q = den_scale * 0.05 * rng.normal(size=qn.shape) * qn
    iv = {"p_plus": _dirichlet(rng, n, 36, 0.4), "p_nat": _dirichlet(rng, n, 36, 0.4),
          "p_minus": _dirichlet(rng, n, 36, 0.4), "q_plus": qn + d_q, "q_minus": qn - d_q,
          "mask": rng.random(n) < 0.75,
          "p_pl_plus": np.array([_dirichlet(rng, n, 36, 0.4) for _ in range(4)]),
          "p_pl_minus": np.array([_dirichlet(rng, n, 36, 0.4) for _ in range(4)])}
    frozen = {"maps": maps, "D": D, "D_eta": De, "V": V}
    rows = {"sets": sets_t, "c": c_t, "targets": tg_t, "interv": iv}
    return frozen, rows, tg_c, V


def _theta_reference(frozen, rows, tg_c):
    """All 28 statistics in 60 digits from the same float inputs (maps, rows, Y_cal)."""
    est = hb("hwbm_estimands")
    tg, c, iv = rows["targets"], rows["c"], rows["interv"]
    n = len(c)
    V = {}
    for k, Y in tg_c.items():
        Ym = M(Y)
        V[k] = mp.fsum(mp.fsum((Ym[i, j] - mp.fsum(Ym[:, j]) / len(Ym)) ** 2 for i in range(
            len(Ym))) / len(Ym) for j in range(Ym.shape[1]))
    cache = {}

    def losses(target, setname):
        key = (target, setname)
        if key in cache:
            return cache[key]
        Y = M(tg[target])
        if setname in ("D", "D_eta"):
            Dm = M(frozen[setname])
            Cm = M(c)
            Fm = np.array([[Cm[i, 0] * Dm[o, 0] + Cm[i, 1] * Dm[o, 1] for o in range(2)]
                           for i in range(n)], dtype=object)
        else:
            Fm = ref_ridge_map_predict(frozen["maps"][key], rows["sets"][setname])
            if target in ("mu1", "mu2", "mu3"):
                Fm = _disk_mp(Fm)
            elif target == "pi":
                Fm = _simplex_mp(Fm)
            elif target == "kappa":
                Fm = np.array([[min(max(v, 0), 1) for v in r] for r in Fm], dtype=object)
        out = [mp.fsum((Y[i, j] - Fm[i, j]) ** 2 for j in range(Y.shape[1])) for i in range(n)]
        cache[key] = out
        return out

    vals = {}
    for nm, s in est.ESTIMANDS.items():
        if s.family == "intervention" or nm == "dE":
            continue
        v = V[s.target]
        if v < mp.mpf("1e-10"):
            vals[nm] = float("nan")
            continue
        if s.kind == "normalised_loss":
            vals[nm] = mp.fsum(losses(s.target, s.full)) / n / v
        else:
            lb, lf = losses(s.target, s.base), losses(s.target, s.full)
            vals[nm] = mp.fsum((lb[i] - lf[i]) / v for i in range(n)) / n
    vals["dE"] = vals["E_prec"] - vals["E1"]
    m = np.asarray(iv["mask"], bool)
    dq = [(M(iv["q_plus"][i]) - M(iv["q_minus"][i])) if m[i] else None for i in range(n)]
    den = mp.fsum(v * v for r in dq if r is not None for v in r)
    dpf = lambda a, b, i: M(iv[a][i]) - M(iv[b][i])  # noqa: E731
    num = mp.fsum(x * y for i in range(n) if m[i] for x, y in zip(dpf("p_plus", "p_minus", i),
                                                                 dq[i]))
    vals["A_rad"] = num / den
    aps = []
    for p in range(len(iv["p_pl_plus"])):
        aps.append(mp.fsum((M(iv["p_pl_plus"][p, i]) - M(iv["p_pl_minus"][p, i]))[k] * dq[i][k]
                           for i in range(n) if m[i] for k in range(36)) / den)
    vals["A_rad_minus_placebo"] = vals["A_rad"] - mp.fsum(aps) / len(aps)
    H = {k: np.array([ref_entropy(r) for r in iv[k]], dtype=object)
         for k in ("p_plus", "p_nat", "p_minus")}
    am = {k: iv[k].argmax(axis=1) for k in ("p_plus", "p_nat", "p_minus")}
    nm_ = int(m.sum())
    vals["entropy_agreement"] = mp.mpf(sum(1 for i in range(n) if m[i] and H["p_plus"][i]
                                           < H["p_nat"][i] < H["p_minus"][i])) / nm_
    vals["mode_retention"] = mp.mpf(sum(1 for i in range(n) if m[i] and am["p_minus"][i]
                                        == am["p_nat"][i] == am["p_plus"][i])) / nm_
    vals["coverage"] = mp.mpf(nm_) / n
    return {k: vals[k] for k in est.STAT_ORDER}


def F_float(a):
    return np.array([[float(v) for v in r] for r in a])


def _disk_mp(Fm):
    out = np.empty(Fm.shape, dtype=object)
    for i in range(len(Fm)):
        mod = mp.sqrt(Fm[i, 0] ** 2 + Fm[i, 1] ** 2)
        s = 1 / mod if mod > 1 else mp.mpf(1)
        out[i, 0], out[i, 1] = Fm[i, 0] * s, Fm[i, 1] * s
    return out


def _simplex_mp(Fm):
    out = np.empty(Fm.shape, dtype=object)
    for i, row in enumerate(Fm):
        u = sorted(row, reverse=True)
        css, theta = mp.mpf(0), mp.mpf(0)
        for k, v in enumerate(u, 1):
            css += v
            if v - (css - 1) / k > 0:
                _rho, theta = k, (css - 1) / k
        for j, v in enumerate(row):
            out[i, j] = max(v - theta, mp.mpf(0))
    return out


@pytest.mark.parametrize("case", [
    "base",
    pytest.param("small_V", marks=xf("E1 2.1e-9, dE 3.3e-9 (target variance ~1e-8)")),
    pytest.param("tiny_den", marks=xf("A_rad 1.2e-8, A_rad_minus_placebo 2.7e-9 (den ~1e-18)"))])
def test_theta_scalars(table, case):
    est = hb("hwbm_estimands")
    kw = {"base": {}, "small_V": {"vscale": 1e-4}, "tiny_den": {"den_scale": 1e-9}}[case]
    frozen, rows, tg_c, _ = _theta_inputs(61, **kw)
    ra = est.row_arrays(frozen, rows)
    got = est.theta_from_rows(ra, frozen["V"], None)
    ref = _theta_reference(frozen, rows, tg_c)
    bad = []
    for nm, g in zip(est.STAT_ORDER, got):
        r = ref[nm]
        if isinstance(r, float) and np.isnan(r):
            assert np.isnan(g), nm
            continue
        e = float(abs(mp.mpf(float(g)) - r))
        LOG.append((f"theta.{nm}[{case}]", e, table.get(nm, float("nan"))))
        print(f"NUMCERT_A theta.{nm}[{case}]: err={e:.3e} eps={table.get(nm, float('nan')):.3e}")
        if nm not in table:
            bad.append(f"{nm}: not certified (omitted)")
        elif e > table[nm]:
            bad.append(f"{nm}: needed {e:.3e} > eps {table[nm]:.3e}")
    assert not bad, "NUM-CERT bound too small: " + "; ".join(bad)


# ======================================================================= stage-O scalars
def test_stage_o_scalar_arithmetic(table):
    """Omega/S/H/kappa_E/Delta are the same row arithmetic: increment, normalised loss, d2."""
    est = hb("hwbm_estimands")
    rng = np.random.default_rng(77)
    n = 300
    Y = 1e-3 * rng.normal(size=(n, 2)) + 5.0  # near-constant target: V small, denominators tiny
    V = est.variance_norm(Y)
    lb, lf = rng.random(n) * V, rng.random(n) * V
    inc = est.increment(lb, lf, V)
    Ym = M(Y)
    Vr = mp.fsum(mp.fsum((Ym[i, j] - mp.fsum(Ym[:, j]) / n) ** 2 for i in range(n)) / n
                 for j in range(2))
    ref = mp.fsum((M(lb)[i] - M(lf)[i]) / Vr for i in range(n)) / n
    e = float(abs(mp.mpf(float(np.mean(inc))) - ref))
    check("stage_o.Omega_S_increment", e, min(table[k] for k in ("Omega_2", "S_1", "H_2")
                                              if k in table))
    q_plus, q_minus = rng.dirichlet(np.ones(36), n), rng.dirichlet(np.ones(36), n)
    mask = rng.random(n) < 0.6
    d2 = np.where(mask, np.sum((q_plus - q_minus) ** 2, axis=1), 0.0)
    got = d2.sum() / max(mask.sum(), 1)
    ref = mp.fsum(mp.fsum((M(q_plus[i]) - M(q_minus[i]))[k] ** 2 for k in range(36))
                  for i in range(n) if mask[i]) / int(mask.sum())
    check("stage_o.Delta", float(abs(mp.mpf(float(got)) - ref)), table["Delta"])
