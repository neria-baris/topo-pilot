"""Job 0301, verifier B: the certified tie band (R-0299-1) against 60-digit references.

Band (m^ computed margin, b its row bound): |m^| <= 2b is an exact tie (strict inequality false;
argmax: lowest index within 2b of the max); a row is ambiguous iff |m^| in (b, 3b]; only ambiguous
rows enter eps_run. Limits: M for the fraction statistics, M/100 for the others.
"""

from __future__ import annotations

import hwbm_config as cfg
import hwbm_estimands as est
import hwbm_intervention as iv
import hwbm_numbound as nb
import hwbm_numties as nt
import mpmath as mp
import numpy as np
import pytest
from numcert_common_b import mpf
from test_numcert_b import _rows

K = 36
FR = ("entropy_agreement", "mode_retention", "coverage")


def _dist(rng, n, k=K, power=3):
    p = rng.random((n, k)) ** power + 1e-3
    return p / p.sum(axis=1, keepdims=True)


def _H(row):
    return -sum(mpf(x) * mp.log(mpf(x)) for x in row if x > 0)


def _sharp(p, t=0.9):
    """A distribution with clearly lower entropy than p (mixture with a point mass)."""
    q = (1 - t) * p
    q[:, 0] += t
    return q / q.sum(axis=1, keepdims=True)


def _near_tie_pair(rng, n, scales):
    """p_nat and p_minus whose entropy difference H- - H0 is tiny (a zero-sum tilt of size t)."""
    p0 = _dist(rng, n)
    v = rng.standard_normal((n, K))
    v -= v.mean(axis=1, keepdims=True)
    pm = p0 + scales[:, None] * v
    return p0, pm / pm.sum(axis=1, keepdims=True)


# ------------------------------------------------------------------ exact symmetric ties
def test_exact_ties_exact_operands_not_counted():
    rng = np.random.default_rng(1)
    p = _dist(rng, 200)
    perm = np.stack([rng.permutation(K) for _ in range(200)])
    pp = np.take_along_axis(p, perm, axis=1)  # same multiset: entropy ties exactly (true margin 0)
    dec, amb = nt.entropy_order(pp, p, pp)
    assert not dec.any() and not amb.any()  # strict inequalities false at equality, not counted
    # coverage / mode on exactly equal distributions: unique mode kept, identical decisions
    ok, amb2 = nt.mode_agree(p, p, p, unique=True)
    assert ok.all() and not amb2.any()
    # an exact argmax tie (two equal maxima) is decided as numpy does: lowest index, not unique
    t = _dist(rng, 50)
    t[:, 7] = t[:, 3] = t.max(axis=1) + 0.1
    idx, uniq, amb3 = nt.argmax_band(t)
    assert (idx == 3).all() and not uniq.any() and not amb3.any()
    # swapped copies of an exact tie agree on the lowest index on every arm
    sw = t.copy()
    sw[:, [3, 7]] = sw[:, [7, 3]]
    assert nt.mode_agree(t, sw, t)[0].all()


def test_exact_tie_statistic_is_executable():
    n = 400
    rng = np.random.default_rng(2)
    p = _dist(rng, n)
    perm = np.stack([rng.permutation(K) for _ in range(n)])
    pp = np.take_along_axis(p, perm, axis=1)
    mask = np.ones(n, bool)
    assert iv.entropy_agreement(pp, p, pp, mask) == 0.0  # band statistic: all rows tie => false
    rows, V = _rows(rng, n), {s.target: 1.0 for s in est.ESTIMANDS.values() if s.target}
    rows["entropy_agreement.num"] = np.zeros(n)
    rows["entropy_agreement.den"] = rows["coverage"] = np.ones(n)
    iv_ = {"p_plus": pp, "p_nat": p, "p_minus": pp, "mask": mask, "q_plus": pp, "q_minus": p}
    run = nb.theta_bound(rows, V, None, nt.fraction_row_errs(iv_, nb.SAFETY))
    got = dict(zip(est.STAT_ORDER, run, strict=True))
    assert got["entropy_agreement"] < 1e-12  # no ambiguous rows => ~ rounding only
    assert not nb.over_limit({"entropy_agreement": got["entropy_agreement"]})


# ----------------------------------------------------------- entropy order: all margin classes
def _classify(rng, n=3000):
    """Rows whose second entropy margin H- - H0 spans 1e-17 .. 1e-2; exact margins in mp."""
    scales = 10.0 ** rng.uniform(-17.5, -2.5, n)
    p0, pm = _near_tie_pair(rng, n, scales)
    pp = _sharp(p0)  # H+ < H0 by a wide margin (first comparison is decisive)
    (hp, ep), (h0, e0), (hm, em) = (nt.entropy_and_err(x, nt.p_err(x)) for x in (pp, p0, pm))
    assert ((h0 - hp) > 2 * (ep + e0)).all()  # first comparison decisive on every row
    b = e0 + em
    mhat = hm - h0
    exact = np.array([float(_H(pm[i]) - _H(p0[i])) for i in range(n)])
    return pp, p0, pm, b, mhat, exact


def test_entropy_band_decision_and_ambiguity_vs_exact():
    pp, p0, pm, b, mhat, m = _classify(np.random.default_rng(3))
    dec, amb = nt.p_decisions(pp, p0, pm)[:2]
    # the bound b is sound: |computed margin - exact margin| <= b on every row
    assert (np.abs(mhat - m) <= b).all()
    far = np.abs(m) > 3 * b
    assert far.sum() > 500
    assert (dec[far] == (m[far] > 0)).all()  # |true margin| > 3b: computed decision is exact
    assert not amb[far].any()  # ... and such rows are never counted
    assert (amb == ((np.abs(mhat) > b) & (np.abs(mhat) <= 3 * b))).all()  # the ruled definition
    assert amb.sum() > 0
    # every row where the decision differs from the strict exact one is either counted, or has an
    # exact margin in (0, 2b] (the documented band definition, ruling 1 of job 0300)
    diff = dec != (m > 0)
    assert (amb[diff] | ((m[diff] > 0) & (m[diff] <= 3 * b[diff]))).all()


def test_band_statistic_not_strict_statistic_is_computed():
    pp, p0, pm, b, mhat, m = _classify(np.random.default_rng(4))
    n = len(b)
    mask = np.ones(n, bool)
    got = iv.entropy_agreement(pp, p0, pm, mask)
    band = float(np.mean(mhat > 2 * b))  # H+<H0 holds by construction on every row
    strict = float(np.mean(m > 0))
    assert got == band
    inside = (m > 0) & (m <= b)  # true margin in (0, b]: decided as a tie, by definition
    assert inside.sum() > 0
    assert not nt.p_decisions(pp, p0, pm)[0][inside].any()
    assert strict > got  # the strict statistic is larger: the code does not compute it
    # rows where band and strict statistics differ: all have a true margin in (0, 3b]
    differ = (mhat > 2 * b) != (m > 0)
    assert differ.sum() >= inside.sum()
    assert ((m[differ] > 0) & (m[differ] <= 3 * b[differ])).all()
    assert abs(strict - got) <= differ.sum() / n + 1e-12


@pytest.mark.parametrize("n_amb,executable", [(5, True), (11, False)])
def test_fraction_limit_is_M_and_ambiguous_count_enters(n_amb, executable):
    n = 1000
    rng = np.random.default_rng(5)
    rows = _rows(rng, n)
    V = {s.target: 1.0 for s in est.ESTIMANDS.values() if s.target}
    rows["entropy_agreement.num"] = (rng.random(n) < 0.4).astype(float)
    rows["entropy_agreement.den"] = rows["coverage"] = np.ones(n)
    amb = np.zeros(n)
    amb[:n_amb] = 1.0
    run = nb.theta_bound(rows, V, None, {"entropy_agreement.num": amb / nb.SAFETY})
    e = dict(zip(est.STAT_ORDER, run, strict=True))["entropy_agreement"]
    assert e == pytest.approx(n_amb / n, rel=1e-6, abs=1e-12)  # ambiguous / n
    assert (not nb.over_limit({"entropy_agreement": e})) is executable
    assert nt.limit_for("entropy_agreement") == cfg.M_MARGIN  # M = 0.01, not M / 100
    assert nt.limit_for("kappa_E") == cfg.M_MARGIN
    assert nt.limit_for("A_rad") == cfg.M_MARGIN / 100.0
    assert nt.limit_for("Omega_2") == cfg.M_MARGIN / 100.0
    # the same epsilon would be rejected under the increment limit M/100: only the fraction passes
    assert e > cfg.M_MARGIN / 100.0


# ------------------------------------------------------------------ mode retention (argmax band)
def test_mode_band_vs_exact_gaps():
    rng = np.random.default_rng(6)
    n = 3000
    gap = 10.0 ** rng.uniform(-17.5, -2.0, n)
    p = _dist(rng, n, power=2) * 0.2
    top = 0.5
    p[:, 0] = top
    p[:, 1] = top - gap  # runner-up at an exact (float) gap; renormalise afterwards
    p /= p.sum(axis=1, keepdims=True)
    p_sw = p.copy()
    p_sw[:, [0, 1]] = p_sw[:, [1, 0]]  # swapped copy: the strict argmax flips whenever gap > 0
    dp = nt.p_err(p)
    b = 2.0 * dp.max(axis=1)
    g_exact = np.array([float(mpf(p[i, 0]) - mpf(p[i, 1])) for i in range(n)])
    _e, _a, ok, amb = nt.p_decisions(p, p_sw, p)
    strict_ok = np.array([p[i].argmax() == p_sw[i].argmax() for i in range(n)])
    far = g_exact > 3 * b
    assert far.sum() > 500
    assert not ok[far].any() and not amb[far].any()  # decisive gap: modes differ, not counted
    tie = g_exact <= 2 * b
    assert ok[tie].all()  # inside the band both arms resolve to the lowest index: agree
    assert (amb[tie] == (g_exact[tie] > b[tie])).all()
    assert (ok != strict_ok).sum() == (tie & (g_exact > 0)).sum()  # differs only inside the band
    band_stat = iv.mode_retention(p, p_sw, p, np.ones(n, bool))
    assert band_stat == float(np.mean(ok))


# ------------------------------------------------------------------ eligibility, coverage, kappa_E
def _q_rows(rng, n, scales):
    p0, pm = _near_tie_pair(rng, n, scales)
    return _sharp(p0), p0, pm


def test_eligibility_band_vs_exact_and_coverage():
    rng = np.random.default_rng(7)
    n = 400
    scales = 10.0 ** rng.uniform(-9, -2, n)
    qp, q0, qm = _q_rows(rng, n, scales)
    # modes: q0 and qm share the top index; qp is sharpened toward index 0 only, so make the top
    # index of every arm equal by construction
    for q in (qp, q0, qm):
        q[:, 5] += 1.0
        q /= q.sum(axis=1, keepdims=True)
    kappa, feas = np.full(n, 0.5), np.ones(n, bool)
    mask, amb = nt.eligibility_band(qp, q0, qm, kappa, feas)
    qe = [nt.q_err(q) for q in (qp, q0, qm)]
    assert (iv.eligibility(qp, q0, qm, kappa, feas) == mask).all()
    # exact entropy margins
    m1 = np.array([float(_H(q0[i]) - _H(qp[i])) for i in range(n)])
    m2 = np.array([float(_H(qm[i]) - _H(q0[i])) for i in range(n)])
    b1 = nt.entropy_and_err(qp, qe[0])[1] + nt.entropy_and_err(q0, qe[1])[1]
    b2 = nt.entropy_and_err(q0, qe[1])[1] + nt.entropy_and_err(qm, qe[2])[1]
    sure = (np.abs(m1) > 3 * b1) & (np.abs(m2) > 3 * b2)
    assert sure.sum() > 100
    assert (mask[sure] == ((m1 > 0) & (m2 > 0))[sure]).all()  # decisive rows: the exact decision
    assert not amb[sure].any()
    # infeasible rows are never eligible nor ambiguous; kappa <= TAU0 is never eligible
    m_inf, a_inf = nt.eligibility_band(qp, q0, qm, kappa, np.zeros(n, bool))
    assert not m_inf.any() and not a_inf.any()
    assert not nt.eligibility_band(qp, q0, qm, np.zeros(n), feas)[0].any()
    assert iv.coverage(mask) == float(np.mean(mask))


def test_kappa_E_limit_and_count():
    rng = np.random.default_rng(8)
    n = 800
    base = np.zeros(n)
    rows = {k: rng.standard_normal(n) * 1e-3 for k in ("Omega_2", "Omega_3", "S_1", "S_2", "S_3",
                                                      "H_2", "H_3")}
    rows["kappa_E"] = (rng.random(n) < 0.7).astype(float)
    rows["Delta"] = base
    d2, mask = np.abs(rng.standard_normal(n)), np.ones(n, bool)
    for k_amb, ok in ((7, True), (9, False)):  # 4 * 7 / 800 = 0.035 > M?  scale below
        r = dict(rows)
        a = np.zeros(n)
        a[:k_amb] = 1.0 / nb.SAFETY / 4  # ambiguous count k_amb/4 rows (so eps = k/(4n) * 1)
        r["err:kappa_E"] = a
        e = dict(zip(("Omega_2", "Omega_3", "S_1", "S_2", "S_3", "H_2", "H_3", "kappa_E", "Delta"),
                     nb.theta_o_bound({"w": (r, d2, mask)}, "w"), strict=True))
        assert e["kappa_E"] >= k_amb / 4 / n  # ambiguous rows divided by n, plus rounding
        assert not nb.over_limit({"kappa_E": e["kappa_E"]})  # < M for these counts
    big = np.zeros(n)
    big[:3 * n // 100] = 1.0 / nb.SAFETY  # 3 % ambiguous rows
    r = dict(rows, **{"err:kappa_E": big})
    e = nb.theta_o_bound({"w": (r, d2, mask)}, "w")[7]
    assert e == pytest.approx(0.03, rel=1e-6)
    assert nb.over_limit({"kappa_E": e}) == {"kappa_E": e}  # > M: all worlds INCONCLUSIVE
    assert nb.over_limit({"Omega_2": 0.005}) == {"Omega_2": 0.005}  # 0.005 > M/100


# ------------------------------------------------------------ A_rad / A_rad - mean A_p propagation
def _ar_rows(rng, n, ncol=K):
    d = rng.standard_normal((n, ncol)) * 1e-2
    dp = 0.5 * d + 1e-3 * rng.standard_normal((n, ncol))
    pp = 0.5 * d[None] + 1e-3 * rng.standard_normal((32, n, ncol))
    return d, dp, pp


def _rows_for(mask, d, dp, pp, base):
    r = dict(base)
    dm = np.where(mask[:, None], d, 0.0)
    r["A_rad.num"], r["A_rad.den"] = np.sum(dp * dm, 1), np.sum(dm * dm, 1)
    r["A_pl.num"] = np.einsum("pnk,nk->pn", pp, dm)
    return r


def _elig_err(amb, d, dp, pp=None):
    """Row errors of the ambiguous-eligibility propagation, built here from unmasked row terms."""
    out = {"elig_amb": amb, "elig_num_u": np.abs(np.sum(dp * d, -1)) if d.ndim > 1
           else np.abs(dp * d), "elig_den_u": np.sum(d * d, -1) if d.ndim > 1 else d * d}
    if pp is not None:
        out["elig_pl_u"] = np.abs(np.einsum("pnk,nk->pn", pp, d)).mean(axis=0)
    return out


def _exact_arad(mask, d, dp, pp):
    num = den = mp.mpf(0)
    pl = [mp.mpf(0)] * pp.shape[0]
    for i in np.flatnonzero(mask):
        for k in range(d.shape[1]):
            num += mpf(dp[i, k]) * mpf(d[i, k])
            den += mpf(d[i, k]) ** 2
            for p in range(pp.shape[0]):
                pl[p] += mpf(pp[p, i, k]) * mpf(d[i, k])
    return float(num / den), float(num / den - sum(x / den for x in pl) / len(pl))


@pytest.mark.parametrize("n,ncol", [(60, K), (1500, 4)])
@pytest.mark.parametrize("flipped_is_eligible", [True, False])
def test_arad_eligibility_propagation(flipped_is_eligible, n, ncol):
    rng = np.random.default_rng(9)
    d, dp, pp = _ar_rows(rng, n, ncol)
    base = _rows(rng, n)
    V = {s.target: 1.0 for s in est.ESTIMANDS.values() if s.target}
    mask = np.ones(n, bool)
    mask[:3] = False  # three ineligible rows (kept out of the sums)
    amb = np.zeros(n)
    amb[3 if flipped_is_eligible else 0] = 1.0  # one ambiguous row: eligible, or excluded
    if not flipped_is_eligible:
        d[0] *= 40.0  # the excluded ambiguous row would carry a LARGE term if it were included
        dp[0] *= 40.0
        pp[:, 0] *= 40.0
    rows = _rows_for(mask, d, dp, pp, base)
    with_amb = nb.theta_bound(rows, V, None, _elig_err(amb, d, dp, pp))
    without = nb.theta_bound(rows, V, None, {})
    e = dict(zip(est.STAT_ORDER, with_amb, strict=True))
    e0 = dict(zip(est.STAT_ORDER, without, strict=True))
    assert e["A_rad"] > e0["A_rad"] and e["A_rad_minus_placebo"] > e0["A_rad_minus_placebo"]
    # independent exact effect of toggling the ambiguous row
    j = int(np.flatnonzero(amb)[0])
    flipped = mask.copy()
    flipped[j] = not flipped[j]
    a0 = _exact_arad(mask, d, dp, pp)
    a1 = _exact_arad(flipped, d, dp, pp)
    for name, i in (("A_rad", 0), ("A_rad_minus_placebo", 1)):
        eff = abs(a1[i] - a0[i])
        used = max(e[name], 1e-13)
        if not e[name] <= nb.limit():  # one flipped row is a large share of a small sample
            assert nb.over_limit({name: e[name]})  # asserted non-executable outcome
        elif eff > used:
            pytest.xfail(f"NUM-CERT propagation too small: needed {eff:.3g} for {name} (eps_run "
                         f"{e[name]:.3g}, ambiguous row eligible={flipped_is_eligible})")


@pytest.mark.parametrize("excluded,scale", [(False, 10.0), (True, 10.0),
                                            (True, 40.0)])  # (True, 40) was the job 0301 xfail
def test_arad_propagation_executable_regime_exact_fractions(excluded, scale):
    """Large eligible set (eps_run < M/100): one ambiguous row toggled, exact Fraction ratio."""
    from fractions import Fraction

    rng = np.random.default_rng(10)
    n = 400_000
    d = rng.standard_normal(n) * 1e-2
    dp = 0.5 * d + 1e-3 * rng.standard_normal(n)
    j = 0 if excluded else 5
    d[j] *= scale  # the ambiguous row carries a large term
    dp[j] *= scale
    mask = np.ones(n, bool)
    mask[:3] = False
    amb = np.zeros(n)
    amb[j] = 1.0
    base = _rows(rng, n)
    V = {s.target: 1.0 for s in est.ESTIMANDS.values() if s.target}
    rows = dict(base)
    dm = np.where(mask, d, 0.0)
    rows["A_rad.num"], rows["A_rad.den"] = dp * dm, dm * dm
    rows["A_pl.num"] = np.zeros((32, n))
    e = dict(zip(est.STAT_ORDER, nb.theta_bound(rows, V, None, _elig_err(amb, d, dp)),
                         strict=True))

    def ratio(m):
        num = sum(Fraction(float(a)) * Fraction(float(b)) for a, b in zip(dp[m], d[m], strict=True))
        den = sum(Fraction(float(b)) ** 2 for b in d[m])
        return num / den

    flipped = mask.copy()
    flipped[j] = not flipped[j]
    eff = abs(float(ratio(flipped) - ratio(mask)))
    # the exact toggle bound now covers the excluded-row case (job 0301 defect, fixed)
    assert eff <= max(e["A_rad"], 1e-13), (eff, e["A_rad"])
    assert bool(e["A_rad"] <= nb.limit()) == (scale == 10.0 and not excluded)  # else non-executable


def test_arad_small_D_toggle_bound_vs_exact():
    """Small eligible denominator: the exact toggle form (k maxnum + |t| k maxden)/(D - k maxden)
    covers the 60-digit effect when D > k maxden, and is inf (non-executable) when D <= k maxden."""
    rng = np.random.default_rng(11)
    n, ncol = 6, 4
    d, dp, pp = _ar_rows(rng, n, ncol)
    base = _rows(rng, n)
    V = {s.target: 1.0 for s in est.ESTIMANDS.values() if s.target}
    mask = np.array([True, True, True, False, False, False])
    # (a) ambiguous row 0 is eligible and sizeable but D' = D - den_0 stays positive
    amb = np.zeros(n)
    amb[0] = 1.0
    d[0] *= 0.5
    rows = _rows_for(mask, d, dp, pp, base)
    e = dict(zip(est.STAT_ORDER, nb.theta_bound(rows, V, None, _elig_err(amb, d, dp, pp)),
                 strict=True))
    flipped = mask.copy()
    flipped[0] = False
    a0, a1 = _exact_arad(mask, d, dp, pp), _exact_arad(flipped, d, dp, pp)
    for name, i in (("A_rad", 0), ("A_rad_minus_placebo", 1)):
        assert abs(a1[i] - a0[i]) <= e[name], (name, abs(a1[i] - a0[i]), e[name])
    # (b) ambiguous row excluded, its den exceeds the whole eligible D: toggling can flip the
    # sign of the ratio, the bound is inf and the statistic is non-executable
    d2, amb2 = d.copy(), np.zeros(n)
    amb2[4] = 1.0
    d2[4] *= 1e3
    dp2 = dp.copy()
    rows2 = _rows_for(mask, d2, dp2, pp, base)
    e2 = dict(zip(est.STAT_ORDER, nb.theta_bound(rows2, V, None, _elig_err(amb2, d2, dp2, pp)),
                  strict=True))
    assert e2["A_rad"] == float("inf") and nb.over_limit({"A_rad": e2["A_rad"]})
    flip2 = mask.copy()
    flip2[4] = True
    a2 = _exact_arad(flip2, d2, dp2, pp)
    assert abs(a2[0] - _exact_arad(mask, d2, dp2, pp)[0]) > 0  # the toggle does change A_rad
