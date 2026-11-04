"""HWBM configuration: constants, margins, seeds, world/model tables, error constructors
(API_CONTRACT.md section 3; design D sections 3, 7.2, 14).

Import puts the reused tool folders on sys.path (insert if absent), exactly as hwsc_config does;
no other module of tools/hwbm edits sys.path. Nothing here opens a store file.
"""

from __future__ import annotations  # noqa: I001

import dataclasses
import sys
from fractions import Fraction
from pathlib import Path
from typing import Final, NoReturn

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
_ORDER = ("hwbm", "hwsg", "hwsu", "hwsc", "hwsb", "hws", "k4b", "c1prime", "c1prime_registry",
          "x4_circle_history", "x4_oracle_profile", "c2_nd", "c2_readout", "x6_stage1")
for _sub in reversed(_ORDER):
    _p = str(REPO / "tools" / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
_src = str(REPO / "src")
if _src not in sys.path:
    sys.path.insert(0, _src)

import hwsg_config  # noqa: E402
import k4b_decoder  # noqa: E402
from c1_records import C1GateFailure  # noqa: E402

SCOPE: Final = "hwbm-v1"
DRY_SCOPE: Final = "hwbm-dry-v1"
MASTERS: Final = {"hist": 621101, "rff": 621102, "placebo": 621103, "valprec": 621104,
                  "endpoint": 621105, "oracle": 621106, "dry": 621191}
RESERVATIONS: Final = ("RES-HWBM-ORACLE", "RES-HWBM-MODEL")
TAU0: Final = 1e-12
M_MARGIN: Final = 0.01
ADEQ: Final = 0.10
A_RAD_MIN: Final = 0.10
A_SPEC_MIN: Final = 0.01
ENT_MIN: Final = 0.50
MODE_MIN: Final = 0.90
POWER: Final = 0.80
DOSE: Final = 0.1
N_PLACEBO: Final = 32
RIDGE_GRID: Final = tuple(k4b_decoder.GRID)
N_FOLDS: Final = 5
ROWS: Final = {"oracle_fit": 8192, "oracle_feas": 8192, "cal": 8192, "val": 4096,
               "test_unit": 8192}
TEST_RUNGS: Final = (8192, 16384, 32768)
REF_ROWS: Final = 64  # Decimal reference rows per role: the 64 lowest sequence IDs (80 digits)
B_END: Final = 20000
B_VAL: Final = 2000
B_ORC: Final = 20000
COND_MAX: Final = 1e8
SIGMA_RATIO_MIN: Final = 1e-6
IDENT_TOL: Final = 1e-10
CFID_MIN: Final = 0.80
SUP_FLOOR: Final = Fraction(1, 20)
SUP_SLACK: Final = Fraction(1, 50)
COV_HIGH: Final = 0.80
COV_LOW: Final = 0.20
DELTA: Final = {"increment": 2 * M_MARGIN, "E1": 0.05, "E_prec": 0.05, "dE": M_MARGIN,
                "A_rad": 0.10, "A_rad_minus_placebo": 0.01, "entropy_agreement": 0.10,
                "mode_retention": 0.05, "coverage": 0.10}
OUTPUT_CAP: Final = 16 * 1024**3
MEMORY_JOB_CAP: Final = 12 * 1024**3  # winjob.JobMemoryLimit, the enforced job-wide cap
MEMORY_PROCESS_RULED: Final = 3 * 1024**3  # design cap per process; checked, not enforced
N_CELLS: Final = 12
N_STATES: Final = 144
D_MODEL: Final = 128

# D section 13 precedence list (highest first); "INVALID" is the first entry.
PRECEDENCE: Final = (
    "INVALID",
    "FAIL_TECHNICAL/IDENTITY", "FAIL_TECHNICAL/ORACLE", "FAIL_TECHNICAL/KNOWN_CASE",
    "FAIL_TECHNICAL/NUMERICAL", "FAIL_TECHNICAL/DETERMINISM", "FAIL_TECHNICAL/LINEAGE",
    "INCONCLUSIVE/AUTHORITY", "INCONCLUSIVE/REGISTRY_INCOMPLETE",
    "INCONCLUSIVE/ORACLE_UNIDENTIFIABLE", "INCONCLUSIVE/ORACLE_INELIGIBLE",
    "INCONCLUSIVE/NOT_LEARNED", "INCONCLUSIVE/CHART_UNAVAILABLE",
    "INCONCLUSIVE/CARRIER_UNIDENTIFIABLE", "INCONCLUSIVE/CARRIER_UNAVAILABLE",
    "INCONCLUSIVE/SUPPORT", "INCONCLUSIVE/PLACEBO_DEGENERATE", "INCONCLUSIVE/UNDERPOWERED",
)
# Statuses the stage drivers also raise that are not in the precedence list proper.
_EXTRA_STATUSES: Final = ("INCONCLUSIVE/NUMERICAL", "INCONCLUSIVE/SUPPORT",
                          "INCONCLUSIVE/RESOURCE", "INCONCLUSIVE/CARRIER_UNAVAILABLE",
                          "NOT_LEARNED", "CHART_UNAVAILABLE", "VOID/WATCHDOG")
STATUSES: Final = frozenset(PRECEDENCE) | frozenset(_EXTRA_STATUSES)

_REGISTERED = ("w*", "lo", "mid")


def world_key(tag: str) -> str:
    """The WorldDef.key of a registered world (w* is hwsg_config.W_STAR); hi and w0 are out."""
    if tag == "w*":
        return str(hwsg_config.W_STAR)
    if tag in ("lo", "mid"):
        return str(hwsg_config.world(tag).key)
    raise ValueError(f"world {tag!r} is out of scope (D section 2)")


@dataclasses.dataclass(frozen=True)
class ModelId:
    world_tag: str
    model_id: int
    seed: int
    step: int = 5000


_WSTAR_SEEDS = (620301, 620302, 620303)


def model_table() -> tuple[ModelId, ...]:
    """The nine step-5000 models: w* 620301-3, lo 620611-3, mid 620621-3 (D section 2)."""
    out = []
    for tag in _REGISTERED:
        seeds = _WSTAR_SEEDS if tag == "w*" else tuple(hwsg_config.world(tag).masters)
        for k, s in enumerate(sorted(int(x) for x in seeds)):
            out.append(ModelId(tag, k, s))
    return tuple(out)


def seed_for(role: str) -> int:
    if role not in MASTERS:
        raise ValueError(f"unknown seed role {role!r}")
    return MASTERS[role]


def hwsus_forbidden(token: str) -> bool:
    """True for names or integers belonging to HWSUS (hwsus-, RES-HWSUS-, 640201-640220,
    649941-649960)."""
    t = str(token).strip()
    low = t.lower()
    if "hwsus-" in low or "res-hwsus-" in low:
        return True
    if t.isdigit():
        v = int(t)
        return 640201 <= v <= 640220 or 649941 <= v <= 649960
    return False


def fail(status: str, reason: str) -> NoReturn:
    if status not in STATUSES:
        raise ValueError(f"status {status!r} is not in the D section 13 precedence list")
    raise C1GateFailure(status, reason)
