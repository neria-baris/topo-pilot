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
    missing = [d for d in DOSE_ARMS if d not in arms]
    if missing:
        raise ValueError(f"support_gate needs the dose arms {DOSE_ARMS}; missing {missing}")
    if not np.asarray(mask, dtype=bool).any():  # job 0309 F-2: no eligible row, no fraction
        return {"F_D": 0.0, "cap": float(cfg.SUP_FLOOR), "cap_exact": str(cfg.SUP_FLOOR),
                "arms": {}, "dose_ok": False, "placebo_unsupported": [],
                "status": "INCONCLUSIVE/ORACLE_INELIGIBLE", "reason": "empty eligible mask"}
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
    return {"F_D": f_d, "cap": float(cap), "cap_exact": str(cap), "arms": out,
            "dose_ok": dose_ok, "placebo_unsupported": unsupported,
            "status": "PASS" if dose_ok else SUPPORT}


def intervention_rows(a, carrier, c, w32, ref, kappa, frames, logits_fn, head, fit) -> dict:
    """Arms, patched-versus-closed-form agreement, the eligible mask, the p arrays for the
    estimands and the support gate. logits_fn(rep) -> patched logits at (resid_post_3, 32);
    head = {"WU","gamma","beta","eps"}; ref = oracle_reference output; frames = placebo frames."""
    import hwbm_intervention as iv
    import hwbm_ln as ln
    import hwbm_numties as nt
    import hwbm_placebo as pl

    d, B1, a0 = cfg.DOSE, carrier.B1, carrier.a0
    ap, am = iv.dose_states(a, a0, B1, c, d)
    soft = lambda rep: ln.softmax(logits_fn(rep))  # noqa: E731
    lg, disc = {}, []  # job 0302: the per-row discrepancy x SAFETY is the logit operand error
    for k, rep in (("plus", ap), ("nat", a), ("minus", am)):
        lg[k] = logits_fn(rep)
        cf = ln.closed_form_logits(rep, head["WU"], head["gamma"], head["beta"], head["eps"])
        if ln.relative_agreement(lg[k], cf) > 1e-9:
            raise C1GateFailure("FAIL_TECHNICAL/NUMERICAL", "patched/closed-form differ")
        disc.append(nt.SAFETY * np.max(np.abs(lg[k] - cf), axis=1))
    mask = iv.eligibility(ref["q_plus"], ref["q_nat"], ref["q_minus"], kappa, ref["feasible"])
    arms, ppl, pmi, fb = {"a_plus": ap, "a_minus": am}, [], [], []
    for p, Q in enumerate(frames, 1):
        pa = pl.placebo_arms(a, a0, B1, c, Q, d)
        arms[f"pl{p}_plus"], arms[f"pl{p}_minus"] = pa["plus"], pa["minus"]
        ppl.append(soft(pa["plus"])), pmi.append(soft(pa["minus"])), fb.append(pa["fallback"][mask])
    for tag, rep in zip(("plus", "minus"), iv.phase_arm(a, a0, B1, c, d)):
        arms[f"phase_{tag}"] = rep
    rate = pl.fallback_rate(np.array(fb)) if mask.any() else 0.0
    gate = support_gate(fit, w32, a, arms, mask)
    interv = {"p_plus": ln.softmax(lg["plus"]), "p_nat": ln.softmax(lg["nat"]),
              "p_minus": ln.softmax(lg["minus"]), "dlogit": np.array(disc), "q_plus": ref["q_plus"],
              "q_minus": ref["q_minus"], "mask": mask, "p_pl_plus": np.array(ppl),
              "p_pl_minus": np.array(pmi), "elig_amb": nt.eligibility_band(
                  ref["q_plus"], ref["q_nat"], ref["q_minus"], kappa, ref["feasible"])[1]}
    a_p = iv.placebo_effects(interv["p_pl_plus"], interv["p_pl_minus"],
                             np.nan_to_num(ref["q_plus"] - ref["q_minus"]), mask)
    return {"interv": interv, "support": gate, "fallback_rate": rate,
            "max_placebo": float(np.nanmax(a_p)) if mask.any() else float("nan"),
            "degenerate": pl.placebo_degenerate(rate)}


def e1_support(a, carrier, c, w32, ref, kappa, frames, fit) -> dict:
    """E1 SUP gate on VAL: the same arms and per-arm cap as `intervention_rows`, built from
    states only (no patched forward pass, so no intervention logits are formed in E1)."""
    import hwbm_intervention as iv
    import hwbm_placebo as pl

    d, B1, a0 = cfg.DOSE, carrier.B1, carrier.a0
    ap, am = iv.dose_states(a, a0, B1, c, d)
    arms = {"a_plus": ap, "a_minus": am}
    for p, Q in enumerate(frames, 1):
        pa = pl.placebo_arms(a, a0, B1, c, Q, d)
        arms[f"pl{p}_plus"], arms[f"pl{p}_minus"] = pa["plus"], pa["minus"]
    for tag, rep in zip(("plus", "minus"), iv.phase_arm(a, a0, B1, c, d)):
        arms[f"phase_{tag}"] = rep
    mask = iv.eligibility(ref["q_plus"], ref["q_nat"], ref["q_minus"], kappa, ref["feasible"])
    return support_gate(fit, w32, a, arms, mask)
