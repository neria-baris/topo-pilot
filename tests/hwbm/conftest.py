"""tests/hwbm shared fixtures (job 0296, ruling R-0294-1 point 6).

`numcert_table` computes the NUM-CERT table (hwbm_numcert.compute) once per pytest session, so
the full suite inside the J-B1 stage pays for it once. HWBM_NUMCERT_A_EPS=<json file with an
"eps" table> skips the producer run (the same switch as verifier A's file).
"""

from __future__ import annotations  # noqa: I001

import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb  # noqa: E402


@pytest.fixture(scope="session")
def numcert_table() -> dict:
    """The NUM-CERT table {"eps": {stat: bound}, ...}, computed once per session."""
    p = os.environ.get("HWBM_NUMCERT_A_EPS")
    if p:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    nc, jobs = hb("hwbm_numcert"), hb("hwbm_jobs")
    return nc.compute(jobs._model_sets)
