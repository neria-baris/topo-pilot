# ruff: noqa: F405
"""Job 0297 (verifier A): NUM-CERT against 60-digit references, eps_used = max(table, run)
(probability differences, Theta, stage O).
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


# ======================================================================= probability differences
def _dirichlet(rng, n, k=36, conc=0.3):
    p = rng.gamma(conc, size=(n, k)) + 1e-300
    return p / p.sum(axis=1, keepdims=True)


@pytest.mark.parametrize("scale", [1.0, 1e-6, 1e-12, 1e-14])
def test_a_rad_placebo(table, scale):
    """a_rad and placebo_effects vs a_rad_bound / the same ratio bound. q+ - q- is ~scale."""
    iv, nb = hb("hwbm_intervention"), hb("hwbm_numbound")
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
    nonexec = bounded(f"a_rad[scale={scale:g}]", float(abs(mp.mpf(got) - num / den)),
                      nb.a_rad_bound(p_plus, p_minus, q_plus, q_minus, mask), table["A_rad"])
    if scale <= 1e-14:
        assert nonexec
    P = 4
    pp = np.array([_dirichlet(rng, n) for _ in range(P)])
    pm = np.array([_dirichlet(rng, n) for _ in range(P)])
    got_p = iv.placebo_effects(pp, pm, q_plus - q_minus, mask)
    dm = np.where(mask[:, None], q_plus - q_minus, 0.0)
    dd = nb.U * np.abs(dm)
    for p in range(P):
        numr = mp.fsum((M(pp[p, i]) - M(pm[p, i]))[k] * (M(q_plus[i]) - M(q_minus[i]))[k]
                       for i in range(n) if mask[i] for k in range(36))
        dpp = pp[p] - pm[p]
        rows = {"P.num": np.sum(dpp * dm, 1), "P.den": np.sum(dm * dm, 1)}
        re = {"P.num": nb.dot_rows_err(dpp, nb.U * np.abs(dpp), dm, dd),
              "P.den": nb.dot_rows_err(dm, dd, dm, dd)}
        run = nb.SAFETY * nb._ratio(rows, re, "P", None)[1]
        bounded(f"placebo_effects[{p},scale={scale:g}]",
                float(abs(mp.mpf(float(got_p[p])) - numr / den)), run,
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


@pytest.mark.parametrize("case", ["base", "small_V", "tiny_V", "tiny_den"])
def test_theta_scalars(table, case):
    """Every Theta scalar: err <= eps_used = max(table, eps_run) or asserted non-executable."""
    est, nb = hb("hwbm_estimands"), hb("hwbm_numbound")
    kw = {"base": {}, "small_V": {"vscale": 1e-4}, "tiny_V": {"vscale": 3e-5},
          "tiny_den": {"den_scale": 1e-9}}[case]
    frozen, rows, tg_c, _ = _theta_inputs(61, **kw)
    ra = est.row_arrays(frozen, rows)
    got = est.theta_from_rows(ra, frozen["V"], None)
    ref = _theta_reference(frozen, rows, tg_c)
    V_err = {k: nb.variance_norm_err(v) for k, v in tg_c.items()}
    run = nb.theta_bound(ra, frozen["V"], None, nb.rows_err(frozen, rows, V_err), V_err)
    bad, nonexec = [], []
    for nm, g, rj in zip(est.STAT_ORDER, got, run):
        r = ref[nm]
        if isinstance(r, float) and np.isnan(r):
            assert np.isnan(g), nm
            continue
        e = float(abs(mp.mpf(float(g)) - r))
        used = max(table[nm], rj) if nm in table else float("nan")
        verdict = ("NONEXEC" if rj > nb.limit() else "pass" if e <= used else "FAIL")
        LOG.append((f"theta.{nm}[{case}]", e, used, verdict))
        print(f"NUMCERT_A theta.{nm}[{case}]: err={e:.3e} table={table.get(nm, float('nan')):.3e}"
              f" run={rj:.3e} used={used:.3e} -> {verdict}")
        if verdict == "FAIL" or nm not in table:
            bad.append(f"{nm}: err {e:.3e} > eps_used {used:.3e}")
        if verdict == "NONEXEC":
            nonexec.append(nm)
    assert not bad, "NUM-CERT bound too small: " + "; ".join(bad)
    print(f"NUMCERT_A theta[{case}] non-executable: {nonexec}")
    expect = {"base": set(), "small_V": set(), "tiny_V": {"E1", "dE"},
              "tiny_den": {"A_rad", "A_rad_minus_placebo"}}[case]
    assert expect <= set(nonexec), (case, nonexec)  # ill-conditioned: declared, not silent
    if case in ("base", "small_V"):
        assert not nonexec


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


def test_stage_o_increment_small_V_O1_losses():
    """Increment (l_base - l_full)/V with V ~ 3e-10 and O(1) losses: err vs increment_err."""
    est, nb = hb("hwbm_estimands"), hb("hwbm_numbound")
    rng = np.random.default_rng(78)
    n = 300
    Y = 1.2e-5 * rng.normal(size=(n, 1)) + 2.0
    V = est.variance_norm(Y)
    lb, lf = 1.0 + rng.random(n), 1.0 + rng.random(n)
    Ym = M(Y)
    Vr = mp.fsum((Ym[i, 0] - mp.fsum(Ym[:, 0]) / n) ** 2 for i in range(n)) / n
    dV = nb.variance_norm_err(Y)
    got = est.increment(lb, lf, V)
    ref = np.array([(M(lb)[i] - M(lf)[i]) / Vr for i in range(n)], dtype=object)
    run = nb.increment_err(lb, nb.U * lb, lf, nb.U * lf, V, dV)
    nonexec = bounded("stage_o.increment[V=%.1e]" % V, errs(got, ref), run)
    assert V < 1e-9 and nonexec
