"""Job 0280 tests (part 2): the read-only content-address check, the real-gate adapters and the
hwbm_known split. Stubbed or synthetic only: no payload.npz or state.pt is opened or hashed."""

from __future__ import annotations  # noqa: I001

import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate

TOOLS = Path(__file__).resolve().parents[2] / "tools" / "hwbm"


# ------------------------------------------------------------------------- read-only store
def _world_cfg():
    from topo_pilot.world import WorldConfig

    return WorldConfig("cylinder", (6, 2), "flat")


def _counting(inner):
    ro = hb("hwbm_readonly")
    calls = []
    orig = inner.put
    inner.put = lambda k, d: calls.append(k) or orig(k, d)
    return ro.ReadOnlyBackend(inner), calls


def test_read_only_check_accepts_identical_content_and_never_writes():
    from topo_pilot.contracts import ArtifactStore, MemoryBackend
    from topo_pilot.world import WorldStage

    ro, mem = hb("hwbm_readonly"), MemoryBackend()
    wid = WorldStage().run(_world_cfg(), ArtifactStore(mem))
    back, puts = _counting(mem)
    run = lambda st: WorldStage().run(_world_cfg(), st)  # noqa: E731
    assert ro.check_process(run, ArtifactStore(back)) == wid
    assert puts == []


def test_read_only_check_refuses_a_missing_or_altered_spec_as_identity():
    from topo_pilot.contracts import ArtifactStore, MemoryBackend
    from topo_pilot.world import WorldStage

    ro, mem = hb("hwbm_readonly"), MemoryBackend()
    run = lambda st: WorldStage().run(_world_cfg(), st)  # noqa: E731
    back, puts = _counting(MemoryBackend())
    with raises_gate("FAIL_TECHNICAL/IDENTITY"):  # absent spec: save would write
        ro.check_process(run, ArtifactStore(back))
    assert puts == []
    wid = WorldStage().run(_world_cfg(), ArtifactStore(mem))
    mk = f"WorldSpec/{wid}/meta.json"
    meta = json.loads(mem._data[mk])
    meta["payload_sha256"] = "0" * 64  # same id, content no longer matches its checksum
    mem._data[mk] = json.dumps(meta).encode()
    with raises_gate("FAIL_TECHNICAL/IDENTITY"):
        ro.check_process(run, ArtifactStore(ro.ReadOnlyBackend(mem)))


def test_real_env_builds_parent_processes_through_a_read_only_store(tmp_path, monkeypatch):
    real, ro = hb("hwbm_real"), hb("hwbm_readonly")
    seen = []
    k = hb("hwbm_dry").kernel()
    raw = {"T": k["T"], "E_canon_shared": k["E"], "pi": k["pi"]}
    monkeypatch.setattr(hb("hwsg_oracle"), "build_process_g",
                        lambda st, tag: seen.append(st) or raw)
    monkeypatch.setattr(hb("hwsc_data"), "build_process_c", lambda st: seen.append(st) or raw)
    env = real.RealEnv(type("C", (), {"store": tmp_path, "stage": "E1", "attempt_suffix": ""})(),
                       root=tmp_path)
    env.proc("lo"), env.proc("w*")
    assert len(seen) == 2 and all(isinstance(s.backend, ro.ReadOnlyBackend) for s in seen)
    assert not (tmp_path / "hwsg-store").exists() and not (tmp_path / "hwsc-store").exists()


# ------------------------------------------------------------------------- adapters, split
def _real_gates(tmp_path, monkeypatch):
    real = hb("hwbm_real")
    ctx = type("C", (), {"store": tmp_path / "hwbm-store", "stage": "E1", "attempt_suffix": "",
                         "release": {}, "worker_session": "s"})()
    env = real.RealEnv(ctx, root=tmp_path)
    return env, hb("hwbm_real_gates").RealGates(env)


def test_cf_adapter_adds_the_extension_certificate_to_chart_fidelity(tmp_path, monkeypatch):
    env, g = _real_gates(tmp_path, monkeypatch)
    gt = hb("hwbm_gates")
    monkeypatch.setattr(env, "chart_fidelity", lambda *a: {"fidelity": 0.97, "resultant": 0.01})
    monkeypatch.setattr(env, "ids", lambda *a: np.arange(4))
    rows = []
    monkeypatch.setattr(env, "extension", lambda *a: rows.append(a[-1]) or "ext")
    monkeypatch.setattr(env, "proc", lambda tag: {"raw": "raw"})
    got = {}
    monkeypatch.setattr(gt, "extension_certificate", lambda raw, canon, ext, cache=None:
                        got.update(raw=raw, ext=ext, n=len(canon)) or {"extension_max_B": 0.0})
    sets = {"val": {"md": {"a": 0}, "canon": np.zeros((800, 32))}}
    out = g.cf("lo", 4, sets)
    assert out["fidelity"] == 0.97 and out["extension_max_B"] == 0.0
    assert got == {"raw": "raw", "ext": "ext", "n": 800}  # all VAL rows, not the PANEL
    assert rows == [800]


@pytest.mark.parametrize("ok", [True, False])
def test_kc_r_adapter_is_known_case_failure_when_a_case_fails(tmp_path, monkeypatch, ok):
    env, g = _real_gates(tmp_path, monkeypatch)
    kc = {"KR1": {"pass": ok, "value": 1e-3}, "KR2": {"pass": True, "value": 0.0}}
    monkeypatch.setattr(hb("hwbm_known"), "kc_r", lambda *a: kc)
    monkeypatch.setattr(env, "_model", lambda tag, j: "m")
    env._inputs[("lo", 4, "val")] = "x"
    car = type("C", (), {"B1": np.eye(2)})()
    if ok:
        assert g.kc_r("lo", 4, car, {"basis": {}}) == {"KR1": 1e-3, "KR2": 0.0}
    else:
        with raises_gate("FAIL_TECHNICAL/KNOWN_CASE"):
            g.kc_r("lo", 4, car, {"basis": {}})


def test_orc_adapter_reads_the_maps_from_the_o_record(tmp_path, monkeypatch):
    env, g = _real_gates(tmp_path, monkeypatch)
    gt, k = hb("hwbm_gates"), hb("hwbm_dry").kernel()
    monkeypatch.setattr(env, "proc", lambda tag: {"T": k["T"], "E": k["E"], "pi": k["pi"]})
    monkeypatch.setattr(env, "sample", lambda tag, role, n, b: np.random.default_rng(n).integers(
        0, 36, size=(12, 32)).astype(np.uint8))
    f = env.ctx.store / "stages" / "O" / "oracle_stats.json"
    f.parent.mkdir(parents=True)
    rows = {"cal": 3, "val": 4}
    f.write_text(json.dumps({"lo": {"maps_sha256": "wrong"}}), "utf-8")
    with raises_gate("FAIL_TECHNICAL/ORACLE"):
        g.orc("lo", rows)
    f.write_text(json.dumps({"lo": {"maps_sha256": gt.maps_sha256()}}), "utf-8")
    assert set(g.orc("lo", rows)) == {"cal", "val"}


def test_kc_r_and_kr3_moved_to_hwbm_kcr_with_no_behaviour_change_and_files_within_limit():
    known, kcr = hb("hwbm_known"), hb("hwbm_kcr")
    assert known.kc_r is kcr.kc_r and known.kr3 is kcr.kr3
    lines = {p.name: len(p.read_bytes().splitlines()) for p in TOOLS.glob("*.py")}
    assert not {n: c for n, c in lines.items() if c > 400}
    tests = Path(__file__).resolve().parent
    assert not {p.name for p in tests.glob("*.py") if len(p.read_bytes().splitlines()) > 400}
