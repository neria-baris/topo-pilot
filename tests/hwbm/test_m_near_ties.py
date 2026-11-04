"""Jobs 0299/0300 tests: the certified tie band of the fraction statistics (ruling R-0299-1).
Exact ties of exact operands are decided as exact arithmetic decides them (strict inequality
false, lowest index) and never counted; only ambiguous rows (|m^| in (b, 3b]) enter eps_run; the
fraction statistics are executable up to M (1 % ambiguous rows); ambiguous eligibility rows
propagate into A_rad and A_rad - mean A_p."""

from __future__ import annotations  # noqa: I001

import sys
from pathlib import Path

import mpmath as mp
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb  # noqa: E402

mp.mp.dps = 60
FR = ("entropy_agreement", "mode_retention", "coverage")
N, K = 200, 12


def _dir(rng, n, k, conc):
    p = rng.gamma(conc, size=(n, k)) + 1e-3
    return p / p.sum(axis=1, keepdims=True)


def _H(row):
    return -mp.fsum(mp.mpf(float(x)) * mp.log(mp.mpf(float(x))) for x in row if x > 0)


def _case(seed=5):
    """Exact symmetric ties: p+ a permutation of p0 on even rows, q+ a permutation of q0 on
    every fourth row, a uniform belief row (all entries equal)."""
    rng = np.random.default_rng(seed)
    p0 = _dir(rng, N, K, 2.0)
    pp = _dir(rng, N, K, 0.5)
    pp[::2] = p0[::2, ::-1]
    pm = 0.5 / K + 0.5 * p0
    q0 = _dir(rng, N, K, 2.0)
    qp = _dir(rng, N, K, 0.5)
    qp[::4] = q0[::4][:, np.r_[1:K, 0]]
    qm = 0.5 / K + 0.5 * q0
    q0[1] = qp[1] = qm[1] = 1.0 / K
    return [pp, p0, pm, qp, q0, qm]


def _plant_mode_gap(q, rows, factor, err_fn):
    """Second-largest entry set to max - factor * b (b = 2 max err): an ambiguous argmax."""
    nt = hb("hwbm_numties")
    for i in rows:
        for _ in range(3):  # b depends weakly on the entries: iterate
            b = 2.0 * float(np.max(err_fn(q[i:i + 1])))
            j1, j2 = np.argsort(-q[i])[:2]
            q[i, j2] = q[i, j1] - factor * b
        assert nt.argmax_band(q[i:i + 1], err_fn(q[i:i + 1]))[2][0]
    return q


def _ref(pp, p0, pm, qp, q0, qm, tau, kappa):
    """Exact arithmetic on the float operands: strict entropy order, unique argmax."""
    H = [[_H(x[i]) for i in range(N)] for x in (pp, p0, pm, qp, q0, qm)]
    uniq = lambda r: int((r == r.max()).sum()) == 1  # noqa: E731
    elig = [H[3][i] < H[4][i] < H[5][i] and uniq(qp[i]) and uniq(q0[i]) and uniq(qm[i])
            and qp[i].argmax() == q0[i].argmax() == qm[i].argmax() and kappa[i] > tau
            for i in range(N)]
    m = int(sum(elig))
    ent = sum(1 for i in range(N) if elig[i] and H[0][i] < H[1][i] < H[2][i])
    mode = sum(1 for i in range(N) if elig[i] and pm[i].argmax() == p0[i].argmax()
               == pp[i].argmax())
    return {"entropy_agreement": mp.mpf(ent) / m, "mode_retention": mp.mpf(mode) / m,
            "coverage": mp.mpf(m) / N}


def _run(arrs, with_amb=True):
    est, nb, iv, nt, cfg = (hb(x) for x in ("hwbm_estimands", "hwbm_numbound",
                                             "hwbm_intervention", "hwbm_numties", "hwbm_config"))
    pp, p0, pm, qp, q0, qm = arrs
    kappa, feas = np.full(N, 0.5), np.ones(N, bool)
    mask = iv.eligibility(qp, q0, qm, kappa, feas)
    interv = {"p_plus": pp, "p_nat": p0, "p_minus": pm, "q_plus": qp, "q_minus": qm,
              "mask": mask, "p_pl_plus": pp[None], "p_pl_minus": pm[None]}
    if with_amb:
        interv["elig_amb"] = nt.eligibility_band(qp, q0, qm, kappa, feas)[1]
    frozen, trows = {"maps": {}, "D": None, "D_eta": None, "V": {}}, {
        "sets": {}, "c": np.zeros((N, 2)), "targets": {}, "interv": interv}
    rows = est.row_arrays(frozen, trows)
    got = dict(zip(est.STAT_ORDER, est.theta_from_rows(rows, {}, None)))
    eps = dict(zip(est.STAT_ORDER, nb.theta_bound(rows, {}, None, nb.rows_err(frozen, trows))))
    ref = _ref(pp, p0, pm, qp, q0, qm, cfg.TAU0, kappa)
    err = {s: float(abs(mp.mpf(float(got[s])) - ref[s])) for s in FR}
    for s in FR:
        print(f"R0300 {s}: err={err[s]:.3e} eps_run={eps[s]:.3e} theta={got[s]:.4f}")
    return err, eps, got, interv, rows


def test_exact_symmetric_ties_are_decided_exactly_and_executable():
    nb, nt = hb("hwbm_numbound"), hb("hwbm_numties")
    err, eps, got, interv, _ = _run(_case())
    assert interv["elig_amb"].sum() == 0
    for s in FR:
        assert err[s] <= eps[s], s
        assert eps[s] <= 4 * (2 * N + 4) * 2.0**-53 * max(abs(got[s]), 1.0), s  # u|theta| level
        assert not nb.over_limit({s: eps[s]}) and eps[s] <= nt.limit_for(s)
    assert not interv["mask"][1]  # the uniform row: no unique mode, decided exactly


def test_planted_ambiguous_rows_counted_and_covered():
    nt = hb("hwbm_numties")
    arrs = _case()
    _plant_mode_gap(arrs[3], [3], 2.5, nt.q_err)  # one ambiguous eligibility row (0.5 %)
    _plant_mode_gap(arrs[2], [5], 2.5, nt.p_err)  # one ambiguous mode row on p-
    err, eps, _got, interv, _ = _run(arrs)
    assert interv["elig_amb"].sum() == 1
    assert abs(eps["coverage"] - 1 / N) < 1e-12
    m = int(interv["mask"].sum())
    for s in FR:
        assert err[s] <= eps[s], s
    assert eps["coverage"] <= nt.limit_for("coverage")  # 1 / 200 = 0.5 % < 1 %: executable
    for s in ("entropy_agreement", "mode_retention"):  # taken over the m eligible rows only
        assert eps[s] >= 1 / m, s


def test_one_percent_or_more_ambiguous_is_not_executable():
    nb, nt = hb("hwbm_numbound"), hb("hwbm_numties")
    arrs = _case()
    _plant_mode_gap(arrs[3], [3, 5, 7], 2.5, nt.q_err)  # 3 / 200 = 1.5 %
    err, eps, _got, interv, _ = _run(arrs)
    assert interv["elig_amb"].sum() == 3
    for s in FR:
        assert err[s] <= eps[s]
        assert eps[s] > nt.limit_for(s) == 0.01
    assert set(nb.over_limit({f"w:0:{s}": eps[s] for s in FR})) == {f"w:0:{s}" for s in FR}
    assert not nb.over_limit({"w:0:G_R": 5e-5}) and nb.over_limit({"w:0:G_R": 2e-4})


def test_eligibility_ambiguity_propagates_into_a_rad():
    nt = hb("hwbm_numties")
    arrs = _case()
    _plant_mode_gap(arrs[3], [3, 5], 2.5, nt.q_err)
    _e0, eps0, got0, _i, rows = _run(arrs, with_amb=False)
    _e1, eps1, got1, interv, _ = _run(arrs, with_amb=True)
    k, D = 2.0, float(np.sum(rows["A_rad.den"]))
    re = nt.fraction_row_errs(interv, 4.0)
    t = nt.a_rad_elig_terms(re, np.asarray)
    ta = nt.toggle_bound(k, D, t["maxnum"], t["maxden"], got1["A_rad"])
    tp = nt.toggle_bound(k, D, t["maxnum_pl"], t["maxden"], abs(got1["A_rad"]) + abs(
        got1["A_rad"] - got1["A_rad_minus_placebo"]))
    assert abs((eps1["A_rad"] - eps0["A_rad"]) - ta) <= 1e-9 * ta
    assert abs((eps1["A_rad_minus_placebo"] - eps0["A_rad_minus_placebo"]) - tp) <= 1e-9 * tp
    assert 0 < ta <= tp


def test_band_primitives():
    nt, cfg = hb("hwbm_numties"), hb("hwbm_config")
    dec, amb = nt.gt_band(np.array([0.0, 1.5, 2.5, 3.5, 1.0]), np.array([0.0, 1, 1, 1, 0]))
    assert dec.tolist() == [False, False, True, True, True]
    assert amb.tolist() == [False, True, True, False, False]
    p = np.array([[0.4, 0.4, 0.2], [0.5, 0.3, 0.2]])
    idx, uniq, amb = nt.argmax_band(p)
    assert idx.tolist() == [0, 0] and uniq.tolist() == [False, True] and not amb.any()
    q = np.array([[0.5, 0.3, 0.2]] * 3)
    qm = np.array([[0.4, 0.33, 0.27]] * 3)
    mask, amb = nt.eligibility_band(q * 0.9 + 0.1 / 3, q, qm, np.array([0.5, cfg.TAU0, 0.5]),
                                    np.array([True, True, False]))
    assert not amb.any() and mask.tolist()[1:] == [False, False]  # kappa == TAU0 is exact


def test_kappa_e_ambiguous_rows_reach_theta_o_bound():
    nb, so = hb("hwbm_numbound"), hb("hwbm_stage_o")
    rows = {k: np.zeros(100) for k in so.O_NAMES[:-1]}
    rows["kappa_E"] = np.ones(100)
    amb = np.zeros(100)
    amb[:3] = 1.0
    rows["err:kappa_E"] = amb / nb.SAFETY
    b = nb.theta_o_bound({"w": (rows, np.zeros(100), np.ones(100, bool))}, "w")
    assert abs(b[so.O_NAMES.index("kappa_E")] - 0.03) < 1e-12


# ------------------------------------------------- job 0302: logit discrepancy into dp
def test_logit_discrepancy_enlarges_dp():
    nt = hb("hwbm_numties")
    p = _dir(np.random.default_rng(1), 4, K, 1.0)
    d0, d1 = nt.p_err(p), nt.p_err(p, np.array([0.0, 4e-9, 0.0, 4e-9]))
    assert np.array_equal(d0[[0, 2]], d1[[0, 2]])
    assert np.all(d1[[1, 3]] >= 2 * 4e-9 * p[[1, 3]]) and np.all(d1[[1, 3]] > d0[[1, 3]])


def test_near_tie_1e10_with_1e9_discrepancy_is_never_silently_decided():
    nt, nb = hb("hwbm_numties"), hb("hwbm_numbound")
    rng = np.random.default_rng(2)
    p = _dir(rng, 3, K, 1.0)
    for r in p:  # top two entries 1e-10 apart
        j1, j2 = np.argsort(-r)[:2]
        r[j2] = r[j1] - 1e-10
    disc = nb.SAFETY * 1e-9 * np.ones(3)  # observed |patched - closed form| = 1e-9
    idx0, uniq0, amb0 = nt.argmax_band(p, nt.p_err(p))
    assert uniq0.all() and not amb0.any()  # exact operands: decided strictly
    idx1, uniq1, amb1 = nt.argmax_band(p, nt.p_err(p, disc))
    assert np.all(~uniq1 | amb1)  # banded (tied set > 1) or ambiguous, never silently decided
    assert np.array_equal(idx1, np.minimum(*np.argsort(-p, axis=1)[:, :2].T))  # lowest index
    pm = 0.5 / K + 0.5 * p  # entropy order H(p+) vs H(p0) with a 1e-10-scale margin
    pp = p.copy()
    pp[:, -1] += 1e-11  # a 1e-10-scale entropy margin, same total mass
    pp[:, -2] -= 1e-11
    h = [nt.entropy_and_err(x)[0] for x in (pp, p)]
    m = np.abs(h[1] - h[0])
    assert np.all(m < 1e-9)
    b0 = sum(nt.entropy_and_err(x, nt.p_err(x))[1] for x in (pp, p))
    b1 = sum(nt.entropy_and_err(x, nt.p_err(x, disc))[1] for x in (pp, p))
    assert np.all(m > 3 * b0)  # exact operands: the 1e-10-scale margin is decided strictly
    assert np.all(m <= 3 * b1)  # with the discrepancy: banded (<= 2b) or ambiguous, never silent
    dec, amb = nt.gt_band(h[1] - h[0], b1)
    assert np.all(~dec | amb)


def test_dlogit_reaches_row_arrays_and_eps():
    est, nb = hb("hwbm_estimands"), hb("hwbm_numbound")
    arrs = _case()
    pp, p0, pm = arrs[0], arrs[1], arrs[2]
    for i in range(0, N, 2):  # top pair 1e-10 apart; p+ has it swapped, p- equals p0
        j1, j2 = np.argsort(-p0[i])[:2]
        p0[i, j2] = p0[i, j1] - 1e-10
        pm[i] = pp[i] = p0[i]
        pp[i, [j1, j2]] = p0[i, [j2, j1]]
    out = []
    for dl in (None, nb.SAFETY * 1e-9 * np.ones((3, N))):
        interv = {"p_plus": pp, "p_nat": p0, "p_minus": pm, "q_plus": arrs[3],
                  "q_minus": arrs[5], "mask": np.ones(N, bool), "p_pl_plus": pp[None],
                  "p_pl_minus": pm[None]}
        if dl is not None:
            interv["dlogit"] = dl
        frozen, trows = {"maps": {}, "D": None, "D_eta": None, "V": {}}, {
            "sets": {}, "c": np.zeros((N, 2)), "targets": {}, "interv": interv}
        rows = est.row_arrays(frozen, trows)
        out.append((rows, nb.rows_err(frozen, trows)))
    (r0, e0), (r1, e1) = out
    changed = r0["mode_retention.num"] != r1["mode_retention.num"]
    amb = e1["mode_retention.num"] > 0
    assert changed.sum() + amb.sum() > 0  # the 1e-9 discrepancy is visible in decision or eps


def test_excluded_ambiguous_row_with_large_term_is_seen():
    """Job 0301 finding: the A_rad toggle term of an ambiguous row that the mask currently
    excludes must enter eps_run (unmasked terms)."""
    nt, iv = hb("hwbm_numties"), hb("hwbm_intervention")
    arrs = _case()
    pp, p0, pm, qp, q0, qm = arrs
    _plant_mode_gap(qp, [3], 2.5, nt.q_err)
    j = int(np.argmax(qp[3]))
    qm[3] = 1e-3
    qm[3, (j + 1) % K] = 1.0 - 1e-3 * (K - 1)  # q+ - q- large on row 3
    pp[3], pm[3] = qp[3], qm[3]  # p+ - p- aligned with it: a large A_rad term
    _e, eps, got, interv, rows = _run(arrs)
    assert interv["elig_amb"][3] and not interv["mask"][3]  # ambiguous and currently excluded
    re = nt.fraction_row_errs(interv, 4.0)
    num3 = abs(float(np.sum((pp[3] - pm[3]) * (qp[3] - qm[3]))))
    den3 = float(np.sum((qp[3] - qm[3]) ** 2))
    t = nt.a_rad_elig_terms(re, np.asarray)
    ta = t["maxnum"] + abs(got["A_rad"]) * t["maxden"]
    assert t["maxnum"] >= num3 * (1 - 1e-12) and t["maxden"] >= den3 * (1 - 1e-12)
    m2 = interv["mask"].copy()
    m2[3] = True  # the toggle actually changes A_rad by about the term / D
    toggle = abs(iv.a_rad(pp, pm, qp, qm, m2) - got["A_rad"])
    assert toggle <= eps["A_rad"]
    masked = float(np.max(np.abs(rows["A_rad.num"]) + abs(got["A_rad"]) * rows["A_rad.den"]))
    assert ta > masked  # the old masked maximum would have missed it


def test_exact_toggle_bound_small_denominator():
    """Small D: removing/adding the ambiguous rows moves D a lot; the first-order k*term/D
    under-bounds, the exact (k maxnum + |theta| k maxden) / (D - k maxden) covers."""
    nt = hb("hwbm_numties")
    num = np.array([1.0, 1.0, -1.0])  # rows 0, 1 ambiguous and currently in; row 2 in
    den = np.array([1.0, 1.0, 0.1])
    N0, D0 = num.sum(), den.sum()
    th = N0 / D0
    k, mn, md = 2.0, 1.0, 1.0
    exact = abs(num[2] / den[2] - th)  # both ambiguous rows toggled out
    first = k * (mn + abs(th) * md) / D0
    assert first < exact  # first order under-bounds
    assert exact <= nt.toggle_bound(k, D0, mn, md, th)
    assert nt.toggle_bound(2.0, 1.5, 1.0, 1.0, th) == float("inf")  # D <= k maxden
