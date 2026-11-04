# `tools/hwbm/hwbm_meter.py`

- Source: [tools/hwbm/hwbm_meter.py](../../../../../tools/hwbm/hwbm_meter.py)
- Kind: python
- Lines: 187

## Module docstring

> HWBM meter adapter (versioned, RC-10; API_CONTRACT.md section 16; design D section 14).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 20, via same directory)
- `import k4b_meter_bind` -> [tools/k4b/k4b_meter_bind.py](../k4b/k4b_meter_bind.py.md) (line 23, via unique basename)
- `import k4b_release` -> [tools/k4b/k4b_release.py](../k4b/k4b_release.py.md) (line 24, via unique basename)
- `import meter` -> [tools/x4_oracle_profile/meter.py](../x4_oracle_profile/meter.py.md) (line 25, via unique basename)
- `import op_guard` -> [tools/x4_circle_history/op_guard.py](../x4_circle_history/op_guard.py.md) (line 26, via unique basename)
- `import winjob` -> [tools/x4_oracle_profile/winjob.py](../x4_oracle_profile/winjob.py.md) (line 27, via unique basename)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 28, via unique basename)

### External (third-party)

- none

### Standard library

- `__future__` (lines 10)
- `argparse` (lines 12)
- `json` (lines 13)
- `math` (lines 14)
- `os` (lines 15)
- `pathlib` (lines 18)
- `sys` (lines 16)
- `time` (lines 17)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_b_meter.py](../../tests/hwbm/test_b_meter.py.md) (line 22, import)
- [tools/hwbm/hwbm_dry.py](hwbm_dry.py.md) (line 21, import)

## Top-level constants

- `ADAPTER_VERSION`
- `INF`
- `OUTPUT_CAP`
- `STAGE_ALIAS`
- `STORE_TEMP`
- `WATCHDOG_S`

## Classes and functions

- **function `_check_bound`** [L40-44]: `def _check_bound(max_cpu: float) -> float`
- **function `rewrite_argv`** [L47-66]: `def rewrite_argv(argv: list, max_cpu: float) -> list` - Drop every --max-cpu/--max-wall (both forms) and insert the finite CPU bound and an
- **function `watchdog_for`** [L69-79]: `def watchdog_for(stage: str, n_star: int | None = None, world_count: int = 3) -> float` - D 14 per-attempt bound (per world for E1/E2; world_count is accepted for the registered
- **function `bind`** [L82-87]: `def bind(job_id, task_sha256, out, worker_session, max_cpu: float) -> dict`
- **function `effective_args`** [L90-97]: `def effective_args(argv: list, max_cpu: float) -> argparse.Namespace` - The meter's own parse of the rewritten argv (meter.parse semantics).
- **function `classify_stop`** [L100-103]: `def classify_stop(reason: str, state: str) -> str`
- **function `make_limiter`** [L106-107]: `def make_limiter(op_marker, disk=k4b_meter_bind.disk_reason, legacy=None, clock=time.time)`
- **function `child_env`** [L110-116]: `def child_env(job, store, base=None) -> dict`
- **function `verify_release`** [L119-141]: `def verify_release(path, kind, task_sha256, session, protocol_sha256=None) -> dict` - k4b_release.verify_release; with protocol_sha256 given, that value replaces the K4b
- **function `_pop`** [L144-150]: `def _pop(argv, flag)`
- **function `main`** [L153-183]: `def main() -> int` - --release (required), --kind, --task-sha256, --session, --max-cpu (required, finite,

