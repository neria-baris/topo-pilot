"""Job 0311 G-2, G-3, G-8: known cases of the classifier under disabled families."""

from __future__ import annotations  # noqa: I001

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb

OK = {"O-2": True, "O-3": True, "O-4": True, "O-5": {2: True, 3: True}, "O-6": "high-coverage"}
M = {"M": 0.01}


def _stats(**over):
    est = hb("hwbm_estimands")
    s = {n: {"estimate": 0.0, "lower": -0.5, "upper": 0.001} for n in est.STAT_ORDER}
    s["E1"] = {"estimate": 0.0, "lower": -0.1, "upper": 0.05}
    s["G_R"] = s["G_RC"] = {"estimate": 0.3, "lower": 0.2, "upper": 0.4}
    s.update(over)
    return s


def _cls(stats, dis=(), o=OK):
    return hb("hwbm_decide").classify_model(stats, {"CFID": True, "SUP": True,
                                                    "disabled": list(dis)}, o, M)


def test_first_moment_only_needs_both_harmonic_families_live():
    assert _cls(_stats())["flags"]["first_moment_only_within_tested_family"]
    for fam in ("harmonic2", "harmonic3"):
        out = _cls(_stats(), [fam])
        assert not out["flags"]["first_moment_only_within_tested_family"]
        assert out["flags"]["moment_compatible"] and out["summary_class"] == "MOMENT_COMPATIBLE"


def test_confound_associated_radius_does_not_rest_on_a_disabled_representation_family():
    low = {"estimate": 0.1, "lower": 0.05, "upper": 0.2}
    st = _stats(I_1=low, G_RC={"estimate": 0.0, "lower": -0.1, "upper": 0.001},
                G_R={"estimate": 0.0, "lower": -0.1, "upper": 0.001})
    assert _cls(st)["flags"]["confound_associated_radius"]
    assert not _cls(st, ["representation"])["flags"]["confound_associated_radius"]


def test_form_after_a_p1_failure_is_form_unresolved_and_o4_failure_keeps_its_label():
    dec = hb("hwbm_decide")
    st = _stats(dE={"estimate": 0.2, "lower": 0.1, "upper": 0.3})
    assert _cls(st)["form"] == dec.MOMENT
    assert _cls(st, ["form"])["form"] == dec.UNRESOLVED_FORM  # P1 failure, O-4 passed
    assert _cls(st, ["form"], dict(OK, **{"O-4": False}))["form"] == dec.PARAM_UNRES
    assert _cls(st, [], dict(OK, **{"O-4": False}))["form"] == dec.PARAM_UNRES
