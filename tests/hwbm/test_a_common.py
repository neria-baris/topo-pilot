"""Author A shared helpers (job 0271): path setup and lazy module import."""

from __future__ import annotations  # noqa: I001

import importlib
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
for _d in ("hwbm", "c1prime", "k4b", "hws", "hwsb", "hwsc", "hwsg", "c2_readout"):
    _p = str(REPO / "tools" / _d)
    if _p not in sys.path:
        sys.path.insert(0, _p)


def hb(name: str):
    """Import tools/hwbm/<name>; a missing module is a test failure (not a skip)."""
    return importlib.import_module(name)


class raises_gate:  # noqa: N801
    """Context manager: expects C1GateFailure whose status starts with the prefix."""

    def __init__(self, prefix: str):
        self.prefix = prefix

    def __enter__(self):
        return self

    def __exit__(self, et, ev, tb):
        if et is None:
            pytest.fail("expected C1GateFailure " + self.prefix)
        exc = importlib.import_module("c1_records").C1GateFailure
        if not issubclass(et, exc):
            return False
        assert str(ev.status).startswith(self.prefix), ev.status
        return True


def seal_e2(d: Path, *, extra: dict | None = None) -> None:
    """Write the STAGE_COMPLETE.json an EXPORT test needs for a hand-made E2 directory (J-1)."""
    import hashlib
    import json

    outs = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(d.glob("outcome_*.json"))}
    (d / "STAGE_COMPLETE.json").write_text(json.dumps({"outputs": {**outs, **(extra or {})}}), "utf-8")
