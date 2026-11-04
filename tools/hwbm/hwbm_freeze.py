"""HWBM execution-freeze writer (job 0283; pattern: hwsg_records.freeze_g).

freeze_hwbm writes <store>/FREEZE.json exclusively (a second call raises FileExistsError and
never overwrites). Every sha256 of a tracked file is taken from `git show <h_exec>:<path>`, not
from the working tree. No payload, sealed or state file is opened."""

from __future__ import annotations  # noqa: I001

import hashlib
import json
import subprocess
from pathlib import Path

import hwbm_config as cfg  # noqa: F401  first: the sys.path convention

# isort: split
from c1_records import C1GateFailure
from hwbm_s0 import REGISTERED_GLOBALS
from hwsc_records import environment, utc

BINDING = "FAIL_TECHNICAL/BINDING"
SCHEMA = "hwbm-freeze-v1"
TRACKED = ("tools/hwbm", "tests/hwbm")
API_CONTRACT = "tools/hwbm/API_CONTRACT.md"
INVENTORY = "tools/hwbm/registry_inventory.json"
MEMORY = {"memory_cap_job_bytes": cfg.MEMORY_JOB_CAP, "memory_cap_job_enforced_by": (
    "winjob.JobMemoryLimit (LIMIT_JOB_MEMORY) set by k4b_meter_bind.bind")}


def _git(repo, *args) -> bytes:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, check=True).stdout


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _file_sha(path) -> str:
    return _sha(Path(path).read_bytes())


def design_sha(design_path, design_sha_path) -> str:
    """sha256 of the frozen design; it must equal the .sha256 sidecar (case-insensitive)."""
    got = _file_sha(design_path)
    want = Path(design_sha_path).read_text(encoding="utf-8").split()[0].strip().lower()
    if got != want:
        raise C1GateFailure(BINDING, f"design sha256 {got} differs from its sidecar {want}")
    return got


def implementation_sha256(repo, h_exec) -> str:
    """sha256 of the sorted {path: sha256} map of tools/hwbm and tests/hwbm at h_exec."""
    repo = Path(repo)
    names = _git(repo, "ls-tree", "-r", "--name-only", h_exec, "--", *TRACKED)
    files = {p: _sha(_git(repo, "show", f"{h_exec}:{p}"))
             for p in names.decode("utf-8").splitlines() if p}
    return _sha(json.dumps(files, sort_keys=True).encode())


def freeze_hwbm(store, repo, h_exec, design_path, design_sha_path, request_path, dry_report,
                pf_record, stage_measure=None, reuse_paths=(), name="FREEZE.json") -> dict:
    store, repo = Path(store), Path(repo)
    names = _git(repo, "ls-tree", "-r", "--name-only", h_exec, "--", *TRACKED)
    files = {p: _sha(_git(repo, "show", f"{h_exec}:{p}"))
             for p in names.decode("utf-8").splitlines() if p}
    impl = _sha(json.dumps(files, sort_keys=True).encode())
    dry = json.loads(Path(dry_report).read_text(encoding="utf-8"))
    if dry.get("implementation_sha256") != impl:
        raise C1GateFailure(BINDING, "dry report implementation_sha256 absent or differs")
    if not reuse_paths:
        raise C1GateFailure(BINDING, "reuse table is empty (hwbm_s0.reuse_files())")
    reuse = {p: _sha(_git(repo, "show", f"{h_exec}:{p}")) for p in reuse_paths}
    rec = {"schema": SCHEMA, "h_exec": h_exec, "implementation_files": files,
           "implementation_sha256": impl,
           "protocol_path": str(design_path),
           "protocol_sha256": design_sha(design_path, design_sha_path),
           "request_path": str(request_path), "request_sha256": _file_sha(request_path),
           "api_contract_sha256": files.get(API_CONTRACT) or _sha(
               _git(repo, "show", f"{h_exec}:{API_CONTRACT}")),
           "inventory_sha256": files.get(INVENTORY) or _sha(
               _git(repo, "show", f"{h_exec}:{INVENTORY}")),
           "dry_run_record": {"file": Path(dry_report).name, "sha256": _file_sha(dry_report)},
           "pf_record": {"file": Path(pf_record).name, "sha256": _file_sha(pf_record)},
           "stage_measure_record": ({"file": Path(stage_measure).name,
                                     "sha256": _file_sha(stage_measure)}
                                    if stage_measure else None),
           "reuse_sha256": reuse, "memory": MEMORY, "registered_globals": REGISTERED_GLOBALS,
           "environment": environment(),
           "created_utc": utc()}
    with (store / name).open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(rec, indent=1, sort_keys=True, default=str) + "\n")
    return rec
