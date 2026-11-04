"""Job 0286 tests: gate S0 (every failure branch), its wiring as the first gate of a real stage,
and the reuse table derived from the imports. Temp repo and temp store only."""

from __future__ import annotations  # noqa: I001

import ast
import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate
from test_h_freeze import REUSE, _git, _sha, world  # noqa: F401  (world is a fixture)


def _live(**over):
    import sys

    import numpy
    import torch

    return {"torch_num_threads": 1, "thread_env": dict.fromkeys(
        ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"), "1"),
        "torch_default_dtype": "torch.float32", "python": sys.version,
        "numpy": numpy.__version__, "torch": torch.__version__, **over}


@pytest.fixture(autouse=True)
def _registered_globals(monkeypatch):
    """The pytest process has no thread env; S0(d) is tested with explicit live globals."""
    monkeypatch.setattr(hb("hwbm_s0"), "runtime_globals", lambda: _live())


@pytest.fixture
def frozen(world, tmp_path):  # noqa: F811
    fr = hb("hwbm_freeze")
    repo, head, design, side, req, dry, pf, store = world
    fr.freeze_hwbm(store, repo, head, design, side, req, dry, pf, reuse_paths=REUSE)
    fz = store / "FREEZE.json"
    rel = {"freeze_path": str(fz), "freeze_sha256": _sha(fz.read_bytes()),
           "protocol_sha256": _sha(b"design")}
    return repo, rel, design, req, fz


def test_s0_passes_on_a_consistent_freeze(frozen):
    repo, rel, *_ = frozen
    out = hb("hwbm_s0").s0(rel, repo, current_reuse=REUSE)
    assert out["git_checked"] and out["reuse_files"] == 1 and out["globals_audited"]


def test_s0_a_protocol_or_request_file_changed(frozen):
    repo, rel, design, req, _ = frozen
    s0 = hb("hwbm_s0")
    design.write_bytes(b"other")
    with raises_gate("INVALID"):
        s0.s0(rel, repo, current_reuse=REUSE)
    design.write_bytes(b"design")
    req.write_bytes(b"other")
    with raises_gate("INVALID"):
        s0.s0(rel, repo, current_reuse=REUSE)


def test_s0_release_protocol_or_freeze_hash_differs(frozen):
    repo, rel, *_ = frozen
    s0 = hb("hwbm_s0")
    for bad in ({"protocol_sha256": "0" * 64}, {"freeze_sha256": "0" * 64}):
        with raises_gate("INVALID"):
            s0.s0({**rel, **bad}, repo, current_reuse=REUSE)


def test_s0_protected_path_changed_or_dirty_tree(frozen):
    repo, rel, *_ = frozen
    s0 = hb("hwbm_s0")
    (repo / "tools/hwbm/a.py").write_bytes(b"x=2\n")  # allowed path, but uncommitted
    with raises_gate("INVALID"):
        s0.s0(rel, repo, current_reuse=REUSE)
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qam", "ok")
    assert s0.s0(rel, repo, current_reuse=REUSE)["git_checked"]  # allowed path, committed
    (repo / "tools/other/z.py").write_bytes(b"z")  # same bytes: no change
    (repo / "tools/other/y.py").write_bytes(b"y")
    _git(repo, "add", "-A")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "new")
    with raises_gate("INVALID"):
        s0.s0(rel, repo, current_reuse=REUSE)


def test_s0_untracked_file_is_a_dirty_tree(frozen):
    repo, rel, *_ = frozen
    (repo / "stray.txt").write_bytes(b"s")
    with raises_gate("INVALID"):
        hb("hwbm_s0").s0(rel, repo, current_reuse=REUSE)


def test_s0_reuse_file_changed_or_table_differs_from_imports(frozen):
    repo, rel, *_ = frozen
    s0 = hb("hwbm_s0")
    with raises_gate("INVALID"):
        s0.s0(rel, repo, current_reuse=REUSE + ("tools/other/new.py",))
    (repo / "tools/other/z.py").write_bytes(b"changed")
    with raises_gate("INVALID"):
        s0.s0(rel, repo, stub_git=True, current_reuse=REUSE)


def test_s0_missing_freeze_is_invalid(tmp_path):
    with raises_gate("INVALID"):
        hb("hwbm_s0").s0({"freeze_path": str(tmp_path / "none.json")}, tmp_path)
    with raises_gate("INVALID"):
        hb("hwbm_s0").s0({}, tmp_path)


def test_stub_git_skips_only_the_diff_check(frozen):
    repo, rel, *_ = frozen
    (repo / "stray.txt").write_bytes(b"s")
    out = hb("hwbm_s0").s0(rel, repo, stub_git=True, current_reuse=REUSE)
    assert out["git_checked"] is False


STUB_CERT = {"eps": {}, "omitted_nonfinite": []}


def _ctx(tmp_path, dry, release):
    jobs = hb("hwbm_jobs")
    store = tmp_path / "st"
    store.mkdir(exist_ok=True)
    return jobs.StageContext("j", "JB1", store, release, "s", dry, "", None, "j-JB1", 1e9)


def test_run_stage_real_without_a_freeze_fails_first_with_invalid(tmp_path):
    jobs = hb("hwbm_jobs")
    ctx = _ctx(tmp_path, False, {})
    rec = jobs.run_stage(ctx, {})
    assert rec["failed"] and rec["status"] == "INVALID" and rec["gate"] == "S0"
    assert (jobs.stage_dir(ctx) / "FAILURE.json").is_file()
    assert not (jobs.stage_dir(ctx) / "STAGE_COMPLETE.json").exists()


def test_run_stage_dry_without_a_freeze_skips_s0(tmp_path):
    jobs = hb("hwbm_jobs")
    ctx = _ctx(tmp_path, True, {})
    rec = jobs.run_stage(ctx, {"suite": lambda which: 0, "num_cert": lambda: STUB_CERT})
    assert not rec.get("failed") and "S0" not in rec["gates"]


def test_stage_record_names_only_the_enforced_job_cap(tmp_path):
    jobs = hb("hwbm_jobs")
    rec = jobs.run_stage(_ctx(tmp_path, True, {}), {"suite": lambda which: 0, "num_cert": lambda: STUB_CERT})
    assert rec["meter"]["memory_cap"] == 12 * 1024**3
    assert not [k for k in rec["meter"] if "process" in k]


# ------------------------------------------------------------------------- reuse table
def test_reuse_files_cover_every_direct_outside_import():
    s0, cfg = hb("hwbm_s0"), hb("hwbm_config")
    listed = set(s0.reuse_files())
    assert listed and not [p for p in listed if p.startswith(("tools/hwbm/", "tests/hwbm/"))]
    assert all((cfg.REPO / p).is_file() for p in listed)
    own = {f.stem for f in (cfg.REPO / "tools/hwbm").glob("*.py")}
    for f in (cfg.REPO / "tools/hwbm").glob("*.py"):
        for node in ast.walk(ast.parse(f.read_bytes())):
            mods = ([a.name for a in node.names] if isinstance(node, ast.Import)
                    else [node.module] if isinstance(node, ast.ImportFrom) and node.level == 0
                    and node.module else [])
            for m in mods:
                top = m.split(".")[0]
                o = s0._origin(m)
                if top in own or o is None or cfg.REPO.resolve() not in o.parents:
                    continue
                assert o.relative_to(cfg.REPO.resolve()).as_posix() in listed, (f.name, m)


def test_reuse_files_are_stable_and_hashable():
    s0, cfg = hb("hwbm_s0"), hb("hwbm_config")
    a = s0.reuse_files()
    assert a == s0.reuse_files() == sorted(a)
    tab = s0.reuse_table(cfg.REPO, a[:3])
    assert all(len(h) == 64 for h in tab.values())
    assert tab == {p: hashlib.sha256((cfg.REPO / p).read_bytes()).hexdigest() for p in a[:3]}
    json.dumps(tab)


# ------------------------------------------------------------------------- launch preparation
def test_watchdog_accepts_the_driver_stage_names():
    hm = hb("hwbm_meter")
    assert [hm.watchdog_for(s) for s in ("JB1", "O", "JB2", "KC", "ID_REG1", "E1", "REL",
                                         "EXPORT")] == [5000.0, 12000.0, 7500.0, 12000.0,
                                                        2500.0, 15000.0, 2500.0, 1000.0]
    assert hm.watchdog_for("E2", 16384) == 15000.0


def test_stage_keys_early_stages_need_no_registry_and_later_ones_do():
    rl = hb("hwbm_release")
    for s in ("JB1", "O", "JB2", "KC", "ID_REG1", "EXPORT"):
        assert not [k for k in rl.STAGE_KEYS[s] if k.startswith("kreg")]
    assert {"kreg1_path", "kreg1_sha256", "kreg1_certificate"} <= set(rl.STAGE_KEYS["E1"])
    assert {"kreg2_path", "kreg2_sha256", "N", "k", "kreg2_sources"} <= set(rl.STAGE_KEYS["E2"])
    assert {"accept", "N"} <= set(rl.STAGE_KEYS["REL"])


def _keys(tmp_path):
    from test_e_gates import _g0_release
    rel = _g0_release(tmp_path)
    return {**rel, "kind": "A", "job_id": "j", "task_sha256": "t", "reservation": "RES-HWBM-MODEL"}


def test_build_release_is_exclusive_and_checks_the_stage_keys(tmp_path):
    rl = hb("hwbm_release")
    keys = _keys(tmp_path)
    keys.pop("schema", None)
    out = tmp_path / "rel.json"
    rel = rl.build_release(out, "E1", **keys)
    assert json.loads(out.read_text()) == rel and rl.missing_for(rel, "E1") == []
    with pytest.raises(FileExistsError):
        rl.build_release(out, "E1", **keys)
    early = {k: v for k, v in keys.items() if not k.startswith("kreg")}
    assert rl.build_release(tmp_path / "o.json", "O", **early)["job_id"] == "j"
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        rl.build_release(tmp_path / "e1b.json", "E1", **early)
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        rl.build_release(tmp_path / "e2.json", "E2", **keys)


def test_freeze_file_name_is_selectable_for_the_oracle_freeze(world):
    fr = hb("hwbm_freeze")
    repo, head, design, side, req, dry, pf, store = world
    fr.freeze_hwbm(store, repo, head, design, side, req, dry, pf, reuse_paths=REUSE,
                   name="FREEZE_O.json")
    assert (store / "FREEZE_O.json").is_file() and not (store / "FREEZE.json").exists()


# ------------------------------------------------------------------------- S0(d) globals
@pytest.mark.parametrize("over", [
    {"torch_num_threads": 4},
    {"torch_default_dtype": "torch.float64"},
    {"thread_env": {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "8"}},
    {"thread_env": {"OMP_NUM_THREADS": None, "MKL_NUM_THREADS": "1",
                    "OPENBLAS_NUM_THREADS": "1"}},
    {"python": "3.0.0"}, {"numpy": "0.0.1"}, {"torch": "0.0.1"}])
def test_s0_d_each_global_mismatch_is_invalid(frozen, over):
    repo, rel, *_ = frozen
    s0 = hb("hwbm_s0")
    assert s0.s0(rel, repo, current_reuse=REUSE, live_globals=_live())["globals_audited"]
    with raises_gate("INVALID"):
        s0.s0(rel, repo, current_reuse=REUSE, live_globals=_live(**over))


def test_s0_d_uses_the_real_process_globals_by_default(frozen, monkeypatch):
    repo, rel, *_ = frozen
    s0 = hb("hwbm_s0")
    monkeypatch.undo()
    live = s0.runtime_globals()
    assert live["torch_default_dtype"] == "torch.float32" and "python" in live
    ok = (live["torch_num_threads"] == 1
          and all(v == "1" for v in live["thread_env"].values()))
    if ok:
        assert s0.s0(rel, repo, current_reuse=REUSE)["globals_audited"]
    else:
        with raises_gate("INVALID"):
            s0.s0(rel, repo, current_reuse=REUSE)


def test_freeze_records_registered_globals_and_environment(frozen):
    _, _, _, _, fz = frozen
    rec = json.loads(fz.read_text())
    assert rec["registered_globals"]["torch_num_threads"] == 1
    assert rec["registered_globals"]["thread_env"]["MKL_NUM_THREADS"] == "1"
    assert {"python", "numpy", "torch"} <= set(rec["environment"])


# ------------------------------------------------------------------------- world_count bound
def test_watchdog_scales_e1_e2_by_the_world_count_only():
    f = hb("hwbm_meter").watchdog_for
    assert f("E1") == 15000.0 and f("E1", world_count=3) == 45000.0
    assert f("E2", 8192, 3) == 22500.0 and f("E2", 32768, 2) == 60000.0
    assert f("E1", None, 1) == 15000.0
    for stage in ("JB1", "O", "JB2", "KC", "ID_REG1", "REL", "EXPORT"):
        assert f(stage, world_count=3) == f(stage)
    for bad in (0, -1, 1.5, True, "3"):
        with pytest.raises(ValueError):
            f("E1", world_count=bad)
