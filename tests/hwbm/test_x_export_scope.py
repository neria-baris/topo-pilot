"""Job 0316: J-1 (EXPORT reads only a finished E2), J-2 (worlds attempted), J-3 (H2F isolation),
J-4 (decision inputs in the record), J-5 (worlds failed in E2). Dry data, real stage drivers."""

from __future__ import annotations  # noqa: I001

import dataclasses
import json
import sys
import types
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate, seal_e2

FAIL = "FAIL_TECHNICAL/LINEAGE"


def _gate(*bad):
    cf = hb("c1_records").C1GateFailure

    def gate(tag=None, *a, **k):
        if tag in bad:
            raise cf(FAIL, f"planted at {tag}")
        return {}

    return gate


def _env(gates):
    env = hb("hwbm_dry").dry_env(1)
    env.update(worlds=("w*", "lo", "mid"), models={t: [0, 1] for t in ("w*", "lo", "mid")}, gates=gates)
    return env


def _stage(stage, store, env, suffix="", **release):
    dry = hb("hwbm_dry")
    ctx = dry._ctx("0316-t", stage, store, suffix, n=dry.N["test"])
    ctx = dataclasses.replace(ctx, release={**ctx.release, **release})
    return hb("hwbm_jobs").run_stage(ctx, env)


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    """E1 drops mid; E2 attempt 'x' loses both remaining worlds; attempt 'r' loses only lo."""
    store = tmp_path_factory.mktemp("hwbm-x") / "s"
    out = {"store": store, "E1": _stage("E1", store, _env({"H2": _gate("mid")}))}
    out["bad"] = _stage("E2", store, _env({"H2F": _gate("w*", "lo")}), "x")
    out["E2"] = _stage("E2", store, _env({"H2F": _gate("lo")}), "r")
    out["EXPORT"] = _stage("EXPORT", store, _env({}), e2_suffix="r")
    return out


def test_j2_no_world_left_in_e2_is_a_declared_failure(runs):
    store, bad = runs["store"], runs["bad"]
    assert bad["failed"] and bad["status"] == FAIL and "every world failed" in bad["reason"]
    d = store / "stages" / "E2_x"
    assert (d / "FAILURE.json").is_file() and not (d / "STAGE_COMPLETE.json").exists()


def test_j5_a_world_failed_in_e2_gets_failed_records_listed_in_the_stage_record(runs):
    store = runs["store"]
    d = store / "stages" / "E2_r"
    assert not runs["E2"].get("failed"), runs["E2"]
    a = json.loads((d / "outcome_lo_0.json").read_text("utf-8"))
    assert a["failed"] and a["cause"] == FAIL and (a["world"], a["model"]) == ("lo", 0)
    b = json.loads((d / "outcome_mid_1.json").read_text("utf-8"))
    assert b["failed"] and b["cause"] == FAIL  # not reached in E1: that world's status
    assert {"outcome_lo_0.json", "outcome_lo_1.json", "outcome_wS_0.json"} <= set(runs["E2"]["outputs"])
    cross = json.loads((store / "stages" / "EXPORT" / "cross.json").read_text("utf-8"))
    w = cross["moment_compatible"]["worlds"]
    assert w["lo"]["failed"] == 2 and w["mid"]["failed"] == 2 and w["w*"]["failed"] == 0
    assert cross["moment_compatible"]["cross"]["status"] == "NONE"


def test_j5_does_not_overwrite_an_existing_record(runs):
    d = runs["store"] / "stages" / "E2_r"
    assert json.loads((d / "outcome_wS_0.json").read_text("utf-8")).get("failed") is None


def test_j4_the_outcome_keeps_what_the_decision_used(runs):
    o = json.loads((runs["store"] / "stages" / "E2_r" / "outcome_wS_0.json").read_text("utf-8"))
    assert isinstance(o["degenerate"], bool) and isinstance(o["disabled"], list)
    assert isinstance(o["disabled_causes"], dict) and o["sup"] in ("PASS", "INCONCLUSIVE/SUPPORT")
    assert "max_placebo" in o and "fallback_rate" in o and 0.0 <= o["fallback_rate"] <= 1.0
    assert set(o["disabled_causes"]) <= set(o["disabled"])


# ------------------------------------------------------------------------------------ J-1
def _dir(tmp_path, n=2):
    d = tmp_path / "stages" / "E2"
    d.mkdir(parents=True)
    fl = dict.fromkeys(hb("hwbm_decide").FLAG_NAMES, False)
    for k in range(n):
        (d / f"outcome_wS_{k}.json").write_text(json.dumps({"flags": fl}), "utf-8")
    return d


def _export(tmp_path):
    dry = hb("hwbm_dry")
    return _stage("EXPORT", tmp_path, dry.dry_env(1), e2_suffix="")


def test_j1_a_finished_e2_is_exported(tmp_path):
    seal_e2(_dir(tmp_path))
    assert not _export(tmp_path).get("failed")


def test_j1_outcomes_beside_a_failure_record_are_refused(tmp_path):
    d = _dir(tmp_path)
    (d / "FAILURE.json").write_text("{}", "utf-8")
    bad = _export(tmp_path)
    assert bad["failed"] and bad["status"] == "INCONCLUSIVE/AUTHORITY"


def test_j1_no_stage_record_is_refused(tmp_path):
    _dir(tmp_path)
    assert _export(tmp_path)["status"] == "INCONCLUSIVE/AUTHORITY"


def test_j1_a_tampered_or_unlisted_or_missing_file_is_refused(tmp_path):
    d = _dir(tmp_path, 3)
    seal_e2(d)
    (d / "outcome_wS_0.json").write_text(json.dumps({"flags": {"moment_compatible": True}}), "utf-8")
    assert _export(tmp_path)["status"] == "INCONCLUSIVE/AUTHORITY"
    seal_e2(d)
    (d / "outcome_wS_9.json").write_text("{}", "utf-8")  # not listed
    assert _export(tmp_path)["status"] == "INCONCLUSIVE/AUTHORITY"
    seal_e2(d)
    (d / "outcome_wS_2.json").unlink()  # listed, gone
    assert _export(tmp_path)["status"] == "INCONCLUSIVE/AUTHORITY"


# ------------------------------------------------------------------------------------ J-3
def test_j3_h2f_failure_of_one_world_does_not_fail_the_others(tmp_path, monkeypatch):
    rg, gt = hb("hwbm_real_gates"), hb("hwbm_gates")
    env = types.SimpleNamespace(
        ctx=types.SimpleNamespace(store=tmp_path, release={}, attempt_suffix="", stage="E2"),
        root=tmp_path, sealed_extra={}, policy=None,
        sample=lambda tag, role, n, b: np.zeros((n, 32), np.uint8),
        ids=lambda tag, role, n, b: np.arange(n))
    g = rg.RealGates(env)
    monkeypatch.setattr(rg.rl, "validate", lambda *a, **k: None)
    monkeypatch.setattr(g, "load_registry", lambda which: "reg")
    monkeypatch.setattr(g, "_p_d2a", lambda w: 0.0)
    seen = []

    def lineage(reg, tables, p):
        seen.append(sorted(tables))
        if "lo" in tables:
            raise hb("c1_records").C1GateFailure(FAIL, "planted")
        return {"ok": True}

    monkeypatch.setattr(gt, "lineage", lineage)
    assert g.h2f("w*", 4) == {"ok": True}
    with raises_gate(FAIL):
        g.h2f("lo", 4)
    assert sorted(g.tables["E2"]) == ["w*"]
    assert g.h2f("mid", 4) == {"ok": True} and seen == [["w*"], ["lo", "w*"], ["mid", "w*"]]
