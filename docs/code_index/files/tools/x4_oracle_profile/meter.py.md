# `tools/x4_oracle_profile/meter.py`

- Source: [tools/x4_oracle_profile/meter.py](../../../../../tools/x4_oracle_profile/meter.py)
- Kind: python
- Lines: 355

## Module docstring

> CPU-metering supervisor for job 0014 (standard library only; Windows Job Objects).

## Imports

### Internal (repo files)

- `import controls` -> [tools/x4_oracle_profile/controls.py](controls.py.md) (line 28, via same directory)
- `from winjob import CREATE_SUSPENDED, JOB_ACCOUNTING, JOB_EXTENDED, BasicAccounting, ExtendedLimit, MeterError, _check, _query, job_cpu, job_peak_working_set, k32, make_job, ntdll, own_cpu_s, process_cpu_s, terminate_and_drain, wt` -> [tools/x4_oracle_profile/winjob.py](winjob.py.md) (line 29, via same directory)

### External (third-party)

- none

### Standard library

- `__future__` (lines 16)
- `argparse` (lines 18)
- `json` (lines 19)
- `os` (lines 20)
- `pathlib` (lines 24)
- `subprocess` (lines 21)
- `sys` (lines 22)
- `time` (lines 23)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 26: `str(Path(__file__).resolve().parent)` -> `tools/x4_oracle_profile`

## Imported by

- [tests/c1prime/test_a_release_meter.py](../../tests/c1prime/test_a_release_meter.py.md) (line 37, import)
- [tests/hwbm/test_b_meter.py](../../tests/hwbm/test_b_meter.py.md) (line 26, import)
- [tests/hws/test_b_records.py](../../tests/hws/test_b_records.py.md) (line 36, import)
- [tests/hwsb/test_b_meter_law.py](../../tests/hwsb/test_b_meter_law.py.md) (line 28, import)
- [tests/hwsc/test_b_guard_meter.py](../../tests/hwsc/test_b_guard_meter.py.md) (line 34, import)
- [tests/hwsc/test_r_0192_output_cap.py](../../tests/hwsc/test_r_0192_output_cap.py.md) (line 17, import)
- [tests/hwsd/test_b_records_meter.py](../../tests/hwsd/test_b_records_meter.py.md) (line 27, import)
- [tests/hwsu/test_b_of_meter.py](../../tests/hwsu/test_b_of_meter.py.md) (line 21, import)
- [tests/hwsu/test_b_u2_records.py](../../tests/hwsu/test_b_u2_records.py.md) (line 222, import)
- [tests/k4b/test_b_meter.py](../../tests/k4b/test_b_meter.py.md) (line 28, import)
- [tools/c1prime/c1_meter_bind.py](../c1prime/c1_meter_bind.py.md) (line 28, import)
- [tools/c2_nd/store_template/nd_meter_bind.py](../c2_nd/store_template/nd_meter_bind.py.md) (line 66, import)
- [tools/hwbm/hwbm_meter.py](../hwbm/hwbm_meter.py.md) (line 25, import)
- [tools/hws/hws_dry.py](../hws/hws_dry.py.md) (line 172, import)
- [tools/hws/hws_meter_bind.py](../hws/hws_meter_bind.py.md) (line 16, import)
- [tools/hwsb/hwsb_meter_bind.py](../hwsb/hwsb_meter_bind.py.md) (line 17, import)
- [tools/hwsc/hwsc_dry3.py](../hwsc/hwsc_dry3.py.md) (line 21, import)
- [tools/hwsc/hwsc_meter_bind.py](../hwsc/hwsc_meter_bind.py.md) (line 18, import)
- [tools/hwsd/hwsd_dry3.py](../hwsd/hwsd_dry3.py.md) (line 30, import)
- [tools/hwsd/hwsd_meter_bind.py](../hwsd/hwsd_meter_bind.py.md) (line 17, import)
- [tools/hwsu/hwsu_meter_bind.py](../hwsu/hwsu_meter_bind.py.md) (line 11, import)
- [tools/hwsu/u2/hwsu_driver.py](../hwsu/u2/hwsu_driver.py.md) (line 28, import)
- [tools/k4b/k4b_meter_bind.py](../k4b/k4b_meter_bind.py.md) (line 19, import)
- [tools/x4_circle_history/meter_bind.py](../x4_circle_history/meter_bind.py.md) (line 48, import)

## Top-level constants

- `ACTIVE`
- `EMERGENCY`
- `FAULTS`
- `LEDGER`
- `LOCK`
- `LOG_DIR`
- `OUT`
- `OUTPUT_CAP`
- `TAIL_ALLOWANCE_S`
- `THREAD_VARS`
- `WORKER_SESSION`

## Classes and functions

- **function `output_bytes`** [L69-70]: `def output_bytes() -> int`
- **function `atomic_json`** [L73-78]: `def atomic_json(path: Path, obj) -> None`
- **function `limit_reason`** [L81-94]: `def limit_reason(ledger, child, args, active_wall, polls, mailboxes) -> tuple` - (kill reason or None, control state). HOLD never kills; STOP/INVALID always do.
- **function `_launch`** [L97-111]: `def _launch(cmd, out, err, job, state, fault)`
- **function `supervise`** [L114-170]: `def supervise(cmd, args, ledger, state, mailboxes) -> dict` - Run cmd in the job; return only after the job has NO active process.
- **function `error_entry`** [L173-190]: `def error_entry(base, exc, state) -> dict`
- **function `finalise`** [L193-227]: `def finalise(ledger: dict, index: int, entry: dict, fault: str | None) -> None`
- **function `load_ledger`** [L230-234]: `def load_ledger() -> dict`
- **function `lock_refusal`** [L237-252]: `def lock_refusal(args) -> str | None` - Reason to refuse (charged as a REFUSED entry), or None.
- **function `parse`** [L255-278]: `def parse() -> argparse.Namespace`
- **function `main`** [L281-351]: `def main() -> int`

