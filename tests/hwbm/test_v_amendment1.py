"""Job 0314: amendment 1 (A1 report-only statistics at the endpoint, A2 RADIUS_SIZE_NOT_SEPARABLE).
Real functions on planted rows and the dry environment; no stub of the pipeline."""

from __future__ import annotations  # noqa: I001

import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb
from test_q_e1_fixes import _chain

OK = {"O-2": True, "O-3": True, "O-4": True, "O-5": {2: True, 3: True}, "O-6": "high-coverage"}
M = {"M": 0.01}
LOW = {"estimate": 0.0, "lower": -0.1, "upper": 0.001}
BIG = {"estimate": 0.3, "lower": 0.2, "upper": 0.4}


def _stats(**over):
    est = hb("hwbm_estimands")
    s = {n: {"estimate": 0.0, "lower": -0.5, "upper": 0.001} for n in est.STAT_ORDER}
    s["E1"] = {"estimate": 0.0, "lower": -0.1, "upper": 0.05}
    s["G_R"], s["G_RC"] = BIG, LOW  # radius predicts certainty, not beyond the activation size
    s.update(over)
    return s


def _cls(stats, dis=(), o=OK, cfid=True):
    return hb("hwbm_decide").classify_model(
        stats, {"CFID": cfid, "SUP": True, "disabled": list(dis)}, o, M)


# ------------------------------------------------------------------------------------ A2 flag
def test_flag_and_summary_for_lower_gr_above_m_with_lower_grc_at_or_below_m():
    out = _cls(_stats())
    assert out["flags"]["radius_size_not_separable"]
    assert out["summary_class"] == "RADIUS_SIZE_NOT_SEPARABLE"
    borderline = _cls(_stats(G_RC={"estimate": 0.01, "lower": 0.01, "upper": 0.02}))
    assert borderline["flags"]["radius_size_not_separable"]  # lower == M is not > M


def test_not_set_when_lower_grc_exceeds_m_or_gr_is_small_or_cfid_fails():
    big_c = _cls(_stats(G_RC=BIG))
    assert not big_c["flags"]["radius_size_not_separable"]
    assert big_c["summary_class"] != "RADIUS_SIZE_NOT_SEPARABLE"
    small = {"estimate": 0.0, "lower": 0.005, "upper": 0.3}  # lower G_R <= M
    out = _cls(_stats(G_R=small))
    assert not out["flags"]["radius_size_not_separable"] and out["summary_class"] == "UNRESOLVED"
    assert not _cls(_stats(), cfid=False)["flags"]["radius_size_not_separable"]


def test_not_set_when_g_rc_is_unavailable():
    nan = {"estimate": float("nan"), "lower": float("nan"), "upper": float("nan")}
    assert not _cls(_stats(G_RC=nan))["flags"]["radius_size_not_separable"]


def test_disabled_representation_family_does_not_set_it():
    out = _cls(_stats(), ["representation"])
    assert not out["flags"]["radius_size_not_separable"]
    assert out["summary_class"] != "RADIUS_SIZE_NOT_SEPARABLE"


def test_group_6_alone_is_not_confounding_when_the_flag_holds():
    out = _cls(_stats(I_6={"estimate": 0.1, "lower": 0.05, "upper": 0.2}))
    assert out["flags"]["radius_size_not_separable"]
    assert not out["flags"]["confound_associated_radius"] and out["groups"] == []
    assert out["summary_class"] == "RADIUS_SIZE_NOT_SEPARABLE"


def test_group_6_with_another_group_keeps_the_confound_flag_with_the_other_group_only():
    hi = {"estimate": 0.1, "lower": 0.05, "upper": 0.2}
    out = _cls(_stats(I_6=hi, I_3=hi))
    assert out["flags"]["confound_associated_radius"] and out["groups"] == [3]
    assert out["summary_class"] == "RADIUS_SIZE_NOT_SEPARABLE"  # precedes CONFOUND_DRIVEN


def test_group_6_alone_is_still_named_when_the_flag_does_not_hold():
    small = {"estimate": 0.0, "lower": -0.1, "upper": 0.005}  # angle-only shape, no radius signal
    out = _cls(_stats(G_R=small, I_6={"estimate": 0.1, "lower": 0.05, "upper": 0.2}))
    assert not out["flags"]["radius_size_not_separable"]
    assert out["flags"]["confound_associated_radius"] and out["groups"] == [6]


def test_summary_precedence_few_harmonics_first_then_the_new_class():
    hi = {"estimate": 0.1, "lower": 0.05, "upper": 0.2}
    assert _cls(_stats(G_2_S=hi))["summary_class"] == "FEW_HARMONICS"
    assert _cls(_stats(G_2_S=hi))["flags"]["radius_size_not_separable"]


def test_export_claim_keys_carry_the_new_flag(tmp_path):
    dry, jobs = hb("hwbm_dry"), hb("hwbm_jobs")
    d = tmp_path / "stages" / "E2"
    d.mkdir(parents=True)
    for w in ("w*", "w1", "w2"):
        for k in range(3):
            fl = {"moment_compatible": False, "angle_only_within_margin": False,
                  "radial_concentration_response": False, "radius_size_not_separable": True}
            (d / f"outcome_{w.replace('*', 'S')}_{k}.json").write_text(
                json.dumps({"flags": fl}), "utf-8")
    jobs.run_stage(dry._ctx("0314-x", "EXPORT", tmp_path, n=dry.N["test"]), dry.dry_env(1))
    cross = json.loads((tmp_path / "stages" / "EXPORT" / "cross.json").read_text("utf-8"))
    c = cross["radius_size_not_separable"]
    assert c["cross"]["status"] == "ALL_THREE_WORLDS"
    assert all(v["status"] == "CLAIM" for v in c["worlds"].values())


# --------------------------------------------------------------------------- A1 on planted rows
def _rows(seed, n=400):
    known = hb("hwbm_known")
    rng = np.random.default_rng(seed)
    kc = known.make_ks("KS2", rng, n)
    g6 = {k: rng.normal(size=(n, 4)) for k in kc.rows}
    for k, d in kc.rows.items():
        d["tier1"] = {**d["tier1"], 6: g6[k]}
    return kc.rows["cal"], kc.rows["tst"]


def _run(cal, tst, **kw):
    return hb("hwbm_known").run_pipeline(cal, tst, np.random.default_rng(5), 40, **kw)


def _with_g6(rows, f):
    return dict(rows, tier1={**rows["tier1"], 6: f(rows["tier1"][6])})


@pytest.fixture(scope="module")
def planted():
    cal, tst = _rows(11)
    return cal, tst, _run(cal, tst), _run(cal, tst, report_only=True)


def test_report_only_leaves_theta_bootstrap_and_decisions_unchanged(planted):
    _, _, plain, ro = planted
    assert "report_only" not in plain
    for k in ("theta", "boot"):  # NaN (no intervention rows) compares equal
        np.testing.assert_array_equal(plain[k], ro[k])
    assert repr(plain["stats"]) == repr(ro["stats"])
    assert plain["classification"] == ro["classification"]
    est = hb("hwbm_estimands")
    assert len(est.STAT_ORDER) == 28 and not set(ro["report_only"]) & set(est.STAT_ORDER)


def test_report_only_records_have_three_marginal_intervals(planted):
    ro = planted[3]["report_only"]
    assert sorted(ro) == sorted(hb("hwbm_reportonly").NAMES)
    for r in ro.values():
        assert r["interval"] == "marginal, not simultaneous"
        assert np.isfinite([r["value"], r["lower"], r["upper"]]).all()
        assert r["lower"] <= r["value"] <= r["upper"]
    hb("hwbm_inference").check_unsealed_hwbm({"report_only": ro})  # no sealed key name


def test_the_two_increments_equal_the_primary_with_group_6_changed_by_hand(planted):
    cal, tst, _, ro = planted
    comp = _run(_with_g6(cal, lambda g: g[:, 2:3]), _with_g6(tst, lambda g: g[:, 2:3]))
    none = _run(_with_g6(cal, lambda g: g[:, :0]), _with_g6(tst, lambda g: g[:, :0]))
    assert ro["report_only"]["G_RC_complement_norm"]["value"] == pytest.approx(
        comp["stats"]["G_RC"]["estimate"], abs=1e-12)
    assert ro["report_only"]["G_RC_no_norms"]["value"] == pytest.approx(
        none["stats"]["G_RC"]["estimate"], abs=1e-12)


def test_r2_norms_is_ols_on_cal_scored_on_test():
    ro, rng = hb("hwbm_reportonly"), np.random.default_rng(3)
    n, w = 600, np.array([1.0, -2.0, 0.5, 3.0])
    g_c, g_t = rng.normal(size=(n, 4)), rng.normal(size=(n, 4))
    rc, rt = g_c @ w + 0.5 + 0.3 * rng.normal(size=n), g_t @ w + 0.5 + 0.3 * rng.normal(size=n)
    X = np.hstack((np.ones((n, 1)), g_c))
    beta = np.linalg.lstsq(X, rc, rcond=None)[0]
    want = 1 - np.sum((rt - np.hstack((np.ones((n, 1)), g_t)) @ beta) ** 2) / np.sum(
        (rt - rt.mean()) ** 2)
    rows = {"R2.se": (rt - np.hstack((np.ones((n, 1)), g_t)) @ beta) ** 2,
            "R2.dev": (rt - rt.mean()) ** 2, "G_RC_no_norms": np.zeros(n),
            "G_RC_complement_norm": np.zeros(n)}
    assert ro.theta(rows, None)[2] == pytest.approx(want, abs=1e-12) and want > 0.9
    # the build path itself: noise columns explain nothing out of sample
    plain, tst = _rows(21)[0], _rows(22)[1]
    pro = _run(plain, tst, report_only=True)["report_only"]["R2_norms"]["value"]
    assert pro < 0.1


def test_known_cases_unchanged_by_the_new_class():
    known = hb("hwbm_known")
    for case in ("KS1", "KS5", "KS8"):
        known.run_known_case(known.make_ks(case, np.random.default_rng(9), 1500))


# ------------------------------------------------------------------------- endpoint and E1 chain
@pytest.fixture(scope="module")
def chain(tmp_path_factory):
    store = tmp_path_factory.mktemp("hwbm-a1") / "s"
    _chain("0314-c", store)
    return store


def test_e2_outcomes_carry_report_only_and_e1_never_does(chain):
    outs = sorted((chain / "stages" / "E2").glob("outcome_*.json"))
    assert outs
    for f in outs:
        rec = json.loads(f.read_text("utf-8"))
        assert sorted(rec["report_only"]) == sorted(hb("hwbm_reportonly").NAMES)
    for p in (chain / "stages" / "E1").iterdir():
        if p.suffix in (".json", ".jsonl"):
            assert "report_only" not in p.read_text("utf-8"), p.name
    p1 = json.loads((chain / "stages" / "E1" / "p1.json").read_text("utf-8"))
    hb("hwbm_inference").check_unsealed_hwbm(p1)
    sealed = (chain / "SEALED_VALIDATION.json").read_text("utf-8")
    assert "report_only" not in sealed and "G_RC_no_norms" not in sealed
    assert not any("G_RC_no_norms" in k for k in p1["se_V"]) and "c_alpha_V" in p1

