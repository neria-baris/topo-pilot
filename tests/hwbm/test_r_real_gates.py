"""Job 0309 tests: F-4 (KR3 wired into the real KC-R) and F-5 (H2 isolation between worlds)."""

from __future__ import annotations  # noqa: I001

import sys
import types
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate


def _gates(tmp_path):
    rg = hb("hwbm_real_gates")
    env = types.SimpleNamespace(
        ctx=types.SimpleNamespace(store=tmp_path, release={}, attempt_suffix="", stage="E1"),
        root=tmp_path, sealed_extra={}, policy=None, _model=lambda t, j: "m",
        _inputs={("w*", 0, "val"): 0})
    return rg.RealGates(env), env


def test_h2_failure_of_one_world_does_not_fail_the_others(tmp_path, monkeypatch):
    gt = hb("hwbm_gates")
    g, env = _gates(tmp_path)
    env.sample = lambda tag, role, n, b: np.zeros((n, 32), np.uint8)
    env.ids = lambda tag, role, n, b: np.arange(n)
    monkeypatch.setattr(g, "load_registry", lambda which: "reg")
    monkeypatch.setattr(g, "_p_d2a", lambda w: 0.0)
    seen = []

    def lineage(reg, tables, p):
        seen.append(sorted(tables))
        if "lo" in tables:
            raise hb("c1_records").C1GateFailure("FAIL_TECHNICAL/LINEAGE", "planted")
        return {"ok": True}

    monkeypatch.setattr(gt, "lineage", lineage)
    rows = {"cal": 4, "val": 3}
    assert g.h2("w*", rows) == {"ok": True}
    with raises_gate("FAIL_TECHNICAL/LINEAGE"):
        g.h2("lo", rows)
    assert sorted(g.tables) == ["w*"]  # the failed world is gone
    assert g.h2("mid", rows) == {"ok": True}
    assert seen == [["w*"], ["lo", "w*"], ["mid", "w*"]]


def _sets():
    dry, jobs = hb("hwbm_dry"), hb("hwbm_jobs")
    env = dry.dry_env(1)
    sets, carrier, head = jobs._model_sets(env, dry.TAG, 0, (("cal", 1500), ("val", 800)))
    return sets, carrier, head


def test_kc_r_runs_the_real_kr3_on_the_row_sets_and_seals_its_values(tmp_path, monkeypatch):
    known = hb("hwbm_known")
    g, env = _gates(tmp_path)
    ok = {"KR1": {"pass": True, "value": 1e-12}, "KR2": {"pass": True, "value": 1e-14}}
    monkeypatch.setattr(known, "kc_r", lambda *a: ok)
    real, got = known.kr3, []
    monkeypatch.setattr(known, "kr3", lambda c, v, r: got.append(real(c, v, r)) or got[-1])
    sets, carrier, head = _sets()
    head = dict(head, basis={})
    try:
        out = g.kc_r("w*", 0, carrier, head, sets)  # the adapter canon -> canon32 works
    except hb("c1_records").C1GateFailure as exc:  # KR3 itself may fail on the dry data
        assert exc.status == "FAIL_TECHNICAL/KNOWN_CASE" and got and not got[0]["pass"]
    else:
        assert out == {"KR1": 1e-12, "KR2": 1e-14, "KR3": True} and got[0]["pass"]
    assert env.sealed_extra == {"KR3:w*:0:mean": got[0]["sealed_value"],
                                "KR3:w*:0:lower": got[0]["sealed_lower"]}
    assert all(np.isfinite(v) for v in env.sealed_extra.values())


def test_kc_r_passing_kr3_puts_only_pass_in_the_line(tmp_path, monkeypatch):
    known = hb("hwbm_known")
    g, env = _gates(tmp_path)
    ok = {"KR1": {"pass": True, "value": 1e-12}, "KR2": {"pass": True, "value": 1e-14}}
    monkeypatch.setattr(known, "kc_r", lambda *a: ok)
    monkeypatch.setattr(known, "kr3", lambda c, v, r: {"pass": True, "sealed_value": 0.5,
                                                       "sealed_lower": 0.25})
    sets = {"cal": {"canon": 1}, "val": {"canon": 2}}
    out = g.kc_r("w*", 0, types.SimpleNamespace(B1=0), {"basis": {}}, sets)
    assert out == {"KR1": 1e-12, "KR2": 1e-14, "KR3": True}  # no KR3 number in the line
    assert env.sealed_extra == {"KR3:w*:0:mean": 0.5, "KR3:w*:0:lower": 0.25}
    assert g.kc_r("w*", 0, types.SimpleNamespace(B1=0), {"basis": {}}, None) == {"KR1": 1e-12, "KR2": 1e-14}


def test_kc_r_kr3_failure_is_a_known_case_failure_without_the_value(tmp_path, monkeypatch):
    known = hb("hwbm_known")
    g, env = _gates(tmp_path)
    ok = {"KR1": {"pass": True, "value": 0.0}, "KR2": {"pass": True, "value": 0.0}}
    monkeypatch.setattr(known, "kc_r", lambda *a: ok)
    monkeypatch.setattr(known, "kr3", lambda c, v, r: {"pass": False, "sealed_value": 0.123456,
                                                       "sealed_lower": 0.0654321})
    sets, carrier, head = _sets()
    with pytest.raises(hb("c1_records").C1GateFailure) as ei:
        g.kc_r("w*", 0, carrier, dict(head, basis={}), sets)
    assert ei.value.status == "FAIL_TECHNICAL/KNOWN_CASE"
    assert "0.1234" not in str(ei.value.reason) and "0.0654" not in str(ei.value.reason)
