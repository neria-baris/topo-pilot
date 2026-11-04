"""Jobs 0295/0298, verifier B (3/3): ridge and the LayerNorm closed form against 60-digit refs,
each compared with its own a-posteriori bound (hwbm_numbound; ruling R-0294-1 point 4). Every
former xfail of job 0295 is one of these cases."""

from __future__ import annotations

import hwbm_config as cfg
import hwbm_ln as ln
import hwbm_numbound as nb
import hwbm_probes as prb
import mpmath as mp
import numpy as np
import pytest
from numcert_common_b import mpf, own, tmin

INTERV = ("A_rad", "entropy_agreement", "mode_retention")


# ------------------------------------------------------------------ ridge
def _mp_ridge(X, Y, lam, mean, scale):
    n, d = X.shape
    Xs = mp.matrix(n, d)
    for i in range(n):
        for j in range(d):
            Xs[i, j] = (mpf(X[i, j]) - mpf(mean[j])) / mpf(scale[j])
    Ym = mp.matrix(Y.tolist())
    xm = [sum(Xs[i, j] for i in range(n)) / n for j in range(d)]
    ym = [sum(Ym[i, j] for i in range(n)) / n for j in range(Y.shape[1])]
    for i in range(n):
        for j in range(d):
            Xs[i, j] -= xm[j]
        for j in range(Y.shape[1]):
            Ym[i, j] -= ym[j]
    A = Xs.T * Xs + mpf(lam) * mp.eye(d)
    R = Xs.T * Ym
    W = mp.matrix(d, Y.shape[1])
    for c in range(Y.shape[1]):
        col = mp.lu_solve(A, R[:, c])
        for j in range(d):
            W[j, c] = col[j]
    return W, xm, ym


@pytest.mark.parametrize("case", ["well", "collinear", "scaled"])
def test_ridge_fit_and_predict(case, numcert_table):
    rng = np.random.default_rng(15)
    n, d = 120, 6
    X = rng.standard_normal((n, d))
    if case == "collinear":
        X[:, 5] = X[:, 4] + 1e-9 * rng.standard_normal(n)  # cond ~ 1e18 (former xfail)
    if case == "scaled":
        X *= np.logspace(-6, 6, d)
    Y = np.column_stack((X[:, 0] + 0.1 * rng.standard_normal(n), rng.standard_normal(n)))
    lam = float(min(cfg.RIDGE_GRID))
    std = (X.mean(axis=0), X.std(axis=0))
    m = prb.fit_ridge(X, Y, lam, std)
    W, xm, ym = _mp_ridge(X, Y, lam, std[0], m.scale)
    Xte = rng.standard_normal((30, d)) * (np.logspace(-6, 6, d) if case == "scaled" else 1)
    got = prb.predict(m, Xte)
    bound = nb.ridge_fit_err(X, Y, m, Xte)
    for i in range(30):
        xs = [(mpf(Xte[i, j]) - mpf(std[0][j])) / mpf(m.scale[j]) for j in range(d)]
        for c in range(2):
            ref = sum((xs[j] - xm[j]) * W[j, c] for j in range(d)) + ym[c]
            own(abs(got[i, c] - float(ref)), bound[i, c], f"ridge {case}")


# ------------------------------------------------------------------ LN closed form
def _mp_ln(a, gamma, beta, e):
    d = len(a)
    mu = sum(mpf(v) for v in a) / d
    c = [mpf(v) - mu for v in a]
    sig = mp.sqrt(sum(x * x for x in c) / d + mpf(e))
    return [mpf(g) * ci / sig + mpf(bt) for g, ci, bt in zip(gamma, c, beta, strict=True)], sig


@pytest.mark.parametrize("spread,offset", [(1.0, 5.0), (1e-4, 5.0), (1e-7, 5.0), (1.0, 1e3),
                                           (1e-7, 1e6)])
def test_ln_out_sigma_and_logits(spread, offset):
    rng = np.random.default_rng(18)
    d, V = 24, 36
    a = offset + spread * rng.standard_normal((5, d))  # near-constant => centred norm near zero
    gamma, beta = rng.random(d) + 0.5, rng.standard_normal(d) * 0.1
    WU = rng.standard_normal((V, d))
    e = 1e-5
    got_ln, got_lg = ln.ln_out(a, gamma, beta, e), ln.closed_form_logits(a, WU, gamma, beta, e)
    b = nb.ln_bound(a, gamma, beta, e)
    b_lg = nb.logits_bound(a, WU, gamma, beta, e)
    for i in range(5):
        u, sig = _mp_ln(a[i], gamma, beta, e)
        own(abs(ln.sigma(a[i:i + 1], e)[0] - float(sig)), b["d_sigma"][i], "sigma")
        for j in range(d):
            own(abs(got_ln[i, j] - float(u[j])), b["d_out"][i, j], f"ln_out s{spread} o{offset}")
        for v in range(V):
            lg = sum(mpf(WU[v, j]) * u[j] for j in range(d))
            own(abs(got_lg[i, v] - float(lg)), b_lg[i, v], f"logits s{spread} o{offset}")


def test_ln_mediated_logits_ratio_and_softmax():
    rng = np.random.default_rng(19)
    d, V = 24, 36
    a = 3.0 + 1e-3 * rng.standard_normal((4, d))
    apm = a + 1e-6 * rng.standard_normal((4, d))
    gamma, beta = rng.random(d) + 0.5, 0.1 * rng.standard_normal(d)
    Wp = rng.standard_normal((V, d))
    e = 1e-5
    got = ln.ln_mediated_logits(Wp, a, apm, gamma, beta, e)
    bound = nb.ln_mediated_bound(Wp, a, apm, gamma, beta, e)
    p, pb = ln.softmax(got), nb.softmax_bound(got)
    for i in range(4):
        u, sa = _mp_ln(a[i], gamma, beta, e)
        _, sp = _mp_ln(apm[i], gamma, beta, e)
        z = []
        for v in range(V):
            ref = (sum(mpf(Wp[v, j]) * mpf(beta[j]) for j in range(d))
                   + sa / sp * sum(mpf(Wp[v, j]) * (u[j] - mpf(beta[j])) for j in range(d)))
            own(abs(got[i, v] - float(ref)), bound[i, v], "ln_mediated")
            z.append(mpf(got[i, v]))
        mx = max(z)
        w = [mp.exp(x - mx) for x in z]
        s = sum(w)
        for v in range(V):
            own(abs(p[i, v] - float(w[v] / s)), pb[i, v], "softmax")


def test_direct_ln_patch_delta(numcert_table):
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
    assert err <= tmin(numcert_table, *INTERV)
