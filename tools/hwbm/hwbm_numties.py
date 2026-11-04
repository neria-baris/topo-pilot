"""HWBM certified tie band of the discrete comparisons (ruling R-0299-1, job 0300).

Let m^ be the computed margin of a comparison and b its row bound (|m^ - m| <= b), b including
the operands' own bounds (softmax rounding for p, the predictive sum and the I-projection table
floor for q). The band:
  * |m^| <= 2b is decided as exact equality: a strict inequality is false; for argmax, the tied
    set is every value within 2b of the maximum, resolved to the lowest index (numpy's rule), on
    every arm alike; a "unique mode" needs a tied set of size 1;
  * a row is ambiguous only if |m^| lies in (b, 3b]; only ambiguous rows enter eps_run
    (+ ambiguous / n). With exact operands (b = 0) nothing is ambiguous: exact ties count 0.
"""

from __future__ import annotations  # noqa: I001

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import numpy as np
from hwbm_numblocks import gamma, softmax_bound

Q_TABLE_FLOOR = 1e-13  # I-projection operand error where no block exists (NUM-CERT EPS_FLOOR)
FRACTIONS = ("entropy_agreement", "mode_retention", "coverage", "kappa_E")


def p_err(p) -> np.ndarray:
    """Softmax rounding bound of p from p itself (z - z_max = log(p / p_max))."""
    p = np.nan_to_num(np.asarray(p, dtype=np.float64))
    with np.errstate(divide="ignore"):
        z = np.where(p > 0, np.log(np.where(p > 0, p, 1.0)), -745.0)
    return np.where(p > 0, softmax_bound(z), 0.0)


def q_err(q) -> np.ndarray:
    """q = b T E (non-negative sums: gamma_{2*144+2} q) plus the I-projection table floor."""
    q = np.abs(np.nan_to_num(np.asarray(q, dtype=np.float64)))
    return (gamma(2 * cfg.N_STATES + 2) + Q_TABLE_FLOOR) * q


def entropy_and_err(p, dp=0.0) -> tuple:
    """H = -sum p log p and its bound: gamma_{K+3} sum|p log p| + sum dp |log p + 1|."""
    p = np.nan_to_num(np.asarray(p, dtype=np.float64))
    lg = np.zeros_like(p)
    pos = p > 0
    lg[pos] = np.log(p[pos])
    t = -p * lg
    dp = np.broadcast_to(np.asarray(dp, dtype=np.float64), p.shape)
    return t.sum(axis=1), gamma(p.shape[1] + 3) * np.abs(t).sum(axis=1) + np.sum(
        dp * np.abs(lg + 1.0) * pos, axis=1)


def gt_band(mhat, b) -> tuple:
    """(decision of m > 0, ambiguous) under the band."""
    mhat, b = np.asarray(mhat), np.asarray(b)
    return mhat > 2 * b, (np.abs(mhat) > b) & (np.abs(mhat) <= 3 * b)


def argmax_band(p, dp=0.0) -> tuple:
    """(index: lowest within 2b of the max, unique: tied set of size 1, ambiguous) per row;
    b = 2 max_k dp_k (bound of a difference of two entries)."""
    p = np.nan_to_num(np.asarray(p, dtype=np.float64))
    b = 2.0 * np.max(np.broadcast_to(np.asarray(dp, dtype=np.float64), p.shape), axis=1)
    gap = p.max(axis=1, keepdims=True) - p
    tied = gap <= 2 * b[:, None]
    amb = ((gap > b[:, None]) & (gap <= 3 * b[:, None])).any(axis=1)
    return tied.argmax(axis=1), tied.sum(axis=1) == 1, amb


def entropy_order(p_plus, p_nat, p_minus, dps=(0.0, 0.0, 0.0)) -> tuple:
    """(H+ < H0 < H-, ambiguous) under the band."""
    (hp, ep), (h0, e0), (hm, em) = (entropy_and_err(x, d) for x, d in
                                    zip((p_plus, p_nat, p_minus), dps))
    (d1, a1), (d2, a2) = gt_band(h0 - hp, ep + e0), gt_band(hm - h0, e0 + em)
    return d1 & d2, a1 | a2


def mode_agree(p_plus, p_nat, p_minus, dps=(0.0, 0.0, 0.0), unique=False) -> tuple:
    """(common banded argmax on the three arms [and unique on each], ambiguous)."""
    r = [argmax_band(x, d) for x, d in zip((p_plus, p_nat, p_minus), dps)]
    ok = (r[0][0] == r[1][0]) & (r[1][0] == r[2][0])
    if unique:
        ok = ok & r[0][1] & r[1][1] & r[2][1]
    return ok, r[0][2] | r[1][2] | r[2][2]


def eligibility_band(q_plus, q_nat, q_minus, kappa, feasible) -> tuple:
    """(eligible mask, ambiguous rows) of hwbm_intervention.eligibility; kappa is an exact
    operand (kappa > TAU0 plain); infeasible rows are never eligible nor ambiguous."""
    qs = [np.nan_to_num(np.asarray(q, dtype=np.float64)) for q in (q_plus, q_nat, q_minus)]
    dqs = [q_err(q) for q in qs]
    ent, a1 = entropy_order(*qs, dps=dqs)
    mode, a2 = mode_agree(*qs, dps=dqs, unique=True)
    f = np.asarray(feasible, dtype=bool)
    return f & ent & mode & (np.asarray(kappa) > cfg.TAU0), f & (a1 | a2)


def p_decisions(p_plus, p_nat, p_minus) -> tuple:
    """(entropy order, its ambiguity, mode retention, its ambiguity) of the model p arrays with
    their softmax bounds."""
    ps = [np.nan_to_num(np.asarray(p, dtype=np.float64)) for p in (p_plus, p_nat, p_minus)]
    dps = [p_err(p) for p in ps]
    return (*entropy_order(*ps, dps=dps), *mode_agree(*ps, dps=dps))


def fraction_row_errs(iv: dict, safety: float) -> dict:
    """Per-row errors of the fraction rows of hwbm_estimands.row_arrays: 1 on an ambiguous row,
    divided by `safety` so that theta_bound (which multiplies by it) yields ambiguous/n;
    "elig_amb" (ambiguous eligibility rows) also feeds the A_rad propagation (R-0299-1 d)."""
    m = np.asarray(iv["mask"], dtype=bool)
    el = np.asarray(iv.get("elig_amb", np.zeros(len(m), bool)), dtype=bool)
    _e, ent, _m, mode = p_decisions(iv["p_plus"], iv["p_nat"], iv["p_minus"])
    f = lambda x: x.astype(np.float64) / safety  # noqa: E731
    return {"entropy_agreement.num": f((ent & m) | el), "mode_retention.num": f((mode & m) | el),
            "entropy_agreement.den": f(el), "mode_retention.den": f(el), "coverage": f(el),
            "elig_amb": el.astype(np.float64)}


def a_rad_elig_terms(rows: dict, sel, theta_a: float, theta_pl: float) -> tuple:
    """Max |row term| of A_rad and of A_rad - mean A_p over the rows (for one flipped
    eligibility row): (|num_i| + |theta| den_i) and the same with the placebo rows."""
    num, den = np.abs(sel(rows["A_rad.num"])), np.abs(sel(rows["A_rad.den"]))
    t_a = float(np.max(num + abs(theta_a) * den, initial=0.0))
    if "A_pl.num" not in rows:
        return t_a, t_a
    pl = np.abs(sel(rows["A_pl.num"])).mean(axis=0)
    return t_a, float(np.max(num + pl + (abs(theta_a) + abs(theta_pl)) * den, initial=0.0))


def limit_for(name: str) -> float:
    """Fraction statistics: M (up to 1 % ambiguous rows); every other statistic: M/100."""
    m = float(cfg.M_MARGIN)
    return m if name.split(":")[-1] in FRACTIONS else m / 100.0

