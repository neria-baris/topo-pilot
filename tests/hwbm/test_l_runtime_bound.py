"""Job 0296 tests: the NUM-CERT run-time a-posteriori bound and the executability limit
(ruling R-0294-1). For every regime the verifiers found, either the float64 result lies within the
run-time bound of a 60-digit mpmath / exact Fraction reference, or the statistic is declared not
executable (eps_run > M/100). A silent pass is impossible: each case asserts one of the two."""

from __future__ import annotations  # noqa: I001

import sys
from fractions import Fraction
from pathlib import Path

import mpmath as mp
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb  # noqa: E402

mp.mp.dps = 60
OUT: list = []


def M(x):
    return np.vectorize(lambda v: mp.mpf(float(v)), otypes=[object])(np.asarray(x))


def covered_or_not_executable(name, err, bound):
    nb = hb("hwbm_numbound")
    ok_cov, ok_nx = err <= bound, bound > nb.limit()
    verdict = "NOT EXECUTABLE" if ok_nx else "covered" if ok_cov else "MISS"
    OUT.append((name, err, bound, verdict))
    print(f"R0294 {name}: err={err:.3e} eps_run={bound:.3e} {verdict}")
    assert ok_cov or ok_nx, f"{name}: err {err:.3e} > eps_run {bound:.3e} <= limit"


def test_limit_is_m_over_100():
    nb, cfg = hb("hwbm_numbound"), hb("hwbm_config")
    assert nb.limit() == cfg.M_MARGIN / 100 == 1e-4
    assert nb.SAFETY >= 4


# ---------------------------------------------------------------- LN: offsets, near-constant
def _ln_ref(a, g, be, e):
    d = len(a)
    am = M(a)
    mu = mp.fsum(am) / d
    c = [x - mu for x in am]
    s = mp.sqrt(mp.fsum(x * x for x in c) / d + mp.mpf(e))
    return [mp.mpf(float(gi)) * ci / s + mp.mpf(float(bi)) for gi, ci, bi in zip(g, c, be)], s


@pytest.mark.parametrize("base,spread,d,e", [
    (0.0, 1.0, 64, 1e-5), (1e3, 1.0, 64, 1e-5), (7.0, 1e-9, 64, 1e-5), (7.0, 1e-9, 64, 1e-12),
    (1e6, 1e-3, 64, 1e-5), (1e6, 1e-3, 64, 1e-12), (5.0, 1e-4, 24, 1e-5),
    (5.0, 1e-7, 24, 1e-5)])
def test_ln_out_sigma_logits(base, spread, d, e):
    ln, nb = hb("hwbm_ln"), hb("hwbm_numbound")
    rng = np.random.default_rng(9)
    a = base + spread * rng.normal(size=(2, d))
    g, be, WU = 1 + 0.3 * rng.normal(size=d), 0.2 * rng.normal(size=d), rng.normal(size=(12, d))
    b = nb.ln_bound(a, g, be, e)
    dz = nb.SAFETY * nb.logits_bound(a, WU, g, be, e)
    got_u, got_s = ln.ln_out(a, g, be, e), ln.sigma(a, e)
    got_z = ln.closed_form_logits(a, WU, g, be, e)
    for r in range(2):
        u, s = _ln_ref(a[r], g, be, e)
        eu = np.array([float(abs(mp.mpf(float(x)) - y)) for x, y in zip(got_u[r], u)])
        zr = [mp.fsum(mp.mpf(float(WU[v, j])) * u[j] for j in range(d)) for v in range(12)]
        ez = np.array([float(abs(mp.mpf(float(x)) - y)) for x, y in zip(got_z[r], zr)])
        tag = f"ln[{base:g}+{spread:g},eps={e:g}]"
        covered_or_not_executable(tag + ".sigma", float(abs(mp.mpf(float(got_s[r])) - s)),
                                  nb.SAFETY * b["d_sigma"][r])
        k, j = int(np.argmax(eu / (b["d_out"][r] + 1e-300))), int(np.argmax(ez / dz[r]))
        covered_or_not_executable(tag + ".out", eu[k], nb.SAFETY * b["d_out"][r, k])
        covered_or_not_executable(tag + ".logits", ez[j], dz[r, j])


def test_ln_mediated_and_softmax():
    ln, nb = hb("hwbm_ln"), hb("hwbm_numbound")
    rng = np.random.default_rng(19)
    d, V, e = 24, 12, 1e-5
    a = 3.0 + 1e-3 * rng.normal(size=(2, d))
    apm = a + 1e-6 * rng.normal(size=(2, d))
    g, be, Wp = rng.random(d) + 0.5, 0.1 * rng.normal(size=d), rng.normal(size=(V, d))
    got = ln.ln_mediated_logits(Wp, a, apm, g, be, e)
    bnd = nb.SAFETY * nb.ln_mediated_bound(Wp, a, apm, g, be, e)
    p, dp = ln.softmax(got), nb.SAFETY * nb.softmax_bound(got)
    for i in range(2):
        u, s0 = _ln_ref(a[i], g, be, e)
        _, s1 = _ln_ref(apm[i], g, be, e)
        for v in range(V):
            w = [mp.mpf(float(Wp[v, j])) for j in range(d)]
            ref = (mp.fsum(w[j] * mp.mpf(float(be[j])) for j in range(d))
                   + s0 / s1 * mp.fsum(w[j] * (u[j] - mp.mpf(float(be[j]))) for j in range(d)))
            covered_or_not_executable(f"ln_mediated[{i},{v}]",
                                      float(abs(mp.mpf(float(got[i, v])) - ref)), bnd[i, v])
        z = M(got[i])
        ex = [mp.exp(x - max(z)) for x in z]
        for v in range(V):
            covered_or_not_executable(f"softmax[{i},{v}]",
                                      float(abs(mp.mpf(float(p[i, v])) - ex[v] / mp.fsum(ex))),
                                      dp[i, v])


# ---------------------------------------------------------------- probability differences
def _dirichlet(rng, n, k=36, conc=0.3):
    p = rng.gamma(conc, size=(n, k)) + 1e-300
    return p / p.sum(axis=1, keepdims=True)


@pytest.mark.parametrize("scale", [1.0, 1e-6, 1e-12])
def test_a_rad_q_differences(scale):
    iv, nb = hb("hwbm_intervention"), hb("hwbm_numbound")
    rng = np.random.default_rng(41)
    n = 60
    qn = _dirichlet(rng, n)
    qp = qn + scale * 0.01 * rng.normal(size=qn.shape) * qn
    qm = qn - scale * 0.01 * rng.normal(size=qn.shape) * qn
    pp, pm, mask = _dirichlet(rng, n), _dirichlet(rng, n), rng.random(n) < 0.8
    got = iv.a_rad(pp, pm, qp, qm, mask)
    rows = [i for i in range(n) if mask[i]]
    num = mp.fsum((mp.mpf(float(pp[i, k])) - mp.mpf(float(pm[i, k])))
                  * (mp.mpf(float(qp[i, k])) - mp.mpf(float(qm[i, k]))) for i in rows
                  for k in range(36))
    den = mp.fsum((mp.mpf(float(qp[i, k])) - mp.mpf(float(qm[i, k]))) ** 2 for i in rows
                  for k in range(36))
    covered_or_not_executable(f"a_rad[scale={scale:g}]", float(abs(mp.mpf(got) - num / den)),
                              nb.a_rad_bound(pp, pm, qp, qm, mask))
    d = qp - qm
    assert np.all(np.abs(d - (qp - qm)) <= nb.prob_diff_err(qp, qm))


# ---------------------------------------------------------------- Theta through row_arrays
def _theta_case(vscale=1.0, den_scale=1.0, seed=61):
    est, prb = hb("hwbm_estimands"), hb("hwbm_probes")
    rng = np.random.default_rng(seed)
    nte, ncal = 40, 80
    dims = {"mu1": 2, "mu2": 2, "mu3": 2, "eta": 2, "kappa": 1, "r": 1, "pi": 5}
    maps, sets = {}, {}
    for s in est.ESTIMANDS.values():
        for nm in (s.base, s.full):
            if nm and nm not in ("D", "D_eta") and s.target:
                if nm not in sets:
                    sets[nm] = 1e3 + rng.normal(size=(nte, 3))  # offset predictors: centring
                k = dims[s.target]
                maps[(s.target, nm)] = prb.RidgeMap(
                    1e3 + 0.01 * rng.normal(size=3), 1 + 0.1 * rng.random(3),
                    0.3 * rng.normal(size=(3, k)), 0.2 * rng.normal(size=k), 1e-3)
    sc = lambda k: vscale if k.startswith("mu") else 1.0  # noqa: E731
    tg_c = {k: sc(k) * rng.normal(size=(ncal, d)) + 0.1 for k, d in dims.items()}
    tg = {k: sc(k) * rng.normal(size=(nte, d)) * 0.3 for k, d in dims.items()}
    V = {k: est.variance_norm(v) for k, v in tg_c.items()}
    qn = _dirichlet(rng, nte)
    dq = den_scale * 0.05 * rng.normal(size=qn.shape) * qn
    iv = {"p_plus": _dirichlet(rng, nte, 36, 0.4), "p_nat": _dirichlet(rng, nte, 36, 0.4),
          "p_minus": _dirichlet(rng, nte, 36, 0.4), "q_plus": qn + dq, "q_minus": qn - dq,
          "mask": rng.random(nte) < 0.75,
          "p_pl_plus": np.array([_dirichlet(rng, nte, 36, 0.4) for _ in range(3)]),
          "p_pl_minus": np.array([_dirichlet(rng, nte, 36, 0.4) for _ in range(3)])}
    frozen = {"maps": maps, "D": rng.normal(size=(2, 2)), "D_eta": rng.normal(size=(2, 2)),
              "V": V}
    return frozen, {"sets": sets, "c": rng.normal(size=(nte, 2)), "targets": tg,
                    "interv": iv}, tg_c


def _project_mp(target, F):
    if target.startswith("mu"):
        mod = mp.sqrt(F[0] ** 2 + F[1] ** 2)
        return [x / mod for x in F] if mod > 1 else F
    if target == "pi":
        u, css, th = sorted(F, reverse=True), mp.mpf(0), mp.mpf(0)
        for k, v in enumerate(u, 1):
            css += v
            if v - (css - 1) / k > 0:
                th = (css - 1) / k
        return [max(v - th, mp.mpf(0)) for v in F]
    if target == "kappa":
        return [min(max(v, mp.mpf(0)), mp.mpf(1)) for v in F]
    return F


def _theta_ref(frozen, trows, tg_c, rows):
    est = hb("hwbm_estimands")
    tg, c, n = trows["targets"], trows["c"], len(trows["c"])
    V = {}
    for k, Y in tg_c.items():
        Ym = M(Y)
        V[k] = mp.fsum(mp.fsum((x - mp.fsum(Ym[:, j]) / len(Ym)) ** 2 for x in Ym[:, j])
                       / len(Ym) for j in range(Y.shape[1]))
    cache = {}

    def loss(t, s):
        if (t, s) not in cache:
            out = []
            for i in range(n):
                if s in ("D", "D_eta"):
                    Dm = M(frozen[s])
                    F = [mp.fsum(M(c[i])[j] * Dm[o, j] for j in range(2)) for o in range(2)]
                else:
                    m = frozen["maps"][(t, s)]
                    xs = [(mp.mpf(float(x)) - mp.mpf(float(mu))) / mp.mpf(float(sd))
                          for x, mu, sd in zip(trows["sets"][s][i], m.mean, m.scale)]
                    F = _project_mp(t, [mp.fsum(xs[j] * mp.mpf(float(m.W[j, o]))
                                                for j in range(3)) + mp.mpf(float(m.b[o]))
                                        for o in range(m.W.shape[1])])
                out.append(mp.fsum((mp.mpf(float(y)) - f) ** 2 for y, f in zip(tg[t][i], F)))
            cache[(t, s)] = out
        return cache[(t, s)]

    ref = {}
    for nm, s in est.ESTIMANDS.items():
        if s.family == "intervention" or nm == "dE":
            continue
        if s.kind == "normalised_loss":
            ref[nm] = mp.fsum(loss(s.target, s.full)) / n / V[s.target]
        else:
            ref[nm] = (mp.fsum(loss(s.target, s.base)) - mp.fsum(loss(s.target, s.full))) / n \
                / V[s.target]
    ref["dE"] = ref["E_prec"] - ref["E1"]
    F = lambda x: mp.fsum(M(np.asarray(x).ravel()))  # noqa: E731  (exact float row sums)
    iv = trows["interv"]
    m = iv["mask"]
    dq = [[mp.mpf(float(a)) - mp.mpf(float(b)) for a, b in zip(iv["q_plus"][i],
                                                                iv["q_minus"][i])]
          for i in range(n)]
    den = mp.fsum(x * x for i in range(n) if m[i] for x in dq[i])
    pd = lambda p, i: [mp.mpf(float(a)) - mp.mpf(float(b)) for a, b in zip(iv[p + "_plus"][i],  # noqa: E731
                                                                          iv[p + "_minus"][i])]
    ref["A_rad"] = mp.fsum(x * y for i in range(n) if m[i] for x, y in zip(pd("p", i), dq[i])) / den
    aps = [mp.fsum(x * y for i in range(n) if m[i]
                   for x, y in zip([mp.mpf(float(a)) - mp.mpf(float(b)) for a, b in zip(
                       iv["p_pl_plus"][p, i], iv["p_pl_minus"][p, i])], dq[i])) / den
           for p in range(3)]
    ref["A_rad_minus_placebo"] = ref["A_rad"] - mp.fsum(aps) / 3
    for k in ("entropy_agreement", "mode_retention"):  # the discrete decisions are the code's
        ref[k] = F(rows[f"{k}.num"]) / F(rows[f"{k}.den"])
    ref["coverage"] = F(rows["coverage"]) / n
    return ref


@pytest.mark.parametrize("case", ["base", "small_V", "tiny_den"])
def test_theta_scalars_runtime_bound(case):
    est, nb = hb("hwbm_estimands"), hb("hwbm_numbound")
    kw = {"base": {}, "small_V": {"vscale": 1e-4}, "tiny_den": {"den_scale": 1e-9}}[case]
    frozen, trows, tg_c = _theta_case(**kw)
    rows = est.row_arrays(frozen, trows)
    got = est.theta_from_rows(rows, frozen["V"], None)
    dV = {k: nb.variance_norm_err(v) for k, v in tg_c.items()}
    eps = nb.theta_bound(rows, frozen["V"], None, nb.rows_err(frozen, trows, dV))
    ref = _theta_ref(frozen, trows, tg_c, rows)
    for j, nm in enumerate(est.STAT_ORDER):
        covered_or_not_executable(f"theta.{nm}[{case}]", float(abs(mp.mpf(float(got[j]))
                                                                   - ref[nm])), eps[j])
    if case == "base":
        assert np.all(eps <= nb.limit()), "base case must be executable"


# ---------------------------------------------- O(1) losses with V = 3e-10 (verifier B open point)
@pytest.mark.parametrize("scale", [3e-10, 1.0])
def test_theta_o1_losses_tiny_V(scale):
    est, nb = hb("hwbm_estimands"), hb("hwbm_numbound")
    rng, n, r = np.random.default_rng(2), 400, {}
    for s in est.ESTIMANDS.values():
        if s.family == "intervention" or s.name == "dE":
            continue
        if s.kind == "normalised_loss":
            r[s.name] = scale * rng.random(n)
        else:
            r[f"{s.name}.base"] = lb = rng.random(n) + 5.0  # O(1) losses
            r[f"{s.name}.full"] = lb - 1e-3 * rng.random(n)
    V = {s.target: 3e-10 for s in est.ESTIMANDS.values() if s.target}
    got = est.theta_from_rows(r, V, None)
    eps = nb.theta_bound(r, V, None)
    fm = lambda x: sum(Fraction(float(v)) for v in x) / len(x)  # noqa: E731
    for j, (nm, s) in enumerate(est.ESTIMANDS.items()):
        if s.family == "intervention":
            continue
        if nm in r:
            ref = fm(r[nm])
        elif nm == "dE":
            ref = fm(r["E_prec"]) - fm(r["E1"])
        else:
            ref = (fm(r[f"{nm}.base"]) - fm(r[f"{nm}.full"])) / Fraction(3e-10)
        covered_or_not_executable(f"theta.{nm}[O(1) losses, V=3e-10]",
                                  float(abs(Fraction(float(got[j])) - ref)), eps[j])
    inc = [j for j, s in enumerate(est.ESTIMANDS.values()) if s.kind == "increment"
           and s.name != "dE"]
    assert np.all(eps[inc] > nb.limit())  # ulp(loss)/V: declared not executable


# ---------------------------------------------------------------- Sigma d^2 ~ 1e-18, V, ridge
@pytest.mark.parametrize("offset", [1e2, 1e6])
def test_variance_norm_bound(offset):
    est, nb = hb("hwbm_estimands"), hb("hwbm_numbound")
    Y = offset + 1e-3 * np.random.default_rng(7).normal(size=(300, 2))
    tot = mp.mpf(0)
    for j in range(2):
        col = M(Y[:, j])
        mu = mp.fsum(col) / len(col)
        tot += mp.fsum((x - mu) ** 2 for x in col) / len(col)
    err = float(abs(mp.mpf(est.variance_norm(Y)) - tot))
    assert err <= nb.SAFETY * nb.variance_norm_err(Y)


@pytest.mark.parametrize("case", ["well", "collinear", "scaled"])
def test_ridge_ill_conditioned(case):
    prb, nb, cfg = hb("hwbm_probes"), hb("hwbm_numbound"), hb("hwbm_config")
    rng = np.random.default_rng(15)
    n, d = 120, 6
    X = rng.standard_normal((n, d))
    if case == "collinear":
        X[:, 5] = X[:, 4] + 1e-9 * rng.standard_normal(n)  # cond ~ 1e18
    if case == "scaled":
        X *= np.logspace(-6, 6, d)
    Y = np.column_stack((X[:, 0] + 0.1 * rng.standard_normal(n), rng.standard_normal(n)))
    lam = float(min(cfg.RIDGE_GRID))
    m = prb.fit_ridge(X, Y, lam, (X.mean(axis=0), X.std(axis=0)))
    Xte = rng.standard_normal((8, d)) * (np.logspace(-6, 6, d) if case == "scaled" else 1)
    got, bnd = prb.predict(m, Xte), nb.SAFETY * nb.ridge_fit_err(X, Y, m, Xte)
    Xs = mp.matrix([[(mp.mpf(float(X[i, j])) - mp.mpf(float(m.mean[j]))) / mp.mpf(
        float(m.scale[j])) for j in range(d)] for i in range(n)])
    xm = [mp.fsum(Xs[i, j] for i in range(n)) / n for j in range(d)]
    ym = [mp.fsum(M(Y[:, c])) / n for c in range(2)]
    Xc = mp.matrix([[Xs[i, j] - xm[j] for j in range(d)] for i in range(n)])
    Yc = mp.matrix([[mp.mpf(float(Y[i, c])) - ym[c] for c in range(2)] for i in range(n)])
    A, R = Xc.T * Xc + mp.mpf(lam) * mp.eye(d), Xc.T * Yc
    W = [mp.lu_solve(A, R[:, c]) for c in range(2)]
    for i in range(8):
        xs = [(mp.mpf(float(Xte[i, j])) - mp.mpf(float(m.mean[j]))) / mp.mpf(float(m.scale[j]))
              for j in range(d)]
        for c in range(2):
            ref = mp.fsum((xs[j] - xm[j]) * W[c][j] for j in range(d)) + ym[c]
            covered_or_not_executable(f"ridge[{case}][{i},{c}]",
                                      float(abs(mp.mpf(float(got[i, c])) - ref)), bnd[i, c])


# ---------------------------------------------------------------- eta at 0.99 of the polygon
@pytest.mark.parametrize("frac", [0.5, 0.9, 0.99])
def test_eta_newton_bound(frac):
    orc, nb = hb("hwbm_oracle"), hb("hwbm_numbound")
    tg = []
    for psi in (0.0, np.pi / 12, np.pi / 24, 0.7):
        tg.append(frac * float(orc.polygon_radial(np.array(psi))) * np.exp(1j * psi))
    tg = np.array(tg)
    eta, conv, _ = orc.max_ent_eta(tg)
    assert conv.all()
    bnd = nb.eta_bound(eta, tg)
    Um = [(mp.mpf(float(u0)), mp.mpf(float(u1))) for u0, u1 in orc.U]
    for e, t, b in zip(eta, tg, bnd):
        def f(x, y, t=t):
            w = [mp.exp(x * u0 + y * u1) for u0, u1 in Um]
            z = mp.fsum(w)
            return (mp.fsum(wi * u[0] for wi, u in zip(w, Um)) / z - mp.mpf(float(t.real)),
                    mp.fsum(wi * u[1] for wi, u in zip(w, Um)) / z - mp.mpf(float(t.imag)))
        x = mp.findroot(f, (mp.mpf(float(e[0])), mp.mpf(float(e[1]))), tol=mp.mpf(10) ** -50)
        err = float(max(abs(x[0] - mp.mpf(float(e[0]))), abs(x[1] - mp.mpf(float(e[1])))))
        covered_or_not_executable(f"eta[{frac},{t:.3g}]", err, float(b))


# ---------------------------------------------------------------- eps_used and the family scope
def test_scoped_eps_max_and_limit_family_only():
    nb, est, inf = hb("hwbm_numbound"), hb("hwbm_estimands"), hb("hwbm_inference")
    jobs = hb("hwbm_jobs")
    assert jobs._scoped_eps is nb.scoped_eps
    env = {"eps_for": lambda n: inf.eps_for(n, {"table": {"eps": {k: 1e-12 for k in
                                                                  est.STAT_ORDER}}})}
    names = [f"w:0:{s}" for s in est.STAT_ORDER]
    run = {n: 1e-13 for n in names}
    run["w:0:G_R"], run["w:0:A_rad"], run["w:0:I_C"] = 3e-9, 2e-4, float("nan")
    eps, bad = nb.scoped_eps(env, names, run)
    assert bad == ["confound", "intervention"]  # A_rad > M/100; nan is not executable
    assert eps["w:0:G_R"] == 3e-9 and eps["w:0:E1"] == 1e-12  # max(table, run)
    assert all(eps[f"w:0:{s}"] == float("inf") for s in est.FAMILIES["intervention"])
    assert set(nb.over_limit(run)) == {"w:0:A_rad", "w:0:I_C"}
    env_nb = {"eps_for": lambda n: inf.eps_for(n, {"table": {"eps": {}}})}  # job 0293 NoBound
    assert nb.scoped_eps(env_nb, ["w:0:G_R"])[1] == ["representation"]


def test_theta_o_bound_rows():
    nb = hb("hwbm_numbound")
    so = hb("hwbm_stage_o")
    rng = np.random.default_rng(3)
    n = 50
    rows = {k: rng.normal(size=n) for k in so.O_NAMES[:-1]}
    rows["err:Omega_2"] = np.full(n, 1e-9)
    d2, mask = rng.random(n), rng.random(n) < 0.5
    b = nb.theta_o_bound({"w": (rows, d2, mask)}, "w")
    assert b.shape == (len(so.O_NAMES),) and b[0] >= nb.SAFETY * 1e-9
    assert np.all(b[1:] < 1e-12)
