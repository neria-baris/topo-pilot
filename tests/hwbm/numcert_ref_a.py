"""Job 0294 verifier A: high-precision (mpmath, 60 digits) references for the NUM-CERT quantities.

Every reference takes the float64 INPUTS of the implementation (converted exactly to mpf) and
re-does the arithmetic in 60 digits, so |float64 result - reference| is the pure rounding error of
the implementation on those inputs."""

from __future__ import annotations

from fractions import Fraction

import mpmath as mp
import numpy as np

mp.mp.dps = 60
NX = 12
ANG = [2 * mp.pi * j / NX for j in range(NX)]
UX = [mp.cos(t) for t in ANG]
UY = [mp.sin(t) for t in ANG]
for _j in (0, 3, 6, 9):  # exact at the multiples of pi/2 (the producer does the same)
    UX[_j], UY[_j] = (mp.mpf(v) for v in ((1, 0), (0, 1), (-1, 0), (0, -1))[_j // 3])


def M(x):
    """float / int / array -> mpf / object array (exact)."""
    a = np.asarray(x)
    if a.ndim == 0:
        return mp.mpf(float(a))
    out = np.empty(a.shape, dtype=object)
    for i, v in np.ndenumerate(a):
        out[i] = mp.mpf(float(v))
    return out


def F(x) -> float:
    return float(x)


def maxerr(got, ref) -> float:
    got = np.asarray(got, dtype=np.float64)
    ref = np.asarray(ref, dtype=object)
    worst = mp.mpf(0)
    for i, r in np.ndenumerate(ref):
        g = mp.mpf(float(got[i]))
        if mp.isnan(r):
            if np.isfinite(got[i]):
                return float("inf")
            continue
        worst = max(worst, abs(g - r))
    return float(worst)


# ------------------------------------------------------------------ Bayes filter (moments)
def ref_filter(T, E, pi, tokens):
    """Scaled forward filter in mpf for one token row: returns (b_last, q_next)."""
    T, E, pi = M(T), M(E), M(pi)
    n = T.shape[0]
    b = None
    for w in tokens:
        a = pi.copy() if b is None else np.array(
            [mp.fsum(b[i] * T[i, j] for i in range(n)) for j in range(n)], dtype=object)
        u = a * E[:, int(w)]
        b = u / mp.fsum(u)
    a = np.array([mp.fsum(b[i] * T[i, j] for i in range(n)) for j in range(n)], dtype=object)
    q = np.array([mp.fsum(a[j] * E[j, v] for j in range(n)) for v in range(E.shape[1])],
                 dtype=object)
    return b, q


def ref_fourier(pi_b_row, k_max=6):
    """mu_k = sum_x pi_b[x] exp(i k theta_x) as (re, im) object arrays."""
    re, im = [], []
    for k in range(1, k_max + 1):
        re.append(mp.fsum(pi_b_row[x] * mp.cos(k * ANG[x]) for x in range(NX)))
        im.append(mp.fsum(pi_b_row[x] * mp.sin(k * ANG[x]) for x in range(NX)))
    return re, im


# ------------------------------------------------------------------ eta (max-entropy) Newton
def ref_moment(eta):
    lg = [eta[0] * UX[j] + eta[1] * UY[j] for j in range(NX)]
    m = max(lg)
    w = [mp.exp(g - m) for g in lg]
    z = mp.fsum(w)
    p = [x / z for x in w]
    mean = [mp.fsum(p[j] * UX[j] for j in range(NX)), mp.fsum(p[j] * UY[j] for j in range(NX))]
    sxx = mp.fsum(p[j] * UX[j] ** 2 for j in range(NX)) - mean[0] ** 2
    sxy = mp.fsum(p[j] * UX[j] * UY[j] for j in range(NX)) - mean[0] * mean[1]
    syy = mp.fsum(p[j] * UY[j] ** 2 for j in range(NX)) - mean[1] ** 2
    return mean, (sxx, sxy, syy)


def ref_eta(target, start, iters=60):
    """Damped Newton on mean(eta) = target in mpf, started at the float solution."""
    x = [mp.mpf(float(start[0])), mp.mpf(float(start[1]))]
    t = [mp.mpf(float(target[0])), mp.mpf(float(target[1]))]

    def resid(x):
        mean, cov = ref_moment(x)
        return [mean[0] - t[0], mean[1] - t[1]], cov

    r, cov = resid(x)
    for _ in range(iters):
        nr = mp.sqrt(r[0] ** 2 + r[1] ** 2)
        if nr < mp.mpf(10) ** -50:
            break
        sxx, sxy, syy = cov
        det = sxx * syy - sxy * sxy
        step = [(syy * r[0] - sxy * r[1]) / det, (-sxy * r[0] + sxx * r[1]) / det]
        s = mp.mpf(1)
        for _bt in range(60):
            xn = [x[0] - s * step[0], x[1] - s * step[1]]
            rn, cn = resid(xn)
            if mp.sqrt(rn[0] ** 2 + rn[1] ** 2) < nr:
                break
            s /= 2
        x, r, cov = xn, rn, cn
    return x


# ------------------------------------------------------------------ I-projection
def ref_iproj(b_row, s):
    """b_s = b exp(lam.u(theta_x)) / Z_y(lam) * m_y, lam solving mean = s * (x-marginal) @ U."""
    B = M(b_row).reshape(NX, NX)  # [x, y]
    m = [mp.fsum(B[x, y] for x in range(NX)) for y in range(NX)]
    tx = [mp.fsum(B[x, y] for y in range(NX)) for x in range(NX)]
    s = mp.mpf(float(s))
    tgt = [s * mp.fsum(tx[x] * UX[x] for x in range(NX)),
           s * mp.fsum(tx[x] * UY[x] for x in range(NX))]

    def cond(lam):
        out = []
        for y in range(NX):
            if m[y] == 0:
                out.append(None)
                continue
            lg = [lam[0] * UX[x] + lam[1] * UY[x] for x in range(NX)]
            mx = max(lg)
            w = [B[x, y] * mp.exp(lg[x] - mx) for x in range(NX)]
            z = mp.fsum(w)
            out.append([v / z for v in w])
        return out

    def stats(lam):
        w = cond(lam)
        mean = [mp.mpf(0), mp.mpf(0)]
        e2 = [mp.mpf(0)] * 3
        for y in range(NX):
            if w[y] is None:
                continue
            ey = [mp.fsum(w[y][x] * UX[x] for x in range(NX)),
                  mp.fsum(w[y][x] * UY[x] for x in range(NX))]
            exx = mp.fsum(w[y][x] * UX[x] ** 2 for x in range(NX))
            exy = mp.fsum(w[y][x] * UX[x] * UY[x] for x in range(NX))
            eyy = mp.fsum(w[y][x] * UY[x] ** 2 for x in range(NX))
            mean = [mean[0] + m[y] * ey[0], mean[1] + m[y] * ey[1]]
            e2 = [e2[0] + m[y] * (exx - ey[0] ** 2), e2[1] + m[y] * (exy - ey[0] * ey[1]),
                  e2[2] + m[y] * (eyy - ey[1] ** 2)]
        return mean, e2

    lam = [mp.mpf(0), mp.mpf(0)]
    mean, cov = stats(lam)
    r = [mean[0] - tgt[0], mean[1] - tgt[1]]
    for _ in range(200):
        nr = mp.sqrt(r[0] ** 2 + r[1] ** 2)
        if nr < mp.mpf(10) ** -50:
            break
        sxx, sxy, syy = cov
        det = sxx * syy - sxy * sxy
        step = [(syy * r[0] - sxy * r[1]) / det, (-sxy * r[0] + sxx * r[1]) / det]
        t = mp.mpf(1)
        for _bt in range(80):
            ln = [lam[0] - t * step[0], lam[1] - t * step[1]]
            mn, cn = stats(ln)
            rn = [mn[0] - tgt[0], mn[1] - tgt[1]]
            if mp.sqrt(rn[0] ** 2 + rn[1] ** 2) < nr:
                break
            t /= 2
        lam, r, cov = ln, rn, cn
    w = cond(lam)
    out = np.empty((NX, NX), dtype=object)
    for y in range(NX):
        for x in range(NX):
            out[x, y] = mp.mpf(0) if w[y] is None else w[y][x] * m[y]
    return out.reshape(NX * NX), lam


# ------------------------------------------------------------------ ridge
def ref_standardiser(X):
    """population mean / sd of the columns of the (float) X, in mpf; sd <= 1e-12 -> scale 1."""
    Xm = M(X)
    n = Xm.shape[0]
    mean = [mp.fsum(Xm[:, j]) / n for j in range(Xm.shape[1])]
    sd = []
    for j in range(Xm.shape[1]):
        s = mp.sqrt(mp.fsum((Xm[i, j] - mean[j]) ** 2 for i in range(n)) / n)
        sd.append(mp.mpf(1) if s <= mp.mpf("1e-12") else s)
    return mean, sd


def _solve(A, Bm):
    Ainv = mp.inverse(A)
    return Ainv * Bm


def ref_ridge_fit(Xs, Y, lam):
    """Centred ridge on standardised (mp) Xs [n,d], Y [n,k]: returns (W [d,k], b [k])."""
    n, d = len(Xs), len(Xs[0])
    k = len(Y[0])
    xm = [mp.fsum(Xs[i][j] for i in range(n)) / n for j in range(d)]
    ym = [mp.fsum(Y[i][j] for i in range(n)) / n for j in range(k)]
    Xc = mp.matrix([[Xs[i][j] - xm[j] for j in range(d)] for i in range(n)])
    Yc = mp.matrix([[Y[i][j] - ym[j] for j in range(k)] for i in range(n)])
    A = Xc.T * Xc + mp.mpf(float(lam)) * mp.eye(d)
    W = _solve(A, Xc.T * Yc)
    b = [ym[j] - mp.fsum(xm[c] * W[c, j] for c in range(d)) for j in range(k)]
    return W, b, xm, ym


def ref_ridge_cv(X, Y, folds, grid):
    """Mean held-fold squared error per lambda (the producer's rule), in mpf."""
    mean, sd = ref_standardiser(X)
    Xm, Ym = M(X), M(Y)
    Xs = [[(Xm[i, j] - mean[j]) / sd[j] for j in range(Xm.shape[1])] for i in range(len(Xm))]
    Yl = [list(r) for r in Ym]
    err = [mp.mpf(0)] * len(grid)
    for tr, ho in folds:
        Xt, Yt = [Xs[i] for i in tr], [Yl[i] for i in tr]
        for gi, lam in enumerate(grid):
            W, b, xm, ym = ref_ridge_fit(Xt, Yt, lam)
            tot = mp.mpf(0)
            for i in ho:
                for jo in range(len(Yl[0])):
                    pred = ym[jo] + mp.fsum((Xs[i][c] - xm[c]) * W[c, jo] for c in range(len(xm)))
                    tot += (Yl[i][jo] - pred) ** 2
            err[gi] += tot / len(ho) / len(folds)
    return err


def ref_ridge_predict(X, Xnew, Y, lam):
    """Full fit on all rows with the CAL standardiser, prediction on Xnew (mpf object array)."""
    mean, sd = ref_standardiser(X)
    Xm, Ym, Xn = M(X), M(Y), M(Xnew)
    Xs = [[(Xm[i, j] - mean[j]) / sd[j] for j in range(Xm.shape[1])] for i in range(len(Xm))]
    W, b, _, _ = ref_ridge_fit(Xs, [list(r) for r in Ym], lam)
    out = np.empty((len(Xn), len(b)), dtype=object)
    for i in range(len(Xn)):
        z = [(Xn[i, j] - mean[j]) / sd[j] for j in range(Xn.shape[1])]
        for jo in range(len(b)):
            out[i, jo] = b[jo] + mp.fsum(z[c] * W[c, jo] for c in range(len(z)))
    return out


def ref_ridge_map_predict(m, Xnew):
    """Prediction of a float RidgeMap exactly (mpf): ((X - mean)/scale) @ W + b."""
    Xn, mean, scale, W, b = M(Xnew), M(m.mean), M(m.scale), M(m.W), M(m.b)
    W = W.reshape(W.shape[0], -1)
    b = np.atleast_1d(b)
    out = np.empty((len(Xn), W.shape[1]), dtype=object)
    for i in range(len(Xn)):
        z = [(Xn[i, j] - mean[j]) / scale[j] for j in range(Xn.shape[1])]
        for jo in range(W.shape[1]):
            out[i, jo] = mp.fsum(z[c] * W[c, jo] for c in range(len(z))) + b[jo]
    return out


# ------------------------------------------------------------------ projections
def ref_project_disk(m):
    m = np.asarray(m, dtype=np.complex128)
    re, im = M(m.real), M(m.imag)
    outr, outi = np.empty(m.shape, dtype=object), np.empty(m.shape, dtype=object)
    for i in np.ndindex(*m.shape):
        mod = mp.sqrt(re[i] ** 2 + im[i] ** 2)
        s = 1 / mod if mod > 1 else mp.mpf(1)
        outr[i], outi[i] = re[i] * s, im[i] * s
    return outr, outi


def ref_project_simplex(p):
    """Exact (Fraction) Euclidean projection of each float row onto the simplex."""
    out = np.empty(np.asarray(p).shape, dtype=object)
    for r, row in enumerate(np.asarray(p, dtype=np.float64)):
        fr = [Fraction(float(v)) for v in row]
        u = sorted(fr, reverse=True)
        css, theta = Fraction(0), Fraction(0)
        for k, v in enumerate(u, 1):
            css += v
            if v - (css - 1) / k > 0:
                theta = (css - 1) / k
        for c, v in enumerate(fr):
            x = max(v - theta, Fraction(0))
            out[r, c] = mp.mpf(x.numerator) / mp.mpf(x.denominator)
    return out


# ------------------------------------------------------------------ LayerNorm
def ref_ln(a_row, gamma, beta, eps):
    a, g, be = M(a_row), M(gamma), M(beta)
    d = len(a)
    mean = mp.fsum(a) / d
    c = [v - mean for v in a]
    sig = mp.sqrt(mp.fsum(v * v for v in c) / d + mp.mpf(float(eps)))
    return np.array([g[i] * c[i] / sig + be[i] for i in range(d)], dtype=object), sig


def ref_softmax(z):
    z = M(z)
    m = max(z)
    e = [mp.exp(v - m) for v in z]
    s = mp.fsum(e)
    return np.array([v / s for v in e], dtype=object)


def ref_entropy(p):
    p = M(p)
    return -mp.fsum(v * mp.log(v) for v in p if v > 0)


def errs(got, ref) -> np.ndarray:
    """Elementwise |float64 - reference| as a float array (inf where a finite value meets nan)."""
    got = np.asarray(got, dtype=np.float64)
    ref = np.asarray(ref, dtype=object)
    out = np.zeros(ref.shape)
    for i, r in np.ndenumerate(ref):
        out[i] = float("inf") if mp.isnan(r) else float(abs(mp.mpf(float(got[i])) - r))
    return out
