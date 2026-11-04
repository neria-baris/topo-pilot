"""Job 0283 tests: the execution-freeze writer on a temp store and a temp git repo (no real
store, no payload)."""

from __future__ import annotations  # noqa: I001

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate
from test_e_gates import _g0_release


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _git(repo, *a):
    return subprocess.run(["git", *a], cwd=repo, capture_output=True, check=True).stdout


REUSE = ("tools/other/z.py",)


@pytest.fixture
def world(tmp_path):
    repo = tmp_path / "repo"
    for rel, data in (("tools/hwbm/API_CONTRACT.md", b"api"), ("tools/hwbm/registry_inventory.json",
                      b"{}"), ("tools/hwbm/a.py", b"x=1\n"), ("tests/hwbm/t.py", b"y=2\n"),
                      ("tools/other/z.py", b"z")):
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    _git(repo, "init", "-q")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "add", "-A")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c")
    head = _git(repo, "rev-parse", "HEAD").decode().strip()
    design = tmp_path / "D.md"
    design.write_bytes(b"design")
    side = tmp_path / "D.sha256"
    side.write_text(_sha(b"design").upper() + "  D.md\n")
    dry, pf = tmp_path / "dry.json", tmp_path / "pf.json"
    fr = hb("hwbm_freeze")
    dry.write_text(json.dumps({"pass": True, "implementation_sha256":
                               fr.implementation_sha256(repo, head)}))
    pf.write_text('{"ok": true}')
    store = tmp_path / "store"
    store.mkdir()
    req = tmp_path / "req.md"
    req.write_bytes(b"request")
    return repo, head, design, side, req, dry, pf, store


def test_freeze_record_fields_and_hashes(world):
    fr = hb("hwbm_freeze")
    repo, head, design, side, req, dry, pf, store = world
    rec = fr.freeze_hwbm(store, repo, head, design, side, req, dry, pf, reuse_paths=REUSE)
    assert json.loads((store / "FREEZE.json").read_text()) == json.loads(json.dumps(rec))
    assert sorted(rec["implementation_files"]) == [
        "tests/hwbm/t.py", "tools/hwbm/API_CONTRACT.md", "tools/hwbm/a.py",
        "tools/hwbm/registry_inventory.json"]
    files = json.dumps(rec["implementation_files"], sort_keys=True).encode()
    assert rec["implementation_sha256"] == _sha(files)
    assert rec["h_exec"] == head and rec["protocol_sha256"] == _sha(b"design")
    assert rec["api_contract_sha256"] == _sha(b"api") and rec["inventory_sha256"] == _sha(b"{}")
    assert rec["dry_run_record"]["sha256"] == _sha(dry.read_bytes())
    assert rec["pf_record"]["sha256"] == _sha(pf.read_bytes())
    assert rec["stage_measure_record"] is None
    assert rec["reuse_sha256"] == {"tools/other/z.py": _sha(b"z")}
    assert rec["request_sha256"] == _sha(b"request") and rec["request_path"] == str(req)
    assert set(rec["environment"]) >= {"python", "numpy", "torch", "platform"}
    assert rec["memory"] == {"memory_cap_job_bytes": 12 * 1024**3,
                             "memory_cap_job_enforced_by": rec["memory"]["memory_cap_job_enforced_by"]}


def test_freeze_uses_committed_bytes_not_the_working_tree(world):
    fr = hb("hwbm_freeze")
    repo, head, design, side, req, dry, pf, store = world
    (repo / "tools/hwbm/a.py").write_bytes(b"x=999\n")
    rec = fr.freeze_hwbm(store, repo, head, design, side, req, dry, pf, reuse_paths=REUSE)
    assert rec["implementation_files"]["tools/hwbm/a.py"] == _sha(b"x=1\n")


def test_freeze_never_overwrites(world):
    fr = hb("hwbm_freeze")
    repo, head, design, side, req, dry, pf, store = world
    fr.freeze_hwbm(store, repo, head, design, side, req, dry, pf, reuse_paths=REUSE)
    first = (store / "FREEZE.json").read_bytes()
    with pytest.raises(FileExistsError):
        fr.freeze_hwbm(store, repo, head, design, side, req, dry, pf, reuse_paths=REUSE)
    assert (store / "FREEZE.json").read_bytes() == first


def test_freeze_refuses_a_design_that_differs_from_its_sidecar(world):
    fr = hb("hwbm_freeze")
    repo, head, design, side, req, dry, pf, store = world
    design.write_bytes(b"changed")
    with raises_gate("FAIL_TECHNICAL/BINDING"):
        fr.freeze_hwbm(store, repo, head, design, side, req, dry, pf, reuse_paths=REUSE)
    assert not (store / "FREEZE.json").exists()


def test_freeze_refuses_a_dry_report_for_other_code(world):
    fr = hb("hwbm_freeze")
    repo, head, design, side, req, dry, pf, store = world
    dry.write_text('{"implementation_sha256": "00"}')
    with raises_gate("FAIL_TECHNICAL/BINDING"):
        fr.freeze_hwbm(store, repo, head, design, side, req, dry, pf, reuse_paths=REUSE)
    dry.write_text('{"pass": true}')
    with raises_gate("FAIL_TECHNICAL/BINDING"):
        fr.freeze_hwbm(store, repo, head, design, side, req, dry, pf, reuse_paths=REUSE)


def test_freeze_refuses_an_empty_reuse_table(world):
    fr = hb("hwbm_freeze")
    repo, head, design, side, req, dry, pf, store = world
    with raises_gate("FAIL_TECHNICAL/BINDING"):
        fr.freeze_hwbm(store, repo, head, design, side, req, dry, pf)


def test_freeze_reuse_and_measure_bound(world):
    fr = hb("hwbm_freeze")
    repo, head, design, side, req, dry, pf, store = world
    rec = fr.freeze_hwbm(store, repo, head, design, side, req, dry, pf, stage_measure=dry,
                         reuse_paths=REUSE)
    assert rec["stage_measure_record"]["sha256"] == _sha(dry.read_bytes())


def test_g0_accepts_the_written_freeze_as_a_release_freeze(world, tmp_path):
    fr, gt = hb("hwbm_freeze"), hb("hwbm_gates")
    repo, head, design, side, req, dry, pf, store = world
    fr.freeze_hwbm(store, repo, head, design, side, req, dry, pf, reuse_paths=REUSE)
    rel = _g0_release(tmp_path)
    fz = store / "FREEZE.json"
    rel.update(freeze_path=str(fz), freeze_sha256=_sha(fz.read_bytes()))
    assert gt.g0(rel, [store], [])["freeze_sha256"] == rel["freeze_sha256"]


def test_run_stage_record_states_the_enforced_memory_cap():
    cfg = hb("hwbm_config")
    assert cfg.MEMORY_JOB_CAP == 12 * 1024**3 and not hasattr(cfg, "MEMORY_PROCESS_RULED")


def test_inventory_accepts_d3l_store_and_its_scratch_prefixes(tmp_path):
    reg = hb("hwbm_registry")
    root, scratch = tmp_path / "root", tmp_path / "scratch"
    (root / "d3l-store").mkdir(parents=True)
    for n in ("d3l-dry", "d3l-dry-1", "d3l-run-0001", "d3l-job-x", "test_d3l-q"):
        (scratch / n).mkdir(parents=True)
    out = reg.inventory_check(root, scratch, reg.INVENTORY_PATH)
    assert "d3l-store" in out["root"]
