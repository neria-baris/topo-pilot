"""HWBM near-tie bound of the fraction statistics (ruling 5 of jobs/0296/review.md, job 0299).

A fraction statistic counts rows that pass a comparison (entropy order, unique common mode,
eligibility). Rounding can flip a comparison only on a row whose comparison margin is <= that
row's a-posteriori error bound (a "tie row"). So eps_run = (number of tie rows) / n + u|theta|,
n the rows the fraction is taken over. The functions return boolean tie rows; hwbm_numbound turns
them into per-row errors (1 on a tie row) of the fraction rows.
"""

from __future__ import annotations  # noqa: I001

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import numpy as np

U = 2.0**-53


def _gamma(n: int) -> float:
    return n * U / (1.0 - n * U)


def entropy_and_err(p) -> tuple:
    """H = -sum p log p (hws_oracle.entropy_rows; p taken as exact operands) and its bound
    gamma_{K+3} sum |p log p| (log, product and the K-term sum; zero entries are exact)."""
    p = np.nan_to_num(np.asarray(p, dtype=np.float64))
    t = np.zeros_like(p)
    pos = p > 0
    t[pos] = -p[pos] * np.log(p[pos])
    return t.sum(axis=1), _gamma(p.shape[1] + 3) * np.abs(t).sum(axis=1)


def entropy_order_ties(p_plus, p_nat, p_minus) -> np.ndarray:
    """Rows where H+ < H0 < H- can flip: a margin <= the sum of the two entropies' bounds."""
    (hp, ep), (h0, e0), (hm, em) = (entropy_and_err(x) for x in (p_plus, p_nat, p_minus))
    return (np.abs(h0 - hp) <= ep + e0) | (np.abs(hm - h0) <= e0 + em)


def mode_ties(*ps, dp=0.0) -> np.ndarray:
    """Rows where an argmax can flip: top1 - top2 <= 2 dp (dp the entries' error; with exact
    operands only an exact tie counts)."""
    out = None
    for p in ps:
        s = -np.sort(-np.nan_to_num(np.asarray(p, dtype=np.float64)), axis=1)
        t = (s[:, 0] - s[:, 1]) <= 2.0 * np.max(np.broadcast_to(dp, np.shape(p)), axis=1)
        out = t if out is None else out | t
    return out


def eligibility_ties(q_plus, q_nat, q_minus, kappa, feasible) -> np.ndarray:
    """Rows where hwbm_intervention.eligibility (hence coverage, kappa_E) can flip: entropy
    order, unique modes, kappa > TAU0 (kappa an exact operand: only kappa == TAU0); infeasible
    rows are excluded exactly (the I-projection's convergence flag is not a rounding decision)."""
    tie = entropy_order_ties(q_plus, q_nat, q_minus) | mode_ties(q_plus, q_nat, q_minus)
    return np.asarray(feasible, dtype=bool) & (tie | (np.asarray(kappa) == cfg.TAU0))


def fraction_row_errs(iv: dict, safety: float) -> dict:
    """Per-row errors of the fraction rows of hwbm_estimands.row_arrays: 1 on a tie row, divided
    by `safety` so that theta_bound (which multiplies by it) yields exactly count/n."""
    m = np.asarray(iv["mask"], dtype=bool)
    el = np.asarray(iv.get("elig_tie", np.zeros(len(m), bool)), dtype=bool)
    ent = entropy_order_ties(iv["p_plus"], iv["p_nat"], iv["p_minus"])
    mode = mode_ties(iv["p_plus"], iv["p_nat"], iv["p_minus"])
    f = lambda x: x.astype(np.float64) / safety  # noqa: E731
    return {"entropy_agreement.num": f((ent & m) | el), "mode_retention.num": f((mode & m) | el),
            "entropy_agreement.den": f(el), "mode_retention.den": f(el), "coverage": f(el)}
