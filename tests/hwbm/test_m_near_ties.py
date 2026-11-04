"""Job 0299 tests: the near-tie bound of the fraction statistics (ruling 5, jobs/0296/review.md).
Planted ties (permuted distributions: equal entropies in exact arithmetic) flip the float
decisions; eps_run = tie rows / n + u|theta| must cover the error against a 60-digit reference.
Without ties eps_run stays at the u|theta| level."""

from __future__ import annotations  # noqa: I001

import sys
from pathlib import Path

import mpmath as mp
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb  # noqa: E402

mp.mp.dps = 60
FR = ("entropy_agreement", "mode_retention", "coverage")


def _dir(rng, n, k, conc):
    p = rng.gamma(conc, size=(n, k)) + 1e-3
    return p / p.sum(axis=1, keepdims=True)


def _H(row):
    return -mp.fsum(mp.mpf(float(x)) * mp.log(mp.mpf(float(x))) for x in row if x > 0)


def _case(tied, seed=5, n=200, k=12):
    rng = np.random.default_rng(seed)
    p0 = _dir(rng, n, k, 2.0)
    pp = _dir(rng, n, k, 0.5)
    if tied:  # every other row: a permutation of p0 (same multiset, equal H in exact arithmetic)
        pp[::2] = p0[::2, ::-1]
    pm = np.full((n, k), 1.0 / k) * 0.5 + 0.5 * p0  # flatter: H- > H0
    q0 = _dir(rng, n, k, 2.0)
    qp = _dir(rng, n, k, 0.5)
    if tied:  # every fourth row: a permutation of q0
        qp[::4] = q0[::4][:, np.r_[1:k, 0]]
    qm = 0.5 / k + 0.5 * q0
    kappa = np.full(n, 0.5)
    return pp, p0, pm, qp, q0, qm, kappa


def _ref_frac(pp, p0, pm, qp, q0, qm, kappa, tau):
    n = len(pp)
    H = [[_H(x[i]) for i in range(n)] for x in (pp, p0, pm, qp, q0, qm)]

    def uniq(r):
        return int((r == r.max()).sum()) == 1  # exact operands: argmax and ties are exact

    elig = [H[3][i] < H[4][i] < H[5][i] and uniq(qp[i]) and uniq(q0[i]) and uniq(qm[i])
            and qp[i].argmax() == q0[i].argmax() == qm[i].argmax() and kappa[i] > tau
            for i in range(n)]
    m = int(sum(elig))
    ent = sum(1 for i in range(n) if elig[i] and H[0][i] < H[1][i] < H[2][i])
    mode = sum(1 for i in range(n) if elig[i] and pm[i].argmax() == p0[i].argmax()
               == pp[i].argmax())
    return {"entropy_agreement": mp.mpf(ent) / m, "mode_retention": mp.mpf(mode) / m,
            "coverage": mp.mpf(m) / n}


def _run(tied):
    est, nb, iv, nt, cfg = (hb(x) for x in ("hwbm_estimands", "hwbm_numbound",
                                             "hwbm_intervention", "hwbm_numties", "hwbm_config"))
    pp, p0, pm, qp, q0, qm, kappa = _case(tied)
    feas = np.ones(len(pp), bool)
    mask = iv.eligibility(qp, q0, qm, kappa, feas)
    interv = {"p_plus": pp, "p_nat": p0, "p_minus": pm, "q_plus": qp, "q_minus": qm,
              "mask": mask, "p_pl_plus": pp[None], "p_pl_minus": pm[None],
              "elig_tie": nt.eligibility_ties(qp, q0, qm, kappa, feas)}
    frozen, trows = {"maps": {}, "D": None, "D_eta": None, "V": {}}, {
        "sets": {}, "c": np.zeros((len(pp), 2)), "targets": {}, "interv": interv}
    rows = est.row_arrays(frozen, trows)
    got = dict(zip(est.STAT_ORDER, est.theta_from_rows(rows, {}, None)))
    eps = dict(zip(est.STAT_ORDER, nb.theta_bound(rows, {}, None, nb.rows_err(frozen, trows))))
    ref = _ref_frac(pp, p0, pm, qp, q0, qm, kappa, cfg.TAU0)
    err = {s: float(abs(mp.mpf(float(got[s])) - ref[s])) for s in FR}
    for s in FR:
        print(f"R0299 {s}[tied={tied}]: err={err[s]:.3e} eps_run={eps[s]:.3e} theta={got[s]:.4f}")
    return err, eps, got, interv


def test_planted_near_ties_flip_and_are_covered():
    nb = hb("hwbm_numbound")
    err, eps, _got, interv = _run(True)
    assert max(err.values()) > 0  # the planted ties really flip float decisions
    for s in FR:
        assert err[s] <= eps[s], s
        assert eps[s] > nb.limit()  # tie rows / n is far above M/100: not executable
    assert interv["elig_tie"].sum() > 0


def test_no_ties_keep_eps_at_rounding_level():
    err, eps, got, interv = _run(False)
    assert interv["elig_tie"].sum() == 0
    for s in FR:
        assert err[s] <= eps[s], s  # only the final division rounds
        # rounding level only: SAFETY x (u|theta| + the gamma_n terms of the count sums)
        assert eps[s] <= 4 * (2 * 200 + 4) * 2.0**-53 * max(abs(got[s]), 1.0), s


def test_tie_primitives():
    nt, cfg = hb("hwbm_numties"), hb("hwbm_config")
    p = np.array([[0.5, 0.3, 0.2], [0.4, 0.4, 0.2], [0.6, 0.3, 0.1]])
    assert nt.mode_ties(p).tolist() == [False, True, False]
    assert nt.entropy_order_ties(p, p[:, ::-1], np.full((3, 3), 1 / 3)).tolist() == [True] * 3
    q = np.array([[0.5, 0.3, 0.2]] * 3)
    qm = np.array([[0.4, 0.33, 0.27]] * 3)
    t = nt.eligibility_ties(q * 0.9 + 0.1 / 3, q, qm, np.array([0.5, cfg.TAU0, 0.5]),
                            np.array([True, True, False]))
    assert t.tolist() == [False, True, False]  # kappa == TAU0 ties; infeasible rows never


def test_kappa_e_tie_rows_reach_theta_o_bound():
    nb, so = hb("hwbm_numbound"), hb("hwbm_stage_o")
    n = 100
    rows = {k: np.zeros(n) for k in so.O_NAMES[:-1]}
    rows["kappa_E"] = np.ones(n)
    tie = np.zeros(n)
    tie[:3] = 1.0
    rows["err:kappa_E"] = tie / nb.SAFETY
    b = nb.theta_o_bound({"w": (rows, np.zeros(n), np.ones(n, bool))}, "w")
    j = so.O_NAMES.index("kappa_E")
    assert abs(b[j] - 0.03) < 1e-12
