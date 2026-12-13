"""Author A (job 0271): decisions and outcome classifications (D13), per the contract section 13."""

from __future__ import annotations  # noqa: I001

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb

M = 0.01


def iv(est, lo, up):
    return {"estimate": est, "lower": lo, "upper": up}


def flag(res, name):
    """Flag may sit at top level or under res['flags']."""
    if name in res:
        return res[name]
    return res["flags"][name]


def test_form_preference():
    d = hb("hwbm_decide")
    assert d.form_preference({"dE": iv(-0.03, -0.05, -0.02)}, True, M) == "PRECISION_PREFERRED"
    assert d.form_preference({"dE": iv(0.03, 0.02, 0.05)}, True, M) == "MOMENT_PREFERRED"
    assert d.form_preference({"dE": iv(0.0, -0.005, 0.005)}, True, M) == "FORM_UNRESOLVED"
    assert d.form_preference({"dE": iv(-0.03, -0.05, -0.02)}, False, M) == "PARAMETERIZATION_UNRESOLVED"
    # strict boundaries: upper == -M is not preferred
    assert d.form_preference({"dE": iv(-0.02, -0.03, -M)}, True, M) == "FORM_UNRESOLVED"
    assert d.form_preference({"dE": iv(0.02, M, 0.03)}, True, M) == "FORM_UNRESOLVED"


def test_apply_precedence():
    d = hb("hwbm_decide")
    assert d.apply_precedence(["INCONCLUSIVE/SUPPORT", "FAIL_TECHNICAL/IDENTITY"]) == "FAIL_TECHNICAL/IDENTITY"
    one = ["INCONCLUSIVE/SUPPORT"]
    assert d.apply_precedence(one) == "INCONCLUSIVE/SUPPORT"
    assert d.apply_precedence(["INCONCLUSIVE/SUPPORT", "INCONCLUSIVE/SUPPORT"]) == "INCONCLUSIVE/SUPPORT"
    assert one == ["INCONCLUSIVE/SUPPORT"]
    a = ["INCONCLUSIVE/SUPPORT", "FAIL_TECHNICAL/IDENTITY", "FAIL_TECHNICAL/NUMERICAL"]
    assert d.apply_precedence(a) == d.apply_precedence(a[::-1])  # order-independent


def test_failure_scope():
    d = hb("hwbm_decide")
    assert d.failure_scope("S0", "m1", "lo") == {"all"}
    assert d.failure_scope("H1", "m1", "lo") == {"world:lo"}
    assert d.failure_scope("NOT_LEARNED", "m1", "lo") == {"model:m1"}
    assert d.failure_scope("O-4", "m1", "lo") == {"family:form"}


def _stats(**kw):
    base = {n: iv(0.0, -0.001, 0.001) for n in (
        "E1", "E_prec", "dE", "G_R", "G_RC", "G_RC_T2", "G_perp_R", "G_perp_pi", "G_c_pi", "I_C",
        "A_rad", "A_rad_minus_placebo", "entropy_agreement", "mode_retention", "coverage")}
    for g in range(1, 8):
        base[f"I_{g}"] = iv(0.0, -0.001, 0.001)
    base.update(kw)
    return base


# gates: scalar pass flags plus the precedence list; o_gates: the documented oracle_gates() shape
# (hwbm_decide.classify_model docstring; O-5 per harmonic, O-6 the licence tier).
GATES = {"outcomes": [], "CFID": True, "SUP": True}
OG = {"O-2": True, "O-3": True, "O-4": True, "O-5": {2: True, 3: True}, "O-6": "high-coverage"}


def test_classify_moment_compatible():
    d = hb("hwbm_decide")
    st = _stats(G_RC=iv(0.03, 0.02, 0.04), G_R=iv(0.03, 0.02, 0.04), E1=iv(0.05, 0.02, 0.08))
    res = d.classify_model(st, dict(GATES), dict(OG), {"M": M})
    assert flag(res, "moment_compatible") is True


def test_classify_angle_only_within_margin():
    d = hb("hwbm_decide")
    st = _stats(G_RC=iv(0.0, -0.002, 0.005), G_R=iv(0.0, -0.002, 0.005))
    res = d.classify_model(st, dict(GATES), dict(OG), {"M": M})
    assert flag(res, "angle_only_within_margin") is True
    assert flag(res, "moment_compatible") is False


def test_classify_confound_group():
    d = hb("hwbm_decide")
    st = _stats(G_RC=iv(0.0, -0.002, 0.008), I_3=iv(0.05, 0.03, 0.07))
    res = d.classify_model(st, dict(GATES), dict(OG), {"M": M})
    assert flag(res, "confound_associated_radius") is True
    assert list(res["groups"]) == [3]


def test_classify_positive_below_margin_is_not_positive_class():
    d = hb("hwbm_decide")
    st = _stats(G_RC=iv(0.01, 0.004, 0.03), G_R=iv(0.01, 0.004, 0.03))
    res = d.classify_model(st, dict(GATES), dict(OG), {"M": M})
    assert flag(res, "moment_compatible") is False
    assert flag(res, "radial_belief_information") is False


def test_classify_precedence_suppresses_scientific_vector():
    d = hb("hwbm_decide")
    st = _stats(G_RC=iv(0.03, 0.02, 0.04), G_R=iv(0.03, 0.02, 0.04), E1=iv(0.05, 0.02, 0.08))
    bad = dict(GATES, CFID=False)
    res = d.classify_model(st, bad, dict(OG), {"M": M})
    assert flag(res, "moment_compatible") is False
    hard = dict(GATES, outcomes=["INCONCLUSIVE/SUPPORT", "FAIL_TECHNICAL/IDENTITY"])
    res = d.classify_model(st, hard, dict(OG), {"M": M})
    assert res["gate_outcome"] == "FAIL_TECHNICAL/IDENTITY"
    assert not any(res["flags"].values()) and res["groups"] == []


def test_classify_deterministic_no_mutation():
    d = hb("hwbm_decide")
    import copy

    st = _stats(G_RC=iv(0.03, 0.02, 0.04), G_R=iv(0.03, 0.02, 0.04), E1=iv(0.05, 0.02, 0.08))
    s0, g0, o0 = copy.deepcopy(st), copy.deepcopy(GATES), copy.deepcopy(OG)
    a = d.classify_model(st, GATES, OG, {"M": M})
    b = d.classify_model(st, GATES, OG, {"M": M})
    assert a == b and st == s0 and GATES == g0 and OG == o0


def test_world_claim():
    d = hb("hwbm_decide")
    r = d.world_claim([{"k": "A"}, {"k": "A"}, {"k": "A"}], "k")
    assert "MAJORITY" not in str(r) and "CLAIM" in str(r).upper()
    r = d.world_claim([{"k": "A"}, {"k": "A"}, "FAILED"], "k")
    assert "MAJORITY_IN_WORLD" in str(r)
    r = d.world_claim([{"k": "A"}, {"k": "B"}, {"k": "A"}], "k")
    assert "MAJORITY_IN_WORLD" in str(r)
    r = d.world_claim([{"k": "A"}, {"k": "B"}, {"k": "C"}], "k")
    assert "MAJORITY" not in str(r)


def test_cross_world():
    d = hb("hwbm_decide")
    # inputs are world_claim() outputs (contract section 13)
    c = d.world_claim([{"k": "A"}] * 3, "k")
    none = d.world_claim([{"k": "A"}, {"k": "B"}, {"k": "C"}], "k")
    r = d.cross_world({"w*": c, "lo": c, "mid": c}, "k")
    assert r["status"] == "ALL_THREE_WORLDS"
    r = d.cross_world({"w*": c, "lo": c, "mid": none}, "k")  # annotation only
    assert r["status"] == "WSTAR_AND_ONE"
    assert "universal" not in str(r).lower()
    r = d.cross_world({"w*": none, "lo": c, "mid": c}, "k")
    assert r["status"] == "NONE"


def test_causal_sentence():
    d = hb("hwbm_decide")
    hi = d.causal_sentence(0.85, 0.9)
    lo = d.causal_sentence(0.50, 0.6)
    assert "high-coverage conditional causal licence" in hi
    assert "low-coverage conditional causal licence" in lo
    assert d.causal_sentence(0.10, 0.2) is None
    for s in (hi, lo):
        assert "This estimate applies only to histories satisfying the registered oracle eligibility conditions" in s
        assert "No effect is established on excluded histories." in s
    assert "low-coverage" in d.causal_sentence(0.20, 0.3)
    assert "high-coverage" in d.causal_sentence(0.80, 0.9)
    assert d.causal_sentence(0.199999, 0.5) is None


def test_oracle_gates():
    d = hb("hwbm_decide")
    names = ("Omega_2", "Omega_3", "S_1", "S_2", "S_3")
    ok = {n: iv(0.05, 0.03, 0.07) for n in names}
    out = d.oracle_gates(ok, {"M": M})
    assert out["O-2"] is True or out["O-2"] == "PASS" or out.get("O-2") not in (False, None)
    bad = dict(ok, Omega_2=iv(0.02, 0.015, 0.03))
    out2 = d.oracle_gates(bad, {"M": M})
    assert out2["O-2"] in (False, "FAIL")
    edge = dict(ok, Omega_2=iv(0.03, 0.02, 0.04))  # lower must be strictly > 2M
    assert d.oracle_gates(edge, {"M": M})["O-2"] in (False, "FAIL")
