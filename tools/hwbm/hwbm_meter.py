"""HWBM meter adapter (versioned, RC-10; API_CONTRACT.md section 16; design D section 14).

The inherited k4b_meter_bind.rewrite_argv forces `--max-cpu inf` and k4b_meter_bind.bind sets a
4 GiB output cap. This adapter keeps the registered finite per-attempt CPU bound in the rewritten
argv (and refuses a missing, non-finite or non-positive bound), and sets
meter.OUTPUT_CAP = 16 GiB after the inherited binding. Disk (C: 2 GB, X: 30 GB), memory (12 GiB)
and the op-marker limiter are the inherited ones, unchanged.
"""

from __future__ import annotations  # noqa: I001

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import k4b_meter_bind
import k4b_release
import meter
import op_guard
import winjob
from c1_records import C1GateFailure

ADAPTER_VERSION = "hwbm-meter-1"
OUTPUT_CAP = 16 * 1024**3
assert OUTPUT_CAP == cfg.OUTPUT_CAP
STORE_TEMP = "X:/Downloads/projects/topo-pilot/hwbm-store"
WATCHDOG_S = {"J-B1": 5000.0, "O": 12000.0, "J-B2": 7500.0, "KC": 12000.0, "ID+REG1": 2500.0,
              "E1": 15000.0, "REL": 2500.0, "export": 1000.0}
STAGE_ALIAS = {"JB1": "J-B1", "JB2": "J-B2", "ID_REG1": "ID+REG1", "EXPORT": "export"}
INF = float("inf")


def _check_bound(max_cpu: float) -> float:
    v = float(max_cpu)
    if not (math.isfinite(v) and v > 0):
        raise ValueError(f"max_cpu must be finite and > 0, got {max_cpu!r}")
    return v


def rewrite_argv(argv: list, max_cpu: float) -> list:
    """Drop every --max-cpu/--max-wall (both forms) from the meter's part of argv (before the
    first `--`) and insert the finite CPU bound and an infinite wall bound there. The child
    command after `--` is passed through unchanged (it may carry its own --max-cpu)."""
    bound = _check_bound(max_cpu)
    argv = list(argv)
    head, tail = (argv[:argv.index("--")], argv[argv.index("--"):]) if "--" in argv else (argv, [])
    out, skip = [], False
    for a in head:
        if skip:
            skip = False
            continue
        if a in ("--max-cpu", "--max-wall"):
            skip = True
            continue
        if a.startswith(("--max-cpu=", "--max-wall=")):
            continue
        out.append(a)
    return out + ["--max-cpu", repr(bound), "--max-wall", "inf"] + tail


def watchdog_for(stage: str, n_star: int | None = None, world_count: int = 1) -> float:
    """D 14 bound for one launch. The table is per attempt and, for E1/E2, per world; the launch
    bound is that value times world_count, the number of worlds the launch runs serially
    (default 1 = one world). Other stages ignore world_count."""
    stage = STAGE_ALIAS.get(stage, stage)  # hwbm_jobs stage names are accepted
    if isinstance(world_count, bool) or not isinstance(world_count, int) or world_count < 1:
        raise ValueError(f"world_count must be a positive integer, got {world_count!r}")
    if stage == "E2":
        if n_star not in cfg.TEST_RUNGS:
            raise ValueError(f"E2 needs n_star in {cfg.TEST_RUNGS}, got {n_star!r}")
        return 7500.0 * n_star / 8192.0 * world_count
    if stage not in WATCHDOG_S:
        raise ValueError(f"unknown stage {stage!r}")
    return WATCHDOG_S[stage] * (world_count if stage == "E1" else 1)


def bind(job_id, task_sha256, out, worker_session, max_cpu: float) -> dict:
    bound = _check_bound(max_cpu)
    k4b_meter_bind.bind(job_id, task_sha256, out, worker_session)
    meter.OUTPUT_CAP = OUTPUT_CAP  # the inherited bind has just set 4 GiB
    return {"adapter": ADAPTER_VERSION, "max_cpu": bound, "output_cap": meter.OUTPUT_CAP,
            "memory_cap": winjob.MEMORY_CAP, "cap_s": meter.CAP_S}


def effective_args(argv: list, max_cpu: float) -> argparse.Namespace:
    """The meter's own parse of the rewritten argv (meter.parse semantics)."""
    saved = sys.argv
    try:
        sys.argv = ["meter"] + rewrite_argv(argv, max_cpu)
        return meter.parse()
    finally:
        sys.argv = saved


def classify_stop(reason: str, state: str) -> str:
    if "per-run CPU limit" in str(reason):
        return "VOID/WATCHDOG"
    return k4b_meter_bind.classify_stop(reason, state)


def make_limiter(op_marker, disk=k4b_meter_bind.disk_reason, legacy=None, clock=time.time):
    return k4b_meter_bind.make_limiter(op_marker, disk=disk, legacy=legacy, clock=clock)


LEDGER_SCHEMA = "x4-oracle-profile-ledger-v1"


def prepare_store(store, worker_session) -> dict:
    """Idempotently pre-create the empty cpu_ledger.json (the inherited schema) and the
    RUN.lock {"session": worker_session} the inherited meter needs on a first launch. An existing
    ledger is never touched; a RUN.lock of a different session is never overwritten (fails
    closed with INCONCLUSIVE/AUTHORITY). Returns what was created."""
    store, made = Path(store), []
    store.mkdir(parents=True, exist_ok=True)
    ledger, lock = store / "cpu_ledger.json", store / "RUN.lock"
    if not ledger.exists():
        empty = {"schema": LEDGER_SCHEMA, "cumulative_cpu_s": 0.0, "cumulative_measured_cpu_s": 0.0,
                 "cumulative_tail_allowance_s": 0.0, "entries": []}
        with ledger.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(empty, indent=1, sort_keys=True) + "\n")
        made.append(ledger.name)
    if lock.exists():
        text = lock.read_text(encoding="utf-8", errors="replace")
        if str(worker_session) not in text:  # the same test main() applies after the bind
            raise C1GateFailure("INCONCLUSIVE/AUTHORITY",
                                f"RUN.lock belongs to another session, not {worker_session!r}")
    else:
        with lock.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps({"session": str(worker_session)}) + "\n")
        made.append(lock.name)
    return {"created": made}


def child_env(job, store, base=None) -> dict:
    env = dict(os.environ if base is None else base)
    tmp = f"{str(store).replace(chr(92), '/')}/tmp-{job}"
    Path(tmp).mkdir(parents=True, exist_ok=True)  # the child's TEMP folder must exist (F-11)
    env.update(TEMP=tmp, TMP=tmp, TMPDIR=tmp)
    for var in meter.THREAD_VARS:
        env[var] = "1"
    return env


def verify_release(path, kind, task_sha256, session, protocol_sha256=None) -> dict:
    """k4b_release.verify_release; with protocol_sha256 given, that value replaces the K4b
    protocol hash in the comparison (all other checks as inherited)."""
    if protocol_sha256 is None:
        return k4b_release.verify_release(path, kind, task_sha256, session)
    auth = k4b_release.AUTHORITY
    try:
        rel = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001  missing or malformed release
        raise C1GateFailure(auth, f"release unreadable: {exc!r}") from exc
    need = k4b_release.FIELDS + (k4b_release.FIELDS_B if kind == "B" else ())
    missing = [f for f in need if rel.get(f) is None]
    if missing:
        raise C1GateFailure(auth, f"release fields missing: {missing}")
    if rel["kind"] != kind:
        raise C1GateFailure(auth, f"release kind {rel['kind']} != {kind}")
    if str(rel["task_sha256"]).upper() != str(task_sha256).upper():
        raise C1GateFailure(auth, "release task_sha256 mismatch")
    if str(rel["protocol_sha256"]) != str(protocol_sha256):
        raise C1GateFailure(auth, "release protocol_sha256 mismatch")
    if not k4b_release.authorized_worker(rel, session):
        raise C1GateFailure(auth, "worker session not authorised by the release")
    return rel


def _pop(argv, flag):
    for i, a in enumerate(argv):
        if a == flag and i + 1 < len(argv):
            return argv[:i] + argv[i + 2:], argv[i + 1]
        if a.startswith(flag + "="):
            return argv[:i] + argv[i + 1:], a.split("=", 1)[1]
    return argv, None


def main() -> int:
    """--release (required), --kind, --task-sha256, --session, --max-cpu (required, finite,
    > 0), optional --store and --protocol-sha256; then the meter argv."""
    argv = sys.argv[1:]
    argv, release = _pop(argv, "--release")
    argv, kind = _pop(argv, "--kind")
    argv, task = _pop(argv, "--task-sha256")
    argv, session = _pop(argv, "--session")
    argv, raw_cpu = _pop(argv, "--max-cpu")
    argv, store = _pop(argv, "--store")
    argv, proto = _pop(argv, "--protocol-sha256")
    if release is None:
        print("hwbm_meter: --release is required", file=sys.stderr)
        return 2
    try:
        bound = _check_bound(raw_cpu if raw_cpu is not None else "nan")
    except ValueError:
        print("hwbm_meter: --max-cpu must be given, finite and > 0", file=sys.stderr)
        return 2
    rel = verify_release(release, kind or "A", task or "", session or "", proto)
    out = Path(store or STORE_TEMP)
    try:
        prepare_store(out, rel["worker_session"])
    except C1GateFailure as exc:
        print(f"hwbm_meter: {exc.status}: {exc.reason}", file=sys.stderr)
        return 3
    bind(rel["job_id"], rel["task_sha256"], out, rel["worker_session"], bound)
    if meter.LOCK.exists() and rel["worker_session"] not in meter.LOCK.read_text("utf-8"):
        print("hwbm_meter: RUN.lock identity differs from the release", file=sys.stderr)
        return 3
    if not meter.ACTIVE.exists():
        op_guard.archive_stale(meter.OUT)
    meter.limit_reason = make_limiter(op_marker=meter.OUT / op_guard.MARKER)
    os.environ.update(child_env(rel["job_id"], store=out))
    sys.argv = [sys.argv[0]] + rewrite_argv(argv, bound)
    return meter.main()


if __name__ == "__main__":
    sys.exit(main())
