"""HWBM support screen: N2 references per arm, the exact-fraction cap and the per-arm gate
(API_CONTRACT.md section 10; design D section 6.4, RC-2).

References are fitted per model on CAL activations of the patched site (resid_post_3; the
secondary site fits its own on ln_final_out). Distances and q99 are the inherited N2 functions.
"""

from __future__ import annotations  # noqa: I001

from fractions import Fraction

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import c1_gates
import c2_code
import numpy as np
from c1_records import C1GateFailure

SUPPORT = "INCONCLUSIVE/SUPPORT"
DOSE_ARMS = ("a_plus", "a_minus")


def fit_support(a_cal_site: np.ndarray, w32_cal: np.ndarray) -> dict:
    fit = c2_code.n2_fit(a_cal_site, w32_cal)
    if fit["status"] != "PASS":
        raise C1GateFailure(SUPPORT, f"N2 reference fit: {fit['status']}")
    return fit


def arm_fraction(fit: dict, w32: np.ndarray, states: np.ndarray, mask: np.ndarray) -> float:
    m = np.asarray(mask, dtype=bool)
    w = np.asarray(w32)
    return c1_gates.frac_beyond(c2_code.dm(np.asarray(states)[m], w[m], fit), fit["q99"])


def _exact(x: float) -> Fraction:
    return Fraction(repr(float(x)))


def support_gate(fit: dict, w32: np.ndarray, nat: np.ndarray, arms: dict, mask: np.ndarray) -> dict:
    """F_D = natural fraction on E; cap = max(1/20, F_D + 1/50) in exact Fractions; per-arm
    F_arm <= cap. A failing dose arm (a_plus, a_minus) sets INCONCLUSIVE/SUPPORT; failing
    placebo or phase arms are only listed (no selection)."""
    f_d = arm_fraction(fit, w32, nat, mask)
    cap = max(cfg.SUP_FLOOR, _exact(f_d) + cfg.SUP_SLACK)
    out, dose_ok, unsupported = {}, True, []
    for name, states in arms.items():
        f = arm_fraction(fit, w32, states, mask)
        ok = bool(_exact(f) <= cap)
        out[name] = {"F": f, "ok": ok}
        if name in DOSE_ARMS:
            dose_ok = dose_ok and ok
        elif not ok:
            unsupported.append(name)
    missing = [d for d in DOSE_ARMS if d not in arms]
    if missing:
        raise ValueError(f"support_gate needs the dose arms {DOSE_ARMS}; missing {missing}")
    return {"F_D": f_d, "cap": float(cap), "cap_exact": str(cap), "arms": out,
            "dose_ok": dose_ok, "placebo_unsupported": unsupported,
            "status": "PASS" if dose_ok else SUPPORT}
