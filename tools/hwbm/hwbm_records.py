"""HWBM stage records: the stage context, atomic JSON, hashes, stage directory and the gate log
(split out of hwbm_jobs to keep every module within 400 lines; no behaviour change)."""

from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path


@dataclasses.dataclass(frozen=True)
class StageContext:
    job_id: str
    stage: str
    store: Path
    release: dict
    worker_session: str
    dry: bool
    attempt_suffix: str
    policy: object
    ledger_label: str
    max_cpu: float


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def atomic_json(path: Path, obj) -> None:
    tmp = Path(str(path) + ".tmp")
    tmp.write_bytes((json.dumps(obj, sort_keys=True, indent=1, default=float) + "\n").encode())
    os.replace(tmp, path)


def sha256_file(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def stage_dir(ctx: StageContext) -> Path:
    name = ctx.stage + (f"_{ctx.attempt_suffix}" if ctx.attempt_suffix else "")
    return ctx.store / "stages" / name


class Gates:
    """One gates.jsonl line per gate (append, flushed at once)."""

    def __init__(self, ctx: StageContext, out: Path):
        self.ctx, self.path, self.names, self.t0 = ctx, out / "gates.jsonl", [], time.process_time()
        self.last = None  # (gate, status, outcome, scope) of the latest line

    def add(self, gate, status="PASS", outcome=None, world=None, model=None, scope="all",
            values=None, inputs=None):
        rec = {"gate": gate, "job": self.ctx.job_id, "stage": self.ctx.stage,
               "attempt_suffix": self.ctx.attempt_suffix, "world": world, "model": model,
               "status": status, "outcome": outcome, "scope": scope, "values": values or {},
               "inputs_sha256": inputs or {}, "cpu_s": time.process_time() - self.t0,
               "ts_utc": _now()}
        with self.path.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(rec, sort_keys=True, default=float) + "\n")
        self.names.append(gate)
        self.last = (gate, status, outcome, scope)
