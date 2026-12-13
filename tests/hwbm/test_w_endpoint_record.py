"""Job 0315: H-1 (the endpoint record keeps its numbers), H-2 (E2 honours E1's failures), H-3
(report-only failures cannot lose the endpoint), H-4 (e1_suffix), H-5 (e2_suffix). Dry data, real
stage drivers, temp stores only."""

from __future__ import annotations  # noqa: I001

import dataclasses
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate, seal_e2
from test_j_prelaunch import _fail_for, _two_world_env
from test_v_amendment1 import _rows, _run

KEYS = ("moment_compatible", "angle_only_within_margin", "radial_concentration_response",
        "radius_size_not_separable")


def _stage(dry, stage, store, env, **release):
    ctx = dry._ctx("0315-t", stage, store, n=dry.N["test"])
    ctx = dataclasses.replace(ctx, release={**ctx.release, **release})
    return hb("hwbm_jobs").run_stage(ctx, env)


@pytest.fixture(scope="module")
def chain(tmp_path_factory):
    """Two worlds, 'lo' dropped in E1 (H2 lineage), model 1 of w* NOT_LEARNED; E1 -> E2 -> export."""
    dry = hb("hwbm_dry")
    store = tmp_path_factory.mktemp("hwbm-w") / "s"
    env = _two_world_env({"H2": _fail_for("lo", "FAIL_TECHNICAL/LINEAGE")})
    env["learning"] = lambda t, k: "FAIL" if (t, k) == ("w*", 1) else "PASS"
    drawn, sample = [], env["sample"]
    env["sample"] = lambda tag, role, n, block: (drawn.append((tag, role)), sample(
        tag, role, n, block))[1]
    recs = {s: _stage(dry, s, store, env) for s in ("E1", "E2", "EXPORT")}
    return store, recs, drawn


def _out(store):
    d = store / "stages" / "E2"
    return {f.name: json.loads(f.read_text("utf-8")) for f in sorted(d.glob("outcome_*.json"))}


def test_e1_p1_lists_reached_and_not_reached_with_statuses_only(chain):
    store, recs, _ = chain
    assert not any(r.get("failed") for r in recs.values()), recs
    text = (store / "stages" / "E1" / "p1.json").read_text("utf-8")
    p1 = json.loads(text)
    assert p1["reached"] == ["w*:0"]
    assert p1["not_reached"] == {"lo:0": "FAIL_TECHNICAL/LINEAGE", "lo:1": "FAIL_TECHNICAL/LINEAGE",
                                 "w*:1": "INCONCLUSIVE/NOT_LEARNED"}
    assert "estimate" not in text and "means" not in p1


def test_e2_draws_no_test_rows_for_unreached_worlds_and_writes_failed_records(chain):
    store, _, drawn = chain
    assert ("lo", "test") not in drawn and ("w*", "test") in drawn
    outs = _out(store)
    assert sorted(outs) == ["outcome_lo_0.json", "outcome_lo_1.json", "outcome_wS_0.json",
                            "outcome_wS_1.json"]
    for name, cause in (("outcome_lo_0.json", "FAIL_TECHNICAL/LINEAGE"),
                        ("outcome_wS_1.json", "INCONCLUSIVE/NOT_LEARNED")):
        o = outs[name]
        assert o["failed"] and o["cause"] == cause and not any(o["flags"].values())
        assert "stats" not in o
    assert (outs["outcome_lo_1.json"]["world"], outs["outcome_lo_1.json"]["model"]) == ("lo", 1)


def test_the_real_outcome_keeps_its_numbers(chain):
    store, recs, _ = chain
    o = _out(store)["outcome_wS_0.json"]
    est = hb("hwbm_estimands")
    assert (o["world"], o["model"], o["n_test"]) == ("w*", 0, hb("hwbm_dry").N["test"])
    assert sorted(o["stats"]) == sorted(est.STAT_ORDER) and sorted(o["eps"]) == sorted(est.STAT_ORDER)
    assert set(o["stats"]["G_RC"]) == {"estimate", "lower", "upper"}
    assert np.isfinite(o["c_alpha"]) and isinstance(o["zero_se"], list)
    assert o["coverage"] == o["stats"]["coverage"]["estimate"]
    assert o["licence_tier"] == "high-coverage" and "report_only" in o
    assert "stats" not in recs["E2"] and "stats" not in json.dumps(
        json.loads((store / "stages" / "E2" / "STAGE_COMPLETE.json").read_text("utf-8")))


def test_failed_models_stay_in_the_denominator_and_block_claims(chain):
    store = chain[0]
    cross = json.loads((store / "stages" / "EXPORT" / "cross.json").read_text("utf-8"))
    for key in KEYS:
        w = cross[key]["worlds"]
        assert w["lo"]["failed"] == 2 and w["lo"]["status"] == "NONE"
        assert w["w*"]["failed"] == 1 and w["w*"]["denominator"] == 2
        assert w["w*"]["status"] != "CLAIM"
        assert cross[key]["cross"]["status"] == "NONE"


def test_a_failed_record_is_failed_in_a_3_of_3_world(tmp_path):
    dry = hb("hwbm_dry")
    d = tmp_path / "stages" / "E2"
    d.mkdir(parents=True)
    dec = hb("hwbm_decide")
    for k in range(3):
        rec = {"flags": dict.fromkeys(dec.FLAG_NAMES, True)} if k < 2 else dec.failed_record(
            "w*", k, "INCONCLUSIVE/NOT_LEARNED")
        (d / f"outcome_wS_{k}.json").write_text(json.dumps(rec), "utf-8")
    seal_e2(d)
    _stage(dry, "EXPORT", tmp_path, dry.dry_env(1))
    c = json.loads((tmp_path / "stages" / "EXPORT" / "cross.json").read_text("utf-8"))
    w = c["moment_compatible"]["worlds"]["w*"]
    assert w["status"] == "MAJORITY_IN_WORLD" and w["failed"] == 1


def test_guard_refuses_an_outcome_for_a_model_e1_did_not_reach():
    jobs, dry = hb("hwbm_jobs"), hb("hwbm_dry")
    ctx = dry._ctx("0315-g", "E2", Path("."), n=1)
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        jobs._e2_endpoint(ctx, {}, None, {}, [("w*", 1)], np.zeros(28), np.zeros(28), 1, [], (),
                          {"reached": ["w*:0"]})


def _nd_env():
    env = hb("hwbm_dry").dry_env(1)
    env["gates"] = {"H2F": lambda *a, **k: {}, "T-PRE": lambda *a, **k: {}}
    return env


def test_e2_outside_dry_needs_e1_suffix_and_reached(tmp_path):
    jobs, dry = hb("hwbm_jobs"), hb("hwbm_dry")
    log = SimpleNamespace(add=lambda *a, **k: None)
    base = dry._ctx("0315-n", "E2", tmp_path, n=dry.N["test"])
    nd = dataclasses.replace(base, dry=False)  # release has no e1_suffix
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        jobs.stage_E2(nd, _nd_env(), log)
    nd = dataclasses.replace(nd, release={**nd.release, "e1_suffix": 3})
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        jobs.stage_E2(nd, _nd_env(), log)
    env = _nd_env()
    env["p1"] = lambda: {"N_f": {}, "N_star": dry.N["test"]}  # no 'reached'
    nd = dataclasses.replace(nd, release={**nd.release, "e1_suffix": ""})
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        jobs.stage_E2(nd, env, log)


# ------------------------------------------------------------------------------------ H-3
@pytest.mark.parametrize("where", ["build", "theta", "finish"])
def test_report_only_failure_cannot_lose_the_endpoint(monkeypatch, where):
    cal, tst = _rows(31)
    plain = _run(cal, tst)
    ro = hb("hwbm_reportonly")

    def boom(*a, **k):
        raise RuntimeError("planted")

    monkeypatch.setattr(ro, where, boom)
    out = _run(cal, tst, report_only=True)
    assert "planted" in out["report_only"]["error"] and len(out["report_only"]) == 1
    np.testing.assert_array_equal(plain["theta"], out["theta"])
    np.testing.assert_array_equal(plain["boot"], out["boot"])
    assert repr(plain["stats"]) == repr(out["stats"])


# ------------------------------------------------------------------------------------ H-4, H-5
def test_export_reads_the_release_named_e2_directory_and_requires_outcomes(tmp_path):
    dry = hb("hwbm_dry")
    d = tmp_path / "stages" / "E2_x"
    d.mkdir(parents=True)
    fl = dict.fromkeys(hb("hwbm_decide").FLAG_NAMES, False)
    (d / "outcome_wS_0.json").write_text(json.dumps({"flags": fl}), "utf-8")
    seal_e2(d)
    ok = _stage(dry, "EXPORT", tmp_path, dry.dry_env(1), e2_suffix="x")
    assert not ok.get("failed"), ok
    empty = tmp_path / "e"
    bad = _stage(dry, "EXPORT", empty, dry.dry_env(1), e2_suffix="")  # no E2 directory at all
    assert bad["failed"] and bad["status"] == "INCONCLUSIVE/AUTHORITY"
    assert not (empty / "stages" / "EXPORT" / "cross.json").exists()


def test_export_outside_dry_needs_e2_suffix_and_the_release_key_is_required():
    jobs, dry, rl = hb("hwbm_jobs"), hb("hwbm_dry"), hb("hwbm_release")
    ctx = dataclasses.replace(dry._ctx("0315-x", "EXPORT", Path("."), n=1), dry=False)
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        jobs.stage_export(ctx, {}, None)
    assert "e2_suffix" in rl.STAGE_KEYS["EXPORT"]
    base = dict.fromkeys(rl.STAGE_KEYS["EXPORT"], "v")
    assert rl.missing_for({**base, "e2_suffix": ""}, "EXPORT") == []
    assert rl.missing_for({k: v for k, v in base.items() if k != "e2_suffix"}, "EXPORT") == [
        "e2_suffix"]
