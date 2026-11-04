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
    ta, tp = nt.a_rad_elig_terms(rows, lambda x: np.asarray(x), got1["A_rad"],
                                 got1["A_rad"] - got1["A_rad_minus_placebo"])
    assert abs((eps1["A_rad"] - eps0["A_rad"]) - k * ta / D) <= 1e-9 * k * ta / D
    assert abs((eps1["A_rad_minus_placebo"] - eps0["A_rad_minus_placebo"]) - k * tp / D) \
        <= 1e-9 * k * tp / D
    assert ta > 0 and tp >= ta * 0.5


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
