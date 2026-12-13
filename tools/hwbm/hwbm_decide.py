"""HWBM decisions: form preference, the per-model outcome vector, precedence, failure scope, world
and cross-world claims, the causal sentence and the oracle gates (API_CONTRACT.md section 13;
design D sections 8.1, 9, 13). Pure classifiers over interval records; no I/O.

A model record `stats` maps a statistic name to {"estimate", "lower", "upper"}; a missing
statistic never supports a positive class (its bounds read as unresolved).
"""

from __future__ import annotations  # noqa: I001

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_estimands as est
import numpy as np

PRECISION, MOMENT = "PRECISION_PREFERRED", "MOMENT_PREFERRED"
UNRESOLVED_FORM, PARAM_UNRES = "FORM_UNRESOLVED", "PARAMETERIZATION_UNRESOLVED"
TIER_HIGH = "high-coverage conditional causal licence"
TIER_LOW = "low-coverage conditional causal licence"
_HARD = ("INVALID", "FAIL_TECHNICAL/")


def _bd(stats: dict, name: str, which: str) -> float:
    v = stats.get(name)
    return float("nan") if v is None or v.get(which) is None else float(v[which])


def _lo(stats, name, thr) -> bool:
    return _bd(stats, name, "lower") > thr


def _up(stats, name, thr) -> bool:
    return _bd(stats, name, "upper") <= thr


def form_preference(stats: dict, o4_ok: bool, M: float) -> str:
    if not o4_ok:
        return PARAM_UNRES
    if _bd(stats, "dE", "upper") < -M:
        return PRECISION
    if _bd(stats, "dE", "lower") > M:
        return MOMENT
    return UNRESOLVED_FORM


def apply_precedence(gate_outcomes: list) -> str | None:
    """The first outcome of the D 13 precedence list present in `gate_outcomes` (None if none)."""
    present = set(gate_outcomes)
    for o in cfg.PRECEDENCE:
        if o in present:
            return o
    return None


_ALL = {"S0", "PF", "DRY", "KC", "KC-R", "NUM-CERT-SHARED", "G0", "REG1", "O-0", "O-1", "O-8"}
_WORLD = {"H1", "H2", "H2F", "ORC", "T-PRE", "CF", "CR", "CFID"}


def failure_scope(failure: str, model, world) -> set:
    """Affected scope per the D 8.1 table: "all", "world:<tag>", "model:<id>", "family:<name>"."""
    f = str(failure)
    if f in _ALL:
        return {"all"}
    if f in _WORLD:
        return {f"world:{world}"}
    if f in ("NOT_LEARNED", "LRN", "SUP"):
        return {f"model:{model}"}
    if f in ("O-2", "O-3"):
        return {"family:representation", "family:confound", "family:intervention"}
    if f == "O-4":
        return {"family:form"}
    if f in ("O-5-2", "O-5-3"):
        return {f"family:harmonic{f[-1]}"}
    if f == "O-6":
        return {"family:intervention"}
    if f.startswith("P1:") or f.startswith("NUM-CERT:"):
        return {f"family:{f.split(':', 1)[1]}"}
    if f == "WATCHDOG":
        return {"attempt"}
    raise ValueError(f"unknown failure {failure!r}")


def _positive_below(stats: dict, M: float) -> list:
    out = []
    for n, s in est.ESTIMANDS.items():
        thr = {"A_rad": cfg.A_RAD_MIN, "A_rad_minus_placebo": cfg.A_SPEC_MIN}.get(
            n, M if s.kind == "increment" and n != "dE" else None)
        if thr is not None and _bd(stats, n, "lower") > 0 and not _bd(stats, n, "lower") > thr:
            out.append(n)
    return out


def positive_below_margin_sentence(name: str, upper_below: bool) -> str:
    tail = "its upper bound is below the practical margin" if upper_below \
        else "its practical size remains unresolved"
    s = f"The registered estimand {name} is positive; {tail}."
    if name in ("G_RC", "G_RC_T2"):
        s += (" The radius is positively associated with the oracle's certainty beyond the "
              "registered confounds; this does not say the length encodes certainty.")
    return s


def _response(stats: dict, g: dict) -> tuple:
    ok = (_lo(stats, "A_rad", cfg.A_RAD_MIN) and _lo(stats, "A_rad_minus_placebo", cfg.A_SPEC_MIN)
          and _bd(stats, "A_rad", "lower") > g.get("max_placebo", float("inf"))
          and _lo(stats, "entropy_agreement", cfg.ENT_MIN)
          and _lo(stats, "mode_retention", cfg.MODE_MIN) and g.get("SUP", False)
          and g.get("O-6") is not None)
    if ok:
        return True, []
    causes = []
    if not g.get("SUP", False) or g.get("O-6") is None or "A_rad" not in stats:
        causes.append("unavailable")
    if g.get("underpowered"):
        causes.append("underpowered")
    if _bd(stats, "A_rad", "upper") < 0:
        causes.append("reversed")
    elif not _lo(stats, "A_rad", cfg.A_RAD_MIN) and "unavailable" not in causes:
        causes.append("aligned-small")
    if _lo(stats, "A_rad", cfg.A_RAD_MIN) and not (
            _lo(stats, "A_rad_minus_placebo", cfg.A_SPEC_MIN)
            and _bd(stats, "A_rad", "lower") > g.get("max_placebo", float("inf"))):
        causes.append("placebo-unspecific")
    if "A_rad" in stats and not _lo(stats, "entropy_agreement", cfg.ENT_MIN):
        causes.append("entropy-inconsistent")
    if "A_rad" in stats and not _lo(stats, "mode_retention", cfg.MODE_MIN):
        causes.append("mode-unstable")
    return False, causes


FLAG_NAMES = ("moment_compatible", "precision_parameter_compatible", "radial_belief_information",
              "angle_only_within_margin", "confound_associated_radius", "few_harmonics",
              "first_moment_only_within_tested_family", "certainty_elsewhere", "carrier_unique",
              "complement_adds", "specific", "radial_concentration_response",
              "radius_size_not_separable")


def failed_record(world, model, cause) -> dict:
    """Outcome record of a model E1 never reached (job 0315 H-2): FAILED in world claims."""
    return {"failed": True, "cause": str(cause), "world": world, "model": model,
            "flags": dict.fromkeys(FLAG_NAMES, False)}


P1_FAILED = ("UNDERPOWERED", "INCONCLUSIVE/NUMERICAL")


def p1_disabled(n_f: dict) -> tuple:
    """(families, {family: cause}) a P1 ladder leaves report-only (design 7.3): UNDERPOWERED or
    INCONCLUSIVE/NUMERICAL. dE belongs to the representation family, so its form preference
    (`form`) goes with it. NOT_APPLICABLE and numeric rungs disable nothing."""
    dis, why = [], {}
    for fam, st in n_f.items():
        if st not in P1_FAILED:
            continue
        for d in ("representation", "form") if fam == "representation" else (fam,):
            dis.append(d)
            why[d] = st
    return dis, why


def _dis_cause(g: dict) -> str:
    why = (g.get("disabled_causes") or {}).get("intervention")
    return "underpowered" if why == "UNDERPOWERED" else "unavailable"


def classify_model(stats: dict, gates: dict, o_gates: dict, margins: dict) -> dict:
    """D 13 per-model vector. gates: {"outcomes": [..], "CFID", "SUP", "max_placebo",
    "underpowered", "disabled": {family names}}; o_gates: oracle_gates() output."""
    M = float(margins["M"])
    hard = apply_precedence(gates.get("outcomes", []))
    out = {"gate_outcome": hard}
    flags0 = dict.fromkeys(FLAG_NAMES, False)
    if hard is not None and hard.startswith(_HARD):
        return {**out, "form": PARAM_UNRES, "flags": flags0, "groups": [], "harmonics_where": None,
                "response_failure_causes": [], "positive_below_margin": [],
                "summary_class": hard}
    dis = set(gates.get("disabled", ()))
    cfid = bool(gates.get("CFID", False))
    o4 = bool(o_gates.get("O-4", False))  # the O-4 result only (design 13)
    # a failed P1 family leaves the form unresolved (design 13 FORM_UNRESOLVED), not O-4 failed
    form = UNRESOLVED_FORM if o4 and "form" in dis else form_preference(stats, o4, M)
    kap = "representation" not in dis
    lo_r = kap and _lo(stats, "G_R", M) and _lo(stats, "G_RC", M)
    f = dict(flags0)
    f["moment_compatible"] = bool(
        _up(stats, "E1", cfg.ADEQ) and cfid and lo_r and form != PRECISION)
    f["precision_parameter_compatible"] = bool(_up(stats, "E_prec", cfg.ADEQ) and form == PRECISION
                                               and cfid and lo_r)
    f["radial_belief_information"] = bool(kap and _lo(stats, "G_RC", M)
                                          and not _up(stats, "E1", cfg.ADEQ)
                                          and not _up(stats, "E_prec", cfg.ADEQ))
    f["angle_only_within_margin"] = bool(
        kap and cfid and _up(stats, "G_R", M) and _up(stats, "G_RC", M)
        and o_gates.get("O-2", False) and o_gates.get("O-3", False))
    groups = [g for g in range(1, 8) if _lo(stats, f"I_{g}", 2 * M)] \
        if "confound" not in dis else []
    # amendment 1 A2: the radius predicts certainty but not beyond the overall size
    f["radius_size_not_separable"] = bool(
        cfid and kap and _lo(stats, "G_R", M) and _bd(stats, "G_RC", "lower") <= M)  # NaN: unset
    if f["radius_size_not_separable"]:  # the norms contain the radius: group 6 alone is no evidence
        groups = [g for g in groups if g != 6]
    f["confound_associated_radius"] = bool(kap and groups and _up(stats, "G_RC", M))
    where, o5 = [], o_gates.get("O-5", {})
    for tag, label in (("S", "carrier"), ("N", "nearby"), ("perp", "complement")):
        for k in (2, 3):
            if o5.get(k, False) and f"harmonic{k}" not in dis and _lo(stats, f"G_{k}_{tag}", M):
                if label not in where:
                    where.append(label)
    f["few_harmonics"] = bool(where)
    f["first_moment_only_within_tested_family"] = bool(
        (f["moment_compatible"] or f["precision_parameter_compatible"])
        and not {"harmonic2", "harmonic3"} & dis  # an absence claim needs both families live
        and all(o5.get(k, False) and _up(stats, f"G_{k}_{t}", M) for k in (2, 3) for t in "SN"))
    nt_ok = "nontriviality" not in dis  # a failed P1 family is report-only, no licence (job 0309)
    f["certainty_elsewhere"] = nt_ok and _lo(stats, "G_perp_R", M)
    f["carrier_unique"] = nt_ok and _lo(stats, "G_c_pi", M)
    f["complement_adds"] = nt_ok and _lo(stats, "G_perp_pi", M)
    f["specific"] = kap and _lo(stats, "G_RC_T2", M)
    resp, causes = _response(stats, {**gates, "O-6": o_gates.get("O-6")}) \
        if "intervention" not in dis else (False, [_dis_cause(gates)])
    f["radial_concentration_response"] = bool(resp)
    if f["first_moment_only_within_tested_family"]:
        summ = "FIRST_MOMENT_ONLY"
    elif f["moment_compatible"]:
        summ = "MOMENT_COMPATIBLE"
    elif f["precision_parameter_compatible"]:
        summ = "PRECISION_PARAMETER_COMPATIBLE"
    elif f["few_harmonics"]:
        summ = "FEW_HARMONICS"
    elif f["radius_size_not_separable"]:
        summ = "RADIUS_SIZE_NOT_SEPARABLE"
    elif f["angle_only_within_margin"]:
        summ = "ANGLE_ONLY"
    elif f["confound_associated_radius"]:
        summ = "CONFOUND_DRIVEN"
    else:
        summ = "UNRESOLVED"
    return {**out, "form": form, "flags": f, "groups": groups,
            "harmonics_where": where[0] if where else None, "response_failure_causes": causes,
            "positive_below_margin": _positive_below(stats, M), "summary_class": summ}


# ----------------------------------------------------------------------- world and cross-world
def _entry(rec, key):
    if rec is None:
        return "FAILED"
    if isinstance(rec, dict):
        return "FAILED" if rec.get("failed") else rec.get(key)
    return rec


def world_claim(per_model: list, key: str) -> dict:
    """3/3 equal entries give CLAIM, 2/3 MAJORITY_IN_WORLD, otherwise NONE; a failed model
    (None or {"failed": True}) stays in the denominator."""
    entries = [_entry(r, key) for r in per_model]
    live = [e for e in entries if e != "FAILED"]
    best, cnt = None, 0
    for e in dict.fromkeys(live):
        c = live.count(e)
        if c > cnt:
            best, cnt = e, c
    none_like = best in (None, False, "NONE")
    n = len(entries)
    if n and cnt == n and not none_like:
        status = "CLAIM"
    elif cnt >= 2 and cnt * 3 >= n * 2 and not none_like:
        status = "MAJORITY_IN_WORLD"
    else:
        status = "NONE"
    return {"key": key, "status": status, "claim": best if status != "NONE" else None,
            "denominator": n, "failed": entries.count("FAILED")}


def cross_world(world_claims: dict, key: str) -> dict:
    """ALL_THREE_WORLDS needs a CLAIM with one value in all three worlds; w* plus one other is
    an annotation (WSTAR_AND_ONE); never 'universal'."""
    cl = {w: c for w, c in world_claims.items() if c.get("status") == "CLAIM"}
    vals = {repr(c.get("claim")) for c in cl.values()}
    if len(cl) == 3 and len(world_claims) == 3 and len(vals) == 1:
        status = "ALL_THREE_WORLDS"
    elif "w*" in cl and len(cl) >= 2:
        status = "WSTAR_AND_ONE"
    else:
        status = "NONE"
    return {"key": key, "status": status, "worlds": sorted(cl)}


def causal_sentence(coverage_lower: float, coverage_point: float) -> str | None:
    if coverage_lower >= cfg.COV_HIGH:
        tier = TIER_HIGH
    elif coverage_lower >= cfg.COV_LOW:
        tier = TIER_LOW
    else:
        return None
    return (f"{tier}. This estimate applies only to histories satisfying the registered oracle "
            f"eligibility conditions; eligible coverage was {coverage_point:.3f}. No effect is "
            f"established on excluded histories.")


def oracle_gates(o_stats: dict, margins: dict) -> dict:
    """O-2..O-6 from stage-O statistics: lower Omega_2, Omega_3 > 2M; S_1..S_3 > 2M; H_k > 2M and
    h_k (projected half-width) <= M; Delta > 1e-10 with the coverage tier from kappa_E."""
    M = float(margins["M"])
    lo = lambda n: _bd(o_stats, n, "lower")  # noqa: E731
    o5 = {k: bool(lo(f"H_{k}") > 2 * M and float(o_stats.get(f"h_{k}", np.inf)) <= M)
          for k in (2, 3)}
    cov = lo("kappa_E")
    tier = None
    if lo("Delta") > 1e-10:
        tier = "high-coverage" if cov >= cfg.COV_HIGH else "low-coverage" if cov >= cfg.COV_LOW \
            else None
    return {"O-2": bool(lo("Omega_2") > 2 * M), "O-3": bool(lo("Omega_3") > 2 * M),
            "O-4": bool(all(lo(f"S_{i}") > 2 * M for i in (1, 2, 3))), "O-5": o5, "O-6": tier,
            "licence_tier": tier}
