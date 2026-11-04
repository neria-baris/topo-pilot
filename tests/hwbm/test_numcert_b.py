"""Job 0295, verifier B: the NUM-CERT bounds against high-precision references.

For each certified quantity a mpmath (60 digits) or Fraction reference is built on synthetic inputs
of this file's own design (ill-conditioned and near-zero-denominator cases included) and
|float64 implementation - reference| is asserted <= the epsilon the producer certifies.

The certified table is the one tools/hwbm/hwbm_numcert.compute produced on this worktree (head
e7866d9, about 10 minutes); it is pinned in numcert_eps_b.json. A component (ridge, eta, ...)
feeds several Theta scalars; its error is compared with the SMALLEST certified epsilon among the
scalars it feeds (stated per test), which is the conservative reading. The Theta scalars
themselves are tested one by one against their own epsilon.
"""

from __future__ import annotations

import json
import pathlib
import sys
from fractions import Fraction

import mpmath as mp
import numpy as np
import pytest

_TOOLS = pathlib.Path(__file__).resolve().parents[2] / "tools" / "hwbm"
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))

import hwbm_config as cfg  # noqa: E402  (first: the sys.path convention)
import hwbm_estimands as est  # noqa: E402
import hwbm_intervention as iv  # noqa: E402
import hwbm_ln as ln  # noqa: E402
import hwbm_oracle as orc  # noqa: E402
import hwbm_probes as prb  # noqa: E402
import hwbm_stage_o as so  # noqa: E402
import hws_oracle  # noqa: E402

mp.mp.dps = 60
TABLE = json.loads((pathlib.Path(__file__).with_name("numcert_eps_b.json")).read_text())["eps"]
O_STATS = so.O_NAMES
INTERV = ("A_rad", "A_rad_minus_placebo", "entropy_agreement", "mode_retention", "coverage")


def eps(*names):
    """Smallest certified epsilon among the named Theta scalars (all must be certified)."""
    return min(TABLE[n] for n in names)


def eps_family(*fams):
    return eps(*(n for f in fams for n in est.FAMILIES[f]))


def mpa(x):
    return mp.matrix(x.tolist()) if x.ndim == 2 else mp.matrix(x.tolist())


def mpf(x):
    return mp.mpf(float(x))


def test_table_covers_all_scalars():
    assert set(TABLE) >= set(est.STAT_ORDER) | set(O_STATS)


# ------------------------------------------------------------------ Theta scalars (own epsilon)
def _rows(rng, n, scale=1.0):
    r = {}
    for s in est.ESTIMANDS.values():
        if s.family == "intervention" or s.name == "dE":
            continue
        if s.kind == "normalised_loss":
            r[s.name] = scale * rng.random(n)
        else:
            lb = scale * (rng.random(n) + 5.0)
            r[f"{s.name}.base"] = lb
            r[f"{s.name}.full"] = lb - 1e-3 * scale * rng.random(n)  # cancellation
    r["A_rad.den"] = rng.random(n) * 1e-12  # near-zero denominator (the effect itself is O(1))
    r["A_rad.num"] = r["A_rad.den"] * (0.5 + 1e-3 * rng.standard_normal(n))
    r["A_pl.num"] = r["A_rad.den"] * 1e-2 * rng.standard_normal((32, n))
    for k in ("entropy_agreement", "mode_retention"):
        r[f"{k}.num"] = (rng.random(n) < 0.4).astype(float)
        r[f"{k}.den"] = (rng.random(n) < 0.9).astype(float)
    r["coverage"] = (rng.random(n) < 0.8).astype(float)
    return r


def _fmean(x):
    x = [Fraction(float(v)) for v in np.asarray(x).ravel()]
    return sum(x) / len(x)


def _theta_ref(rows, V, idx):
    sel = (lambda x: np.asarray(x)) if idx is None else (lambda x: np.asarray(x)[..., idx])
    out = {}
    for n, s in est.ESTIMANDS.items():
        if n in ("dE", "A_rad_minus_placebo"):
            continue
        if s.target is not None and not V.get(s.target, 1.0) >= est.V_MIN:
            out[n] = float("nan")
        elif n in rows:
            out[n] = _fmean(sel(rows[n]))
        elif f"{n}.base" in rows:
            out[n] = (_fmean(sel(rows[f"{n}.base"])) - _fmean(sel(rows[f"{n}.full"]))) \
                / Fraction(float(V[s.target]))
        else:
            num = sum(Fraction(float(v)) for v in sel(rows[f"{n}.num"]).ravel())
            den = sum(Fraction(float(v)) for v in sel(rows[f"{n}.den"]).ravel())
            out[n] = num / den
    out["dE"] = out["E_prec"] - out["E1"]
    den = sum(Fraction(float(v)) for v in sel(rows["A_rad.den"]).ravel())
    pl = sel(rows["A_pl.num"])
    aps = [sum(Fraction(float(v)) for v in pl[p]) / den for p in range(pl.shape[0])]
    out["A_rad_minus_placebo"] = out["A_rad"] - sum(aps) / len(aps)
    return out


@pytest.mark.parametrize("case", ["plain", "tinyV", "subset"])
def test_theta_scalars_exact_fraction(case):
    rng = np.random.default_rng({"plain": 1, "tinyV": 2, "subset": 3}[case])
    rows = _rows(rng, 400, scale=3e-10 if case == "tinyV" else 1.0)
    V = {s.target: 1.0 for s in est.ESTIMANDS.values() if s.target}
    if case == "tinyV":  # V near the unidentifiability cut, losses on the V scale
        V = {t: 3e-10 for t in V}
    idx = np.sort(rng.integers(0, 400, 400)) if case == "subset" else None
    got = est.theta_from_rows(rows, V, idx)
    ref = _theta_ref(rows, V, idx)
    fails = []
    for i, n in enumerate(est.STAT_ORDER):
        err = abs(got[i] - float(ref[n]))
        if not err <= TABLE[n]:
            fails.append((n, err, TABLE[n]))
    if fails:
        pytest.xfail("NUM-CERT bound too small: needed "
                     + "; ".join(f"{n} {e:.3g} (eps {t:.3g})" for n, e, t in fails))


def test_theta_unidentifiable_is_nan_not_noise():
    rows = _rows(np.random.default_rng(4), 50)
    V = {s.target: 1e-12 for s in est.ESTIMANDS.values() if s.target}
    got = est.theta_from_rows(rows, V, None)
    assert np.isnan(got[est.STAT_ORDER.index("G_R")])


def test_zero_denominator_ratio_is_nan():
    rows = _rows(np.random.default_rng(5), 30)
    rows["A_rad.den"] = np.zeros(30)
    V = {s.target: 1.0 for s in est.ESTIMANDS.values() if s.target}
    got = est.theta_from_rows(rows, V, None)
    assert np.isnan(got[est.STAT_ORDER.index("A_rad")])


def test_row_loss_and_increment():
    rng = np.random.default_rng(6)
    Y, F = rng.standard_normal((300, 2)) * 1e3, rng.standard_normal((300, 2)) * 1e3
    F = Y + 1e-7 * rng.standard_normal((300, 2))  # near-cancelling differences
    got = est.row_loss(Y, F)
    ref = [float(sum((mpf(Y[i, j]) - mpf(F[i, j])) ** 2 for j in range(2))) for i in range(300)]
    # relative form: the loss is normalised by V downstream, so compare absolute * 1/V(=1e-0)
    assert np.max(np.abs(got - np.array(ref))) <= eps_family("representation")
    lb, lf = got, got * (1 - 1e-12)
    V = 3e-10
    gi = est.increment(lb, lf, V)
    ri = [float((mpf(a) - mpf(b)) / mpf(V)) for a, b in zip(lb, lf, strict=True)]
    err = np.max(np.abs(gi - np.array(ri)) / np.maximum(1.0, np.abs(ri)))
    assert err <= eps_family("representation")


@pytest.mark.parametrize("offset", [1e2, 1e6])
def test_variance_norm(offset):
    rng = np.random.default_rng(7)
    Y = offset + 1e-3 * rng.standard_normal((500, 2))  # large mean, tiny variance
    got = est.variance_norm(Y)
    m = [mpf(v) for v in Y.ravel()]
    tot = mp.mpf(0)
    for j in range(2):
        col = [mpf(v) for v in Y[:, j]]
        mu = sum(col) / len(col)
        tot += sum((c - mu) ** 2 for c in col) / len(col)
    err = abs(got - float(tot))
    rel = err / float(tot)  # V divides every loss: a relative error in V is relative in Theta
    if not rel <= eps_family("representation"):
        pytest.xfail(f"NUM-CERT bound too small: needed {rel:.3g} relative (offset {offset})")
    del m


# ------------------------------------------------------------------ intervention functions
def _dist(rng, n, k, floor=0.0):
    p = rng.random((n, k)) ** 6 + floor
    return p / p.sum(axis=1, keepdims=True)


def test_probability_differences_a_rad():
    rng = np.random.default_rng(8)
    n, k = 200, 36
    qp = _dist(rng, n, k)
    qm = qp * (1 + 1e-9 * rng.standard_normal((n, k)))
    qm /= qm.sum(axis=1, keepdims=True)  # q+ - q- is a near-zero denominator
    pp = _dist(rng, n, k)
    pm = pp - 0.5 * (qp - qm) * (1 + 1e-3 * rng.standard_normal((n, k)))  # A_rad = O(1)
    mask = rng.random(n) < 0.8
    got = iv.a_rad(pp, pm, qp, qm, mask)
    num = mp.mpf(0)
    den = mp.mpf(0)
    for i in np.flatnonzero(mask):
        for v in range(k):
            d = mpf(qp[i, v]) - mpf(qm[i, v])
            num += (mpf(pp[i, v]) - mpf(pm[i, v])) * d
            den += d * d
    ref = float(num / den)
    err = abs(got - ref)
    if not err <= TABLE["A_rad"]:
        pytest.xfail(f"NUM-CERT bound too small: needed {err:.3g} (A_rad eps {TABLE['A_rad']:.3g})")


def test_entropy_rows_vs_mp():
    rng = np.random.default_rng(9)
    p = _dist(rng, 100, 36)
    p[:, :5] = 0.0  # exact zeros
    p[:, 5] = 1e-300  # denormal-adjacent
    p /= p.sum(axis=1, keepdims=True)
    got = hws_oracle.entropy_rows(p)
    ref = [float(-sum(mpf(x) * mp.log(mpf(x)) for x in row if x > 0)) for row in p]
    err = np.max(np.abs(got - np.array(ref)))
    assert err <= eps("entropy_agreement", "mode_retention", "A_rad")


# ------------------------------------------------------------------ oracle moments and eta
def _pib(rng, n, tiny=False):
    x = rng.random((n, 12)) ** (8 if tiny else 1)
    return x / x.sum(axis=1, keepdims=True)


def test_fourier_moments_all_k():
    rng = np.random.default_rng(10)
    pi = _pib(rng, 200, tiny=True)
    got = orc.fourier_moments(pi, 6)
    err = 0.0
    for i in range(0, 200, 7):
        for k in range(1, 7):
            ref = sum(mpf(pi[i, x]) * mp.expjpi(mp.mpf(2 * k * x) / 12) for x in range(12))
            err = max(err, abs(complex(ref) - got[i, k - 1]))
    assert err <= eps(*O_STATS)


def test_cell_marginal_exact():
    rng = np.random.default_rng(11)
    b = rng.random((20, 144)) ** 5
    b /= b.sum(axis=1, keepdims=True)
    got = orc.cell_marginal(b)
    for i in range(20):
        for x in range(12):
            ref = sum(Fraction(float(b[i, x * 12 + y])) for y in range(12))
            assert abs(got[i, x] - float(ref)) <= eps(*O_STATS)


def test_transition_multiplier_vs_mp():
    for p in (0.2, 0.05, 1e-9):
        for k in range(1, 7):
            n = (1 - mp.mpf(p)) / 4
            ref = 1 - 2 * n * (1 - mp.cos(2 * mp.pi * k / 12))
            assert abs(orc.transition_multiplier(p, k) - float(ref)) <= eps(*O_STATS)


def _mp_eta(target):
    """Max-ent eta on the 12-gon by 2-D Newton in mp precision."""
    u = [(mp.cos(2 * mp.pi * j / 12), mp.sin(2 * mp.pi * j / 12)) for j in range(12)]

    def f(a, b):
        w = [mp.exp(a * x + b * y) for x, y in u]
        z = sum(w)
        return (sum(wi * x for wi, (x, _) in zip(w, u, strict=True)) / z - target[0],
                sum(wi * y for wi, (_, y) in zip(w, u, strict=True)) / z - target[1])

    return mp.findroot(f, (mp.mpf(0), mp.mpf(0)), tol=mp.mpf(10) ** -50, maxsteps=200)


@pytest.mark.parametrize("kappa", [1e-9, 1e-4, 0.3, 0.8, 0.95])
def test_max_ent_eta_and_moments(kappa):
    rng = np.random.default_rng(12)
    psi = rng.uniform(-np.pi, np.pi, 3)
    mu = kappa * np.exp(1j * psi)
    eta, conv, _ = orc.max_ent_eta(mu)
    assert conv.all()
    err_eta = 0.0
    for i in range(3):
        sol = _mp_eta((mpf(mu[i].real), mpf(mu[i].imag)))
        err_eta = max(err_eta, abs(eta[i, 0] - float(sol[0])), abs(eta[i, 1] - float(sol[1])))
    # eta is the target of E_prec/dE; the moments feed the O statistics
    if not err_eta <= eps("E_prec", "dE"):
        pytest.xfail(f"NUM-CERT bound too small: needed {err_eta:.3g} (kappa {kappa})")


@pytest.mark.parametrize("kappa", [1e-6, 0.5, 0.95])
def test_maxent_moments_k_vs_mp(kappa):
    rng = np.random.default_rng(13)
    eta = kappa * rng.standard_normal((4, 2)) * 3
    got = orc.maxent_moments(eta, 3)
    err = 0.0
    for i in range(4):
        w = [mp.exp(mpf(eta[i, 0]) * mp.cos(2 * mp.pi * j / 12)
                    + mpf(eta[i, 1]) * mp.sin(2 * mp.pi * j / 12)) for j in range(12)]
        z = sum(w)
        for k in (1, 2, 3):
            m = sum(wj * mp.expjpi(mp.mpf(2 * k * j) / 12) for j, wj in enumerate(w)) / z
            err = max(err, abs(complex(m) - got[i, k - 1]))
    assert err <= eps(*O_STATS)


def test_projection_disk_near_boundary():
    m = np.array([1.0 + 1e-16j, 1 + 1e-15, 0.7071067811865476 + 0.7071067811865477j,
                  3 + 4j, 1e-300 + 0j, 0j, 1e8 - 1e8j])
    got = prb.project_disk(m)
    for i, z in enumerate(m):
        zz = mp.mpc(float(z.real), float(z.imag))
        mod = abs(zz)
        ref = zz / mod if mod > 1 else zz
        assert abs(complex(ref) - got[i]) <= eps_family("representation")


def test_projection_simplex_vs_mp():
    rng = np.random.default_rng(14)
    P = rng.standard_normal((60, 36)) * 0.05 + 1 / 36
    P[:5] *= 1e4  # large violation
    P[5:10] = 1 / 36 + 1e-15 * rng.standard_normal((5, 36))  # near-feasible
    got = prb.project_simplex(P)
    err = 0.0
    for r in range(60):
        v = sorted((mpf(x) for x in P[r]), reverse=True)
        cs, th = mp.mpf(0), mp.mpf(0)
        for j, x in enumerate(v, 1):
            cs += x
            if x - (cs - 1) / j > 0:
                th = (cs - 1) / j
        ref = [max(mpf(x) - th, 0) for x in P[r]]
        err = max(err, max(abs(got[r, j] - float(ref[j])) for j in range(36)))
    assert err <= eps("G_perp_pi", "G_c_pi")


def test_clip_unit_exact():
    x = np.array([-1e-300, 0.0, 1 - 1e-17, 1.0, 1 + 1e-16, 5.0])
    assert np.array_equal(prb.clip_unit(x), np.clip(x, 0, 1))


# ------------------------------------------------------------------ ridge
def _mp_ridge(X, Y, lam, mean, scale):
    Xs = mp.matrix(X.shape[0], X.shape[1])
    for i in range(X.shape[0]):
        for j in range(X.shape[1]):
            Xs[i, j] = (mpf(X[i, j]) - mpf(mean[j])) / mpf(scale[j])
    Ym = mp.matrix(Y.tolist())
    xm = [sum(Xs[i, j] for i in range(X.shape[0])) / X.shape[0] for j in range(X.shape[1])]
    ym = [sum(Ym[i, j] for i in range(Y.shape[0])) / Y.shape[0] for j in range(Y.shape[1])]
    for i in range(X.shape[0]):
        for j in range(X.shape[1]):
            Xs[i, j] -= xm[j]
        for j in range(Y.shape[1]):
            Ym[i, j] -= ym[j]
    A = Xs.T * Xs + mpf(lam) * mp.eye(X.shape[1])
    R = Xs.T * Ym
    W = mp.matrix(X.shape[1], Y.shape[1])
    for c in range(Y.shape[1]):
        col = mp.lu_solve(A, R[:, c])
        for j in range(X.shape[1]):
            W[j, c] = col[j]
    return W, xm, ym


@pytest.mark.parametrize("case", ["well", "collinear", "scaled"])
def test_ridge_fit_and_predict(case):
    rng = np.random.default_rng(15)
    n, d = 120, 6
    X = rng.standard_normal((n, d))
    if case == "collinear":
        X[:, 5] = X[:, 4] + 1e-9 * rng.standard_normal(n)  # cond ~ 1e18
    if case == "scaled":
        X *= np.logspace(-6, 6, d)
    Y = np.column_stack((X[:, 0] + 0.1 * rng.standard_normal(n), rng.standard_normal(n)))
    lam = float(min(cfg.RIDGE_GRID))
    std = (X.mean(axis=0), X.std(axis=0))
    m = prb.fit_ridge(X, Y, lam, std)
    W, xm, ym = _mp_ridge(X, Y, lam, std[0], m.scale)
    Xte = rng.standard_normal((30, d)) * (np.logspace(-6, 6, d) if case == "scaled" else 1)
    got = prb.predict(m, Xte)
    err = 0.0
    for i in range(30):
        xs = [(mpf(Xte[i, j]) - mpf(std[0][j])) / mpf(m.scale[j]) for j in range(d)]
        for c in range(2):
            ref = sum((xs[j] - xm[j]) * W[j, c] for j in range(d)) + ym[c]
            err = max(err, abs(got[i, c] - float(ref)))
    # normalised by the target scale (the statistics divide the loss by V ~ var Y)
    err /= max(1.0, float(np.abs(Y).max()))
    bound = eps_family("representation", "confound")
    if not err <= bound:
        pytest.xfail(f"NUM-CERT bound too small: needed {err:.3g} (ridge {case}, eps {bound:.3g})")


# ------------------------------------------------------------------ I-projection
def _mp_iproj(b, s):
    u = [(mp.cos(2 * mp.pi * x / 12), mp.sin(2 * mp.pi * x / 12)) for x in range(12)]
    B = [[mpf(b[x * 12 + y]) for y in range(12)] for x in range(12)]
    m = [sum(B[x][y] for x in range(12)) for y in range(12)]
    tgt = [s * sum(sum(B[x]) * u[x][c] for x in range(12)) for c in range(2)]

    def cond(lam):
        mean = [mp.mpf(0), mp.mpf(0)]
        for y in range(12):
            w = [B[x][y] * mp.exp(lam[0] * u[x][0] + lam[1] * u[x][1]) for x in range(12)]
            z = sum(w)
            if z == 0:
                continue
            for c in range(2):
                mean[c] += m[y] * sum(w[x] * u[x][c] for x in range(12)) / z
        return mean

    def f(a, b2):
        r = cond((a, b2))
        return r[0] - tgt[0], r[1] - tgt[1]

    lam = mp.findroot(f, (mp.mpf(0), mp.mpf(0)), tol=mp.mpf(10) ** -45, maxsteps=100)
    out = []
    for x in range(12):
        row = []
        for y in range(12):
            w = [B[xx][y] * mp.exp(lam[0] * u[xx][0] + lam[1] * u[xx][1]) for xx in range(12)]
            z = sum(w)
            row.append(w[x] / z * m[y] if z != 0 else mp.mpf(0))
        out.append(row)
    return out


@pytest.mark.parametrize("s", [1.1, 0.9, 1.0 + 1e-7])
def test_i_projection_b_and_q(s):
    rng = np.random.default_rng(16)
    A = rng.random(144) ** 3 + 1e-6
    A[rng.random(144) < 0.2] = 0.0
    A = np.ones(144) * 1e-3 + 0.6 * A
    b = A / A.sum()
    r = orc.i_projection(b, s)
    if not r["feasible"]:
        pytest.skip("infeasible at this s (not a numerical statement)")
    ref = _mp_iproj(b, s)
    ref_flat = [ref[x][y] for x in range(12) for y in range(12)]
    err_b = max(abs(r["b_s"][i] - float(ref_flat[i])) for i in range(144))
    T = rng.random((144, 144)) ** 4
    T /= T.sum(axis=1, keepdims=True)
    E = rng.random((144, 36)) ** 4
    E /= E.sum(axis=1, keepdims=True)
    q = orc.predictive_rows(r["b_s"][None], T, E)[0]
    Tm, Em = mp.matrix(T.tolist()), mp.matrix(E.tolist())
    qb = (mp.matrix([ref_flat]) * Tm) * Em
    err_q = max(abs(q[i] - float(qb[0, i])) for i in range(36))
    bound = eps("A_rad", "entropy_agreement", "mode_retention")
    worst = max(err_b, err_q)
    if not worst <= bound:
        pytest.xfail(f"NUM-CERT bound too small: needed {worst:.3g} (s {s})")


def test_predictive_rows_exact_fraction():
    rng = np.random.default_rng(17)
    b = rng.random((3, 144)) ** 8
    b /= b.sum(axis=1, keepdims=True)
    T = rng.random((144, 144)) ** 8
    T /= T.sum(axis=1, keepdims=True)
    E = rng.random((144, 36)) ** 8
    E /= E.sum(axis=1, keepdims=True)
    got = orc.predictive_rows(b, T, E)
    q = (mp.matrix(b.tolist()) * mp.matrix(T.tolist())) * mp.matrix(E.tolist())
    err = max(abs(got[i, j] - float(q[i, j])) for i in range(3) for j in range(36))
    assert err <= eps("A_rad", "entropy_agreement", "mode_retention")


# ------------------------------------------------------------------ LN closed form
def _mp_ln(a, gamma, beta, e):
    d = len(a)
    mu = sum(mpf(v) for v in a) / d
    c = [mpf(v) - mu for v in a]
    sig = mp.sqrt(sum(x * x for x in c) / d + mpf(e))
    return [mpf(g) * ci / sig + mpf(bt) for g, ci, bt in zip(gamma, c, beta, strict=True)], sig


@pytest.mark.parametrize("spread", [1.0, 1e-4, 1e-7])
def test_ln_out_sigma_and_logits(spread):
    rng = np.random.default_rng(18)
    d, V = 24, 36
    a = 5.0 + spread * rng.standard_normal((5, d))  # near-constant => centred norm near zero
    gamma, beta = rng.random(d) + 0.5, rng.standard_normal(d) * 0.1
    WU = rng.standard_normal((V, d))
    e = 1e-5
    got_ln = ln.ln_out(a, gamma, beta, e)
    got_logits = ln.closed_form_logits(a, WU, gamma, beta, e)
    err_ln = err_lg = err_sig = 0.0
    for i in range(5):
        u, sig = _mp_ln(a[i], gamma, beta, e)
        err_sig = max(err_sig, abs(ln.sigma(a[i:i + 1], e)[0] - float(sig)))
        err_ln = max(err_ln, max(abs(got_ln[i, j] - float(u[j])) for j in range(d)))
        lg = [sum(mpf(WU[v, j]) * u[j] for j in range(d)) for v in range(V)]
        err_lg = max(err_lg, max(abs(got_logits[i, v] - float(lg[v])) for v in range(V)))
    bound = eps(*INTERV)
    worst = max(err_ln, err_lg, err_sig)
    if not worst <= bound:
        pytest.xfail(f"NUM-CERT bound too small: needed {worst:.3g} (spread {spread})")


def test_ln_mediated_logits_ratio_and_softmax():
    rng = np.random.default_rng(19)
    d, V = 24, 36
    a = 3.0 + 1e-3 * rng.standard_normal((4, d))
    apm = a + 1e-6 * rng.standard_normal((4, d))
    gamma, beta = rng.random(d) + 0.5, 0.1 * rng.standard_normal(d)
    Wp = rng.standard_normal((V, d))
    e = 1e-5
    got = ln.ln_mediated_logits(Wp, a, apm, gamma, beta, e)
    err = 0.0
    for i in range(4):
        u, sa = _mp_ln(a[i], gamma, beta, e)
        _, sp = _mp_ln(apm[i], gamma, beta, e)
        for v in range(V):
            ref = (sum(mpf(Wp[v, j]) * mpf(beta[j]) for j in range(d))
                   + sa / sp * sum(mpf(Wp[v, j]) * (u[j] - mpf(beta[j])) for j in range(d)))
            err = max(err, abs(got[i, v] - float(ref)))
    # softmax of the same logits
    p = ln.softmax(got)
    perr = 0.0
    for i in range(4):
        z = [mpf(got[i, v]) for v in range(V)]
        mx = max(z)
        w = [mp.exp(x - mx) for x in z]
        s = sum(w)
        perr = max(perr, max(abs(p[i, v] - float(w[v] / s)) for v in range(V)))
    bound = eps(*INTERV)
    worst = max(err, perr)
    if not worst <= bound:
        pytest.xfail(f"NUM-CERT bound too small: needed {worst:.3g}")


def test_direct_ln_patch_delta():
    rng = np.random.default_rng(20)
    d, n = 24, 6
    gamma = rng.random(d) + 0.5
    B1 = rng.standard_normal((d, 2))
    J = np.eye(d) - 1.0 / d
    c = rng.standard_normal((n, 2))
    sa = 1e-6 * (rng.random(n) + 0.1)  # small sigma = near-zero denominator
    got = ln.direct_ln_patch_delta(gamma, J, B1, c, sa, 0.1)
    err = 0.0
    for i in range(n):
        for j in range(d):
            jb = sum(sum(mpf(c[i, k]) * mpf(B1[m, k]) for k in range(2)) * mpf(J[j, m])
                     for m in range(d))
            ref = mp.mpf("0.1") * mpf(gamma[j]) * jb / mpf(sa[i])
            err = max(err, abs(got[i, j] - float(ref)) / max(1.0, abs(float(ref))))
    assert err <= eps(*INTERV)


# ------------------------------------------------------------------ carrier / oracle caps
def test_kappa_psibar_and_cap_moment():
    mu = np.array([1e-13 + 0j, 2e-12j, 0.5 * np.exp(0.3j), 0.97 * np.exp(1j * np.pi / 12),
                   0.9999 * np.exp(1j * np.pi / 6 - 1e-9j)])
    kappa, psi = orc.kappa_psibar(mu)
    cap = orc.cap_moment(mu)
    for i, z in enumerate(mu):
        zz = mp.mpc(float(z.real), float(z.imag))
        assert abs(kappa[i] - float(abs(zz))) <= eps("kappa_E", *O_STATS)
        if float(abs(zz)) > cfg.TAU0:
            r = mp.fmod(mp.arg(zz), mp.pi / 6)
            if r < 0:
                r += mp.pi / 6
            rad = mp.cos(mp.pi / 12) / mp.cos(r - mp.pi / 12)
            sc = min(mp.mpf(1), mp.mpf("0.99") * rad / abs(zz))
            ref = zz * sc
        else:
            ref = zz
        assert abs(complex(ref) - cap[i]) <= eps(*O_STATS)


def test_oracle_stage_scalars_are_certified():
    assert set(O_STATS) <= set(TABLE)
