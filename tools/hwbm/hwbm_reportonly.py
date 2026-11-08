"""HWBM report-only statistics per model at the endpoint (design amendment 1 A1; design D 6).

G_{R|C, no norms} (group 6 removed from C), G_{R|C, complement norm} (group 6 reduced to the
complement norm) and R2_norms (out-of-sample R^2 of r on the group-6 columns, OLS on CAL, scored
on TEST). None is in Theta, STAT_ORDER, c_alpha, P1, N* or any licence; each carries a marginal
bootstrap interval from the endpoint's own paired draws (the indices are shared by appending the
columns to the endpoint statistic function, so the primary draws are unchanged).
"""

from __future__ import annotations  # noqa: I001

import hwbm_config as cfg  # first: the sys.path convention  # noqa: F401

# isort: split
import hwbm_estimands as est
import hwbm_inference as inf
import hwbm_probes as prb
import numpy as np

NAMES = ("G_RC_no_norms", "G_RC_complement_norm", "R2_norms")
LABEL = "marginal, not simultaneous"
COMPLEMENT_COL = 2  # group 6 = (norm a, centred norm, complement norm, final-LN sigma)


def _group6(cx: dict, how: str) -> dict:
    """cx with group 6 removed ("none") or reduced to the complement-norm column ("comp")."""
    g6 = np.asarray(cx["tier1"][6], dtype=np.float64)
    keep = g6[:, :0] if how == "none" else g6[:, COMPLEMENT_COL:COMPLEMENT_COL + 1]
    return dict(cx, tier1={**cx["tier1"], 6: keep})


def _increment(cx_cal, cx_tst, kap_cal, kap_tst, plan, V, how) -> np.ndarray:
    """Per-row G_{R|C} increment (same plan, select_and_fit, row_loss, increment, clip as G_RC)
    with the predictor sets C and C_r rebuilt from the changed group 6."""
    sc, st = (prb.predictor_sets(_group6(c, how))[0] for c in (cx_cal, cx_tst))
    loss = []
    for name in ("C", "C_r"):
        m = prb.select_and_fit(sc[name], kap_cal, plan)
        loss.append(est.row_loss(kap_tst, prb.clip_unit(prb.predict(m, st[name]))))
    return est.increment(loss[0], loss[1], V)


def build(cx_cal: dict, cx_tst: dict, tc: dict, tt: dict, plan, V: dict) -> dict:
    """Per-row arrays of the three statistics (NaN rows when V[kappa] is below V_MIN)."""
    n = len(tt["kappa"])
    out = {}
    for name, how in (("G_RC_no_norms", "none"), ("G_RC_complement_norm", "comp")):
        ok = V["kappa"] >= est.V_MIN
        out[name] = _increment(cx_cal, cx_tst, tc["kappa"], tt["kappa"], plan, V["kappa"], how) \
            if ok else np.full(n, np.nan)
    Xc, Xt = (np.hstack((np.ones((len(c["tier1"][6]), 1)), np.asarray(c["tier1"][6], float)))
              for c in (cx_cal, cx_tst))
    beta = np.linalg.lstsq(Xc, np.asarray(tc["r"], float).ravel(), rcond=None)[0]
    r = np.asarray(tt["r"], float).ravel()
    out["R2.se"] = (r - Xt @ beta) ** 2
    out["R2.dev"] = (r - r.mean()) ** 2
    return out


def theta(rows: dict, idx) -> np.ndarray:
    """The three statistics on all rows (idx None) or a bootstrap draw."""
    sel = (lambda x: x) if idx is None else (lambda x: x[idx])
    den = float(np.sum(sel(rows["R2.dev"])))
    r2 = 1.0 - float(np.sum(sel(rows["R2.se"]))) / den if den > 0 else float("nan")
    return np.array([float(np.mean(sel(rows[NAMES[0]]))), float(np.mean(sel(rows[NAMES[1]]))),
                     r2], dtype=np.float64)


def finish(rows: dict, boot: np.ndarray) -> dict:
    """{name: {"value", "lower", "upper", "interval"}}; the interval is the marginal analogue of
    the endpoint construction (theta +- c se, c the 0.95 quantile of |T| of that one statistic)
    with no numerical bound added; never part of the simultaneous family."""
    hat = theta(rows, None)
    out = {}
    for j, name in enumerate(NAMES):
        bd = inf.simultaneous_bounds(hat[j:j + 1], boot[:, j:j + 1], np.zeros(1), alpha=0.05)
        out[name] = {"value": float(hat[j]), "lower": float(bd["lower"][0]),
                     "upper": float(bd["upper"][0]), "interval": LABEL}
    return out
