"""Job 0309 tests: F-6 (LRN record), F-7 (VAL intervention rows in E1), F-8 (O-gate exclusions in
P1), F-9 (E2 enforces E1's ladder). Dry environment, real stage drivers, temp stores only."""

from __future__ import annotations  # noqa: I001

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate

ALL_OK = {"O-2": True, "O-3": True, "O-4": True, "O-5": {2: True, 3: True}, "O-6": "high-coverage"}


def _lines(store, stage="E1"):
    f = store / "stages" / stage / "gates.jsonl"
    return [json.loads(x) for x in f.read_text("utf-8").splitlines()]


def _p1(store):
    return json.loads((store / "stages" / "E1" / "p1.json").read_text("utf-8"))


@pytest.fixture(scope="module")
def e1_natural(tmp_path_factory):
    dry, jobs = hb("hwbm_dry"), hb("hwbm_jobs")
    store, env = tmp_path_factory.mktemp("hwbm-store") / "s", dry.dry_env(1)
    env["learning_values"] = lambda t, k: {"captured": 0.97}
    env["o_gates"] = lambda tag: ALL_OK
    rec = jobs.run_stage(dry._ctx("0309-t", "E1", store, n=dry.N["test"]), env)
    assert not rec.get("failed"), rec
    return store, _p1(store), rec


# ------------------------------------------------------------------------------- F-6, F-7
def test_lrn_pass_writes_a_gate_line_with_the_captured_value(e1_natural):
    store, _, rec = e1_natural
    lrn = [x for x in _lines(store) if x["gate"] == "LRN"]
    assert [(x["status"], x["model"], x["values"]) for x in lrn] == [
        ("PASS", 0, {"captured": 0.97}), ("PASS", 1, {"captured": 0.97})]
    assert rec["gates"].count("LRN") == 2


def test_e1_forms_the_val_intervention_rows_and_p1_is_free_of_estimates(e1_natural):
    store, p1, _ = e1_natural
    for s in hb("hwbm_estimands").FAMILIES["intervention"]:
        assert np.isfinite(p1["se_V"][f"w*:0:{s}"]), s  # the family is measured, not NaN
    assert p1["excluded"] == [] and p1["N_f"]["intervention"] != "NOT_APPLICABLE"
    assert "NaN" not in (store / "stages" / "E1" / "p1.json").read_text("utf-8")
    assert "means" not in p1 and (store / "SEALED_VALIDATION.json").is_file()


def test_policy_allows_the_intervention_logits_in_e1_and_e2_only():
    real = hb("hwbm_real")
    for stage in ("E1", "E2"):
        real.HwbmPolicy(stage).require("intervention")
    with raises_gate("FAIL_TECHNICAL"):
        real.HwbmPolicy("O").require("intervention")


def test_e1_skips_the_intervention_rows_on_an_empty_mask(tmp_path, monkeypatch):
    dry, jobs = hb("hwbm_dry"), hb("hwbm_jobs")
    env = dry.dry_env(1)
    env["logits"] = lambda *a: pytest.fail("no patched logits on an empty mask")
    ivm = hb("hwbm_intervention")
    monkeypatch.setattr(ivm, "eligibility", lambda qp, qn, qm, kappa, feas: np.zeros(len(kappa), bool))
    rec = jobs.run_stage(dry._ctx("0309-e", "E1", tmp_path / "s", n=dry.N["test"]), env)
    assert not rec.get("failed"), rec
    assert _p1(tmp_path / "s")["N_f"]["intervention"] == "UNDERPOWERED"  # NaN stays fail-safe


# ------------------------------------------------------------------------------------ F-8
def test_o_gates_exclude_statistics_per_world_and_the_empty_family_is_not_applicable(tmp_path):
    dry, jobs, est = hb("hwbm_dry"), hb("hwbm_jobs"), hb("hwbm_estimands")
    env = dry.dry_env(1)
    env["o_gates"] = lambda tag: {"O-2": True, "O-3": True, "O-4": False,
                                  "O-5": {2: False, 3: True}, "O-6": None}
    rec = jobs.run_stage(dry._ctx("0309-o", "E1", tmp_path / "s", n=dry.N["test"]), env)
    assert not rec.get("failed"), rec
    p1 = _p1(tmp_path / "s")
    want = {"dE", *est.FAMILIES["harmonic2"], *est.FAMILIES["intervention"]}
    assert set(p1["excluded"]) == {f"w*:{k}:{s}" for k in (0, 1) for s in want}
    assert p1["N_f"]["harmonic2"] == "NOT_APPLICABLE"
    assert p1["N_f"]["intervention"] == "NOT_APPLICABLE"
    assert p1["N_f"]["representation"] != "NOT_APPLICABLE"  # E1, E_prec, G_* remain
    assert "w*:0:A_rad" in p1["se_V"]  # still in Theta and reported


def test_o_excluded_rules():
    ex, est = hb("hwbm_estage").o_excluded, hb("hwbm_estimands")
    assert ex(ALL_OK) == []
    two = set(ex(dict(ALL_OK, **{"O-2": False})))
    assert two == {"G_R", "G_RC", "G_RC_T2", *est.FAMILIES["confound"],
                   *est.FAMILIES["intervention"]}
    assert set(ex(dict(ALL_OK, **{"O-3": False}))) == two
    assert ex(dict(ALL_OK, **{"O-4": False})) == ["dE"]
    assert set(ex(dict(ALL_OK, **{"O-5": {2: True, 3: False}}))) == set(est.FAMILIES["harmonic3"])
    assert set(ex(dict(ALL_OK, **{"O-6": None}))) == set(est.FAMILIES["intervention"])


def test_rung_rule_leaves_excluded_names_out_and_marks_empty_families():
    inf = hb("hwbm_inference")
    fams = {"a": ["w:0:E1", "w:1:E1"], "b": ["w:0:G_2_S"]}
    se = {n: 1e-4 for names in fams.values() for n in names}
    se["w:1:E1"] = float("nan")
    eps = {n: 0.0 for n in se}
    delta = {"w:0:E1": 0.05, "w:1:E1": 0.05, "w:0:G_2_S": 0.01}
    out = inf.rung_rule(fams, se, 2.0, eps, delta, 0.01, excluded={"w:0:G_2_S"})
    assert out["N_f"] == {"a": "UNDERPOWERED", "b": "NOT_APPLICABLE"}  # a NaN statistic stays unsafe
    out = inf.rung_rule(fams, se, 2.0, eps, delta, 0.01, excluded={"w:1:E1", "w:0:G_2_S"})
    assert out["N_f"] == {"a": 8192, "b": "NOT_APPLICABLE"} and out["N_star"] == 8192


# ------------------------------------------------------------------------------------ F-9
def test_p1_disabled_maps_failed_families_only():
    dec = hb("hwbm_decide")
    dis, why = dec.p1_disabled({"representation": "UNDERPOWERED", "confound": 8192,
                                "nontriviality": "INCONCLUSIVE/NUMERICAL",
                                "harmonic2": "NOT_APPLICABLE", "intervention": "UNDERPOWERED"})
    assert sorted(dis) == ["form", "intervention", "nontriviality", "representation"]
    assert why["intervention"] == "UNDERPOWERED" and why["nontriviality"] == "INCONCLUSIVE/NUMERICAL"


def test_classify_model_honours_a_disabled_nontriviality_family():
    dec, est = hb("hwbm_decide"), hb("hwbm_estimands")
    stats = {n: {"estimate": 0.5, "lower": 0.4, "upper": 0.6} for n in est.STAT_ORDER}
    base, m = {"CFID": True, "SUP": True}, {"M": 0.01}
    on = dec.classify_model(stats, base, ALL_OK, m)["flags"]
    assert on["certainty_elsewhere"] and on["carrier_unique"] and on["complement_adds"]
    off = dec.classify_model(stats, dict(base, disabled=["nontriviality"]), ALL_OK, m)["flags"]
    assert not (off["certainty_elsewhere"] or off["carrier_unique"] or off["complement_adds"])
    gone = dec.classify_model(stats, dict(base, disabled=["intervention"],
                                          disabled_causes={"intervention": "UNDERPOWERED"}),
                              ALL_OK, m)
    assert gone["response_failure_causes"] == ["underpowered"]
    assert not gone["flags"]["radial_concentration_response"]


def _chain(job, store, p1=None):
    dry, jobs, dec = hb("hwbm_dry"), hb("hwbm_jobs"), hb("hwbm_decide")
    env, seen = dry.dry_env(1), []
    if p1 is not None:
        env["p1"] = lambda: p1
    real = dec.classify_model
    dec.classify_model = lambda s, g, o, m: seen.append(g) or real(s, g, o, m)
    try:
        for stage in ("O", "E1", "REL", "E2"):
            env["o_gates"] = lambda tag: dry._o_gates_from(store)
            rec = jobs.run_stage(dry._ctx(job, stage, store, n=dry.N["test"]), env)
            assert not rec.get("failed"), rec
    finally:
        dec.classify_model = real
    return seen


def test_e2_reads_e1s_p1_through_the_record_and_passes_the_failed_families(tmp_path):
    seen = _chain("0309-n", tmp_path / "s")
    dis, why = hb("hwbm_decide").p1_disabled(_p1(tmp_path / "s")["N_f"])
    gates = [g for g in seen if "disabled_causes" in g]
    assert gates and all(g["disabled_causes"] == why for g in gates)
    assert all(set(dis) <= set(g["disabled"]) for g in gates)


def test_e2_endpoint_enforces_an_underpowered_family_with_its_cause(tmp_path):
    p1 = {"N_f": {"representation": 8192, "intervention": "UNDERPOWERED",
                  "nontriviality": "INCONCLUSIVE/NUMERICAL"}}
    seen = [g for g in _chain("0309-m", tmp_path / "s", p1) if "disabled_causes" in g]
    assert seen and all(set(g["disabled"]) >= {"intervention", "nontriviality"} for g in seen)
    out = [json.loads(f.read_text("utf-8"))
           for f in sorted((tmp_path / "s" / "stages" / "E2").glob("outcome_*.json"))]
    assert out and all(o["response_failure_causes"] == ["underpowered"] for o in out)
    assert all(not o["flags"]["radial_concentration_response"] for o in out)
    assert all(not (o["flags"]["carrier_unique"] or o["flags"]["complement_adds"]
                    or o["flags"]["certainty_elsewhere"]) for o in out)


def test_load_p1_checks_the_e1_record(tmp_path):
    inf = hb("hwbm_inference")
    d = tmp_path / "stages" / "E1_x"
    d.mkdir(parents=True)
    body = b'{"N_f": {}}'
    (d / "p1.json").write_bytes(body)
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        inf.load_p1(tmp_path, "x")  # no stage record
    (d / "STAGE_COMPLETE.json").write_text(json.dumps(
        {"outputs": {"p1.json": hashlib.sha256(body).hexdigest()}}), "utf-8")
    assert inf.load_p1(tmp_path, "x") == {"N_f": {}}
    (d / "p1.json").write_bytes(b'{"N_f": {"a": 1}}')
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        inf.load_p1(tmp_path, "x")


def test_val_interv_returns_none_when_the_recomputation_fails(monkeypatch):
    es, sup = hb("hwbm_estage"), hb("hwbm_support")
    gate_failure = hb("c1_records").C1GateFailure

    def boom(*a):
        raise gate_failure("INCONCLUSIVE/SUPPORT", "planted")

    monkeypatch.setattr(sup, "fit_support", boom)
    env = {"proc": lambda tag: {}}
    val = {"canon": np.zeros((3, 32), np.uint8)}
    assert es._val_interv(env, "w*", 0, "k", {"a": 0, "canon": val["canon"]}, val, None, {}, {}) \
        is None
