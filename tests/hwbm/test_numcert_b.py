"""Jobs 0295/0298, verifier B (1/3): the Theta scalars and the intervention functions against exact
Fraction / 60-digit references, compared with eps_used = max(table, eps_run) (ruling R-0294-1).
The table is the session fixture `numcert_table`; eps_run is hwbm_numbound on the same rows."""

from __future__ import annotations

from fractions import Fraction

import hwbm_estimands as est
import hwbm_intervention as iv
import hwbm_numbound as nb
import hws_oracle
import mpmath as mp
import numpy as np
import pytest
from numcert_common_b import judge, mpf, own, tmin

INTERV = ("A_rad", "A_rad_minus_placebo", "entropy_agreement", "mode_retention", "coverage")


def test_table_covers_all_scalars(numcert_table):
    import hwbm_stage_o as so

    assert set(numcert_table["eps"]) >= set(est.STAT_ORDER) | set(so.O_NAMES)


def _rows(rng, n, scale=1.0, tiny_gap=1e-3):
    r = {}
    for s in est.ESTIMANDS.values():
        if s.family == "intervention" or s.name == "dE":
            continue
        if s.kind == "normalised_loss":
            r[s.name] = scale * rng.random(n)
        else:
            lb = scale * (rng.random(n) + 5.0)
            r[f"{s.name}.base"] = lb
            r[f"{s.name}.full"] = lb - tiny_gap * scale * rng.random(n)  # cancellation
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


_CASES = {"plain": (1, 1.0, 1e-3, 1.0), "tinyV": (2, 3e-10, 1e-3, 3e-10),
          "subset": (3, 1.0, 1e-3, 1.0),
          # verifier B's open point (job 0295): V = 3e-10 with O(1) losses
          "tinyV_O1_losses": (4, 1.0, 1e-3, 3e-10)}
OUTCOMES: dict = {}


@pytest.mark.parametrize("case", list(_CASES))
def test_theta_scalars_exact_fraction(case, numcert_table):
    seed, scale, gap, v = _CASES[case]
    rng = np.random.default_rng(seed)
    rows = _rows(rng, 400, scale=scale, tiny_gap=gap)
    V = {s.target: v for s in est.ESTIMANDS.values() if s.target}
    idx = np.sort(rng.integers(0, 400, 400)) if case == "subset" else None
    got = est.theta_from_rows(rows, V, idx)
    run = nb.theta_bound(rows, V, idx)
    ref = _theta_ref(rows, V, idx)
    tab = numcert_table["eps"]
    out = {}
    for i, n in enumerate(est.STAT_ORDER):
        err = abs(got[i] - float(ref[n]))
        out[n] = judge(err, max(tab[n], run[i]), run[i], n)
    OUTCOMES[case] = out
    if case == "tinyV_O1_losses":  # asserted non-executable, not a silent pass
        assert nb.over_limit(dict(zip(est.STAT_ORDER, run, strict=True)))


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


def test_row_loss_and_increment(numcert_table):
    rng = np.random.default_rng(6)
    Y = rng.standard_normal((300, 2)) * 1e3
    F = Y + 1e-7 * rng.standard_normal((300, 2))  # near-cancelling differences
    got = est.row_loss(Y, F)
    ref = np.array([float(sum((mpf(Y[i, j]) - mpf(F[i, j])) ** 2 for j in range(2)))
                    for i in range(300)])
    own(np.max(np.abs(got - ref)), np.max(nb.row_loss_err(Y, F, np.zeros_like(F))), "row_loss")
    lb, lf, V = got, got * (1 - 1e-12), 3e-10
    gi = est.increment(lb, lf, V)
    ri = np.array([float((mpf(a) - mpf(b)) / mpf(V)) for a, b in zip(lb, lf, strict=True)])
    bound = nb.increment_err(lb, 0.0, lf, 0.0, V)
    err = np.abs(gi - ri)
    assert (err <= np.maximum(bound, tmin(numcert_table, "G_R"))).all()


@pytest.mark.parametrize("offset", [1e2, 1e6])
def test_variance_norm(offset):
    rng = np.random.default_rng(7)
    Y = offset + 1e-3 * rng.standard_normal((500, 2))  # large mean, tiny variance
    got = est.variance_norm(Y)
    tot = mp.mpf(0)
    for j in range(2):
        col = [mpf(v) for v in Y[:, j]]
        mu = sum(col) / len(col)
        tot += sum((c - mu) ** 2 for c in col) / len(col)
    own(abs(got - float(tot)), nb.variance_norm_err(Y), f"variance_norm offset {offset}")


# ------------------------------------------------------------------ intervention functions
def _dist(rng, n, k):
    p = rng.random((n, k)) ** 6
    return p / p.sum(axis=1, keepdims=True)


@pytest.mark.parametrize("gap", [1e-9, 1e-8, 1e-14])
def test_probability_differences_a_rad(gap, numcert_table):
    rng = np.random.default_rng(8)
    n, k = 200, 36
    qp = _dist(rng, n, k)
    qm = qp * (1 + gap * rng.standard_normal((n, k)))
    qm /= qm.sum(axis=1, keepdims=True)  # q+ - q- is a near-zero denominator
    pp = _dist(rng, n, k)
    pm = pp - 0.5 * (qp - qm) * (1 + 1e-3 * rng.standard_normal((n, k)))  # A_rad = O(1)
    mask = rng.random(n) < 0.8
    got = iv.a_rad(pp, pm, qp, qm, mask)
    num = den = mp.mpf(0)
    for i in np.flatnonzero(mask):
        for v in range(k):
            d = mpf(qp[i, v]) - mpf(qm[i, v])
            num += (mpf(pp[i, v]) - mpf(pm[i, v])) * d
            den += d * d
    err = abs(got - float(num / den))
    run = nb.a_rad_bound(pp, pm, qp, qm, mask)
    judge(err, max(numcert_table["eps"]["A_rad"], run), run, f"A_rad gap {gap}")
    # the difference itself (u|d| per entry) against its block
    d_err = np.abs(np.array([[float(mpf(qp[i, v]) - mpf(qm[i, v])) for v in range(k)]
                             for i in range(10)]) - (qp - qm)[:10])
    assert (d_err <= nb.prob_diff_err(qp, qm)[:10]).all()


def test_entropy_rows_vs_mp(numcert_table):
    rng = np.random.default_rng(9)
    p = _dist(rng, 100, 36)
    p[:, :5] = 0.0  # exact zeros
    p[:, 5] = 1e-300  # denormal-adjacent
    p /= p.sum(axis=1, keepdims=True)
    got = hws_oracle.entropy_rows(p)
    ref = [float(-sum(mpf(x) * mp.log(mpf(x)) for x in row if x > 0)) for row in p]
    err = np.max(np.abs(got - np.array(ref)))
    assert err <= tmin(numcert_table, "entropy_agreement", "mode_retention", "A_rad")
