"""Jobs 0295/0298, verifier B (2/3): oracle-side components (moments, eta Newton, projections,
I-projection, predictive rows, caps) against 60-digit references. eta is compared with its own
a-posteriori bound (hwbm_numbound.eta_bound); the other blocks have no run-time block (ruling 4 of
job 0296) and are compared with the smallest certified table epsilon among the scalars they feed."""

from __future__ import annotations

from fractions import Fraction

import hwbm_config as cfg
import hwbm_estimands as est
import hwbm_numbound as nb
import hwbm_oracle as orc
import hwbm_probes as prb
import hwbm_stage_o as so
import mpmath as mp
import numpy as np
import pytest
from numcert_common_b import mpf, own, tmin

O_STATS = so.O_NAMES
INTERV = ("A_rad", "entropy_agreement", "mode_retention")


def _pib(rng, n):
    x = rng.random((n, 12)) ** 8
    return x / x.sum(axis=1, keepdims=True)


def test_fourier_moments_all_k(numcert_table):
    pi = _pib(np.random.default_rng(10), 200)
    got = orc.fourier_moments(pi, 6)
    err = 0.0
    for i in range(0, 200, 7):
        for k in range(1, 7):
            ref = sum(mpf(pi[i, x]) * mp.expjpi(mp.mpf(2 * k * x) / 12) for x in range(12))
            err = max(err, abs(complex(ref) - got[i, k - 1]))
    assert err <= tmin(numcert_table, *O_STATS)


def test_cell_marginal_exact(numcert_table):
    rng = np.random.default_rng(11)
    b = rng.random((20, 144)) ** 5
    b /= b.sum(axis=1, keepdims=True)
    got = orc.cell_marginal(b)
    for i in range(20):
        for x in range(12):
            ref = sum(Fraction(float(b[i, x * 12 + y])) for y in range(12))
            assert abs(got[i, x] - float(ref)) <= tmin(numcert_table, *O_STATS)


def test_transition_multiplier_vs_mp(numcert_table):
    for p in (0.2, 0.05, 1e-9):
        for k in range(1, 7):
            n = (1 - mp.mpf(p)) / 4
            ref = 1 - 2 * n * (1 - mp.cos(2 * mp.pi * k / 12))
            assert abs(orc.transition_multiplier(p, k) - float(ref)) <= tmin(numcert_table,
                                                                           *O_STATS)


def _mp_eta(target):
    u = [(mp.cos(2 * mp.pi * j / 12), mp.sin(2 * mp.pi * j / 12)) for j in range(12)]

    def f(a, b):
        w = [mp.exp(a * x + b * y) for x, y in u]
        z = sum(w)
        return (sum(wi * x for wi, (x, _) in zip(w, u, strict=True)) / z - target[0],
                sum(wi * y for wi, (_, y) in zip(w, u, strict=True)) / z - target[1])

    return mp.findroot(f, (mp.mpf(0), mp.mpf(0)), tol=mp.mpf(10) ** -50, maxsteps=200)


@pytest.mark.parametrize("kappa", [1e-9, 1e-4, 0.3, 0.8, 0.95, 0.96])
def test_max_ent_eta_own_bound(kappa, numcert_table):
    rng = np.random.default_rng(12)
    mu = kappa * np.exp(1j * rng.uniform(-np.pi, np.pi, 3))
    eta, conv, _ = orc.max_ent_eta(mu)
    assert conv.all()
    bound = nb.eta_bound(eta, mu)
    for i in range(3):
        sol = _mp_eta((mpf(mu[i].real), mpf(mu[i].imag)))
        err = max(abs(eta[i, 0] - float(sol[0])), abs(eta[i, 1] - float(sol[1])))
        own(err, max(bound[i], tmin(numcert_table, "E_prec", "dE")), f"eta kappa {kappa}")


@pytest.mark.parametrize("kappa", [1e-6, 0.5, 0.95])
def test_maxent_moments_k_vs_mp(kappa, numcert_table):
    eta = kappa * np.random.default_rng(13).standard_normal((4, 2)) * 3
    got = orc.maxent_moments(eta, 3)
    err = 0.0
    for i in range(4):
        w = [mp.exp(mpf(eta[i, 0]) * mp.cos(2 * mp.pi * j / 12)
                    + mpf(eta[i, 1]) * mp.sin(2 * mp.pi * j / 12)) for j in range(12)]
        z = sum(w)
        for k in (1, 2, 3):
            m = sum(wj * mp.expjpi(mp.mpf(2 * k * j) / 12) for j, wj in enumerate(w)) / z
            err = max(err, abs(complex(m) - got[i, k - 1]))
    assert err <= tmin(numcert_table, *O_STATS)


def test_projection_disk_near_boundary(numcert_table):
    m = np.array([1.0 + 1e-16j, 1 + 1e-15, 0.7071067811865476 + 0.7071067811865477j,
                  3 + 4j, 1e-300 + 0j, 0j, 1e8 - 1e8j])
    got = prb.project_disk(m)
    for i, z in enumerate(m):
        zz = mp.mpc(float(z.real), float(z.imag))
        ref = zz / abs(zz) if abs(zz) > 1 else zz
        assert abs(complex(ref) - got[i]) <= tmin(numcert_table, *est.FAMILIES["representation"])


def test_projection_simplex_vs_mp(numcert_table):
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
    assert err <= tmin(numcert_table, "G_perp_pi", "G_c_pi")


def test_clip_unit_exact():
    x = np.array([-1e-300, 0.0, 1 - 1e-17, 1.0, 1 + 1e-16, 5.0])
    assert np.array_equal(prb.clip_unit(x), np.clip(x, 0, 1))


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
def test_i_projection_b_and_q(s, numcert_table):
    rng = np.random.default_rng(16)
    A = rng.random(144) ** 3 + 1e-6
    A[rng.random(144) < 0.2] = 0.0
    b = np.ones(144) * 1e-3 + 0.6 * A
    b = b / b.sum()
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
    qb = (mp.matrix([ref_flat]) * mp.matrix(T.tolist())) * mp.matrix(E.tolist())
    err_q = max(abs(q[i] - float(qb[0, i])) for i in range(36))
    assert max(err_b, err_q) <= tmin(numcert_table, *INTERV)


def test_predictive_rows_exact(numcert_table):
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
    assert err <= tmin(numcert_table, *INTERV)


def test_kappa_psibar_and_cap_moment(numcert_table):
    mu = np.array([1e-13 + 0j, 2e-12j, 0.5 * np.exp(0.3j), 0.97 * np.exp(1j * np.pi / 12),
                   0.9999 * np.exp(1j * np.pi / 6 - 1e-9j)])
    kappa, _psi = orc.kappa_psibar(mu)
    cap = orc.cap_moment(mu)
    tol = tmin(numcert_table, "kappa_E", *O_STATS)
    for i, z in enumerate(mu):
        zz = mp.mpc(float(z.real), float(z.imag))
        assert abs(kappa[i] - float(abs(zz))) <= tol
        if float(abs(zz)) > cfg.TAU0:
            r = mp.fmod(mp.arg(zz), mp.pi / 6)
            r = r + mp.pi / 6 if r < 0 else r
            rad = mp.cos(mp.pi / 12) / mp.cos(r - mp.pi / 12)
            ref = zz * min(mp.mpf(1), mp.mpf("0.99") * rad / abs(zz))
        else:
            ref = zz
        assert abs(complex(ref) - cap[i]) <= tol
