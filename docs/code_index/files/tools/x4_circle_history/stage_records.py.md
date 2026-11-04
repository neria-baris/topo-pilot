# `tools/x4_circle_history/stage_records.py`

- Source: [tools/x4_circle_history/stage_records.py](../../../../../tools/x4_circle_history/stage_records.py)
- Kind: python
- Lines: 157

## Module docstring

> Gate and stage records for runner.py (API.md spec v2.4 items 1 and 8; builder-tested).

## Imports

### Internal (repo files)

- `from errors import Invalid, JoinError, Unresolved` -> [tools/x4_circle_history/errors.py](errors.py.md) (line 18, via same directory)

### External (third-party)

- `numpy` (lines 17)

### Standard library

- `__future__` (lines 10)
- `hashlib` (lines 12)
- `json` (lines 13)
- `pathlib` (lines 15)
- `time` (lines 14)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/c1prime/test_a_chart.py](../../tests/c1prime/test_a_chart.py.md) (line 38, import)
- [tests/c1prime/test_a_chart_exceptions.py](../../tests/c1prime/test_a_chart_exceptions.py.md) (line 34, import)
- [tests/c1prime/test_a_exceptions.py](../../tests/c1prime/test_a_exceptions.py.md) (line 36, import)
- [tests/c1prime/test_a_gates.py](../../tests/c1prime/test_a_gates.py.md) (line 25, import)
- [tests/c2_readout/test_b_lineage.py](../../tests/c2_readout/test_b_lineage.py.md) (line 27, import)
- [tests/c2_readout/test_b_policy.py](../../tests/c2_readout/test_b_policy.py.md) (line 28, import)
- [tests/circle_history/test_builder_e2e.py](../../tests/circle_history/test_builder_e2e.py.md) (line 27, import)
- [tests/circle_history/test_builder_v24_stages.py](../../tests/circle_history/test_builder_v24_stages.py.md) (line 20, import)
- [tests/hws/test_b_records.py](../../tests/hws/test_b_records.py.md) (line 38, import)
- [tests/hwsc/test_b_records.py](../../tests/hwsc/test_b_records.py.md) (line 38, import)
- [tests/hwsc/test_b_train_hold.py](../../tests/hwsc/test_b_train_hold.py.md) (line 37, import)
- [tests/hwsc/test_r_0187_e1_release_and_gate_files.py](../../tests/hwsc/test_r_0187_e1_release_and_gate_files.py.md) (line 21, import)
- [tests/hwsd/test_b_util.py](../../tests/hwsd/test_b_util.py.md) (line 36, import)
- [tests/hwsg/test_b_registry.py](../../tests/hwsg/test_b_registry.py.md) (line 138, dynamic)
- [tests/hwsg/test_impl_review.py](../../tests/hwsg/test_impl_review.py.md) (line 20, import)
- [tools/c1prime/c1_driver.py](../c1prime/c1_driver.py.md) (line 21, import)
- [tools/c1prime/c1_driver_cal.py](../c1prime/c1_driver_cal.py.md) (line 19, import)
- [tools/c1prime/c1_driver_fresh.py](../c1prime/c1_driver_fresh.py.md) (line 20, import)
- [tools/c1prime/c1_driver_late.py](../c1prime/c1_driver_late.py.md) (line 21, import)
- [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 12, import)
- [tools/c2_nd/nd_driver.py](../c2_nd/nd_driver.py.md) (line 26, import)
- [tools/c2_nd/nd_registry.py](../c2_nd/nd_registry.py.md) (line 29, import)
- [tools/c2_nd/nd_stage_base.py](../c2_nd/nd_stage_base.py.md) (line 28, import)
- [tools/c2_readout/c2_driver.py](../c2_readout/c2_driver.py.md) (line 24, import)
- [tools/c2_readout/c2_registry.py](../c2_readout/c2_registry.py.md) (line 27, import)
- [tools/c2_readout/c2_stage_base.py](../c2_readout/c2_stage_base.py.md) (line 31, import)
- [tools/hwbm/hwbm_real.py](../hwbm/hwbm_real.py.md) (line 36, import)
- [tools/hws/hws_driver.py](../hws/hws_driver.py.md) (line 22, import)
- [tools/hws/hws_dry.py](../hws/hws_dry.py.md) (line 22, import)
- [tools/hws/hws_known.py](../hws/hws_known.py.md) (line 25, import)
- [tools/hws/hws_records.py](../hws/hws_records.py.md) (line 25, import)
- [tools/hwsb/hwsb_data.py](../hwsb/hwsb_data.py.md) (line 19, import)
- [tools/hwsb/hwsb_driver.py](../hwsb/hwsb_driver.py.md) (line 22, import)
- [tools/hwsb/hwsb_dry.py](../hwsb/hwsb_dry.py.md) (line 29, import)
- [tools/hwsb/hwsb_dry2.py](../hwsb/hwsb_dry2.py.md) (line 28, import)
- [tools/hwsb/hwsb_kb.py](../hwsb/hwsb_kb.py.md) (line 16, import)
- [tools/hwsb/hwsb_known.py](../hwsb/hwsb_known.py.md) (line 22, import)
- [tools/hwsb/hwsb_records.py](../hwsb/hwsb_records.py.md) (line 19, import)
- [tools/hwsb/hwsb_registry.py](../hwsb/hwsb_registry.py.md) (line 18, import)
- [tools/hwsb/hwsb_stages.py](../hwsb/hwsb_stages.py.md) (line 25, import)
- [tools/hwsb/hwsb_train.py](../hwsb/hwsb_train.py.md) (line 17, import)
- [tools/hwsc/hwsc_data.py](../hwsc/hwsc_data.py.md) (line 21, import)
- [tools/hwsc/hwsc_driver.py](../hwsc/hwsc_driver.py.md) (line 22, import)
- [tools/hwsc/hwsc_dry.py](../hwsc/hwsc_dry.py.md) (line 31, import)
- [tools/hwsc/hwsc_dry2.py](../hwsc/hwsc_dry2.py.md) (line 21, import)
- [tools/hwsc/hwsc_dry3.py](../hwsc/hwsc_dry3.py.md) (line 23, import)
- [tools/hwsc/hwsc_drystore.py](../hwsc/hwsc_drystore.py.md) (line 18, import)
- [tools/hwsc/hwsc_gates.py](../hwsc/hwsc_gates.py.md) (line 23, import)
- [tools/hwsc/hwsc_jobs.py](../hwsc/hwsc_jobs.py.md) (line 21, import)
- [tools/hwsc/hwsc_known.py](../hwsc/hwsc_known.py.md) (line 26, import)
- [tools/hwsc/hwsc_records.py](../hwsc/hwsc_records.py.md) (line 25, import)
- [tools/hwsc/hwsc_registry.py](../hwsc/hwsc_registry.py.md) (line 19, import)
- [tools/hwsc/hwsc_registry_build.py](../hwsc/hwsc_registry_build.py.md) (line 18, import)
- [tools/hwsc/hwsc_scratch.py](../hwsc/hwsc_scratch.py.md) (line 13, import)
- [tools/hwsd/hwsd_data.py](../hwsd/hwsd_data.py.md) (line 28, import)
- [tools/hwsd/hwsd_driver.py](../hwsd/hwsd_driver.py.md) (line 24, import)
- [tools/hwsd/hwsd_dry.py](../hwsd/hwsd_dry.py.md) (line 33, import)
- [tools/hwsd/hwsd_dry2.py](../hwsd/hwsd_dry2.py.md) (line 22, import)
- [tools/hwsd/hwsd_dry3.py](../hwsd/hwsd_dry3.py.md) (line 304, import)
- [tools/hwsd/hwsd_jobs.py](../hwsd/hwsd_jobs.py.md) (line 28, import)
- [tools/hwsd/hwsd_known.py](../hwsd/hwsd_known.py.md) (line 30, import)
- [tools/hwsd/hwsd_known2.py](../hwsd/hwsd_known2.py.md) (line 27, import)
- [tools/hwsd/hwsd_readers.py](../hwsd/hwsd_readers.py.md) (line 17, import)
- [tools/hwsd/hwsd_records.py](../hwsd/hwsd_records.py.md) (line 20, import)
- [tools/hwsd/hwsd_registry.py](../hwsd/hwsd_registry.py.md) (line 22, import)
- [tools/hwsd/hwsd_score.py](../hwsd/hwsd_score.py.md) (line 24, import)
- [tools/hwsd/hwsd_summary.py](../hwsd/hwsd_summary.py.md) (line 22, import)
- [tools/hwsg/hwsg_cross.py](../hwsg/hwsg_cross.py.md) (line 13, import)
- [tools/hwsg/hwsg_dry2.py](../hwsg/hwsg_dry2.py.md) (line 21, import)
- [tools/hwsg/hwsg_handoff.py](../hwsg/hwsg_handoff.py.md) (line 12, import)
- [tools/hwsg/hwsg_jobs.py](../hwsg/hwsg_jobs.py.md) (line 30, import)
- [tools/hwsg/hwsg_known.py](../hwsg/hwsg_known.py.md) (line 24, import)
- [tools/hwsg/hwsg_oracle.py](../hwsg/hwsg_oracle.py.md) (line 23, import)
- [tools/hwsg/hwsg_ratio.py](../hwsg/hwsg_ratio.py.md) (line 12, import)
- [tools/hwsg/hwsg_records.py](../hwsg/hwsg_records.py.md) (line 19, import)
- [tools/hwsg/hwsg_registry.py](../hwsg/hwsg_registry.py.md) (line 23, import)
- [tools/hwsg/hwsg_train.py](../hwsg/hwsg_train.py.md) (line 20, import)
- [tools/hwsu/hwsu_driver_of.py](../hwsu/hwsu_driver_of.py.md) (line 14, import)
- [tools/hwsu/hwsu_dry.py](../hwsu/hwsu_dry.py.md) (line 24, import)
- [tools/hwsu/hwsu_dry_b.py](../hwsu/hwsu_dry_b.py.md) (line 19, import)
- [tools/hwsu/hwsu_freeze.py](../hwsu/hwsu_freeze.py.md) (line 15, import)
- [tools/hwsu/hwsu_of.py](../hwsu/hwsu_of.py.md) (line 28, import)
- [tools/hwsu/hwsu_records.py](../hwsu/hwsu_records.py.md) (line 21, import)
- [tools/hwsu/hwsu_resv.py](../hwsu/hwsu_resv.py.md) (line 15, import)
- [tools/hwsu/hwsu_seed.py](../hwsu/hwsu_seed.py.md) (line 14, import)
- [tools/hwsu/u2/hwsu_decide.py](../hwsu/u2/hwsu_decide.py.md) (line 22, import)
- [tools/hwsu/u2/hwsu_driver.py](../hwsu/u2/hwsu_driver.py.md) (line 30, import)
- [tools/hwsu/u2/hwsu_dry2.py](../hwsu/u2/hwsu_dry2.py.md) (line 35, import)
- [tools/hwsu/u2/hwsu_dry2b.py](../hwsu/u2/hwsu_dry2b.py.md) (line 25, import)
- [tools/hwsu/u2/hwsu_dry2c.py](../hwsu/u2/hwsu_dry2c.py.md) (line 27, import)
- [tools/hwsu/u2/hwsu_dry2d.py](../hwsu/u2/hwsu_dry2d.py.md) (line 24, import)
- [tools/hwsu/u2/hwsu_e2.py](../hwsu/u2/hwsu_e2.py.md) (line 28, import)
- [tools/hwsu/u2/hwsu_gates.py](../hwsu/u2/hwsu_gates.py.md) (line 32, import)
- [tools/hwsu/u2/hwsu_known.py](../hwsu/u2/hwsu_known.py.md) (line 28, import)
- [tools/hwsu/u2/hwsu_model.py](../hwsu/u2/hwsu_model.py.md) (line 22, import)
- [tools/hwsu/u2/hwsu_registry.py](../hwsu/u2/hwsu_registry.py.md) (line 29, import)
- [tools/hwsu/u2/hwsu_regsrc.py](../hwsu/u2/hwsu_regsrc.py.md) (line 20, import)
- [tools/k4b/k4b_charts.py](../k4b/k4b_charts.py.md) (line 17, import)
- [tools/k4b/k4b_driver.py](../k4b/k4b_driver.py.md) (line 26, import)
- [tools/k4b/k4b_fresh.py](../k4b/k4b_fresh.py.md) (line 27, import)
- [tools/k4b/k4b_registry.py](../k4b/k4b_registry.py.md) (line 20, import)
- [tools/k4b/k4b_release.py](../k4b/k4b_release.py.md) (line 19, import)
- [tools/x4_circle_history/precision_stage.py](precision_stage.py.md) (line 18, import)
- [tools/x4_circle_history/runner.py](runner.py.md) (line 29, import)
- [tools/x4_circle_history/runner.py](runner.py.md) (line 31, import)

## Top-level constants

- `PREREQUISITE`

## Classes and functions

- **class `StageRefused(RuntimeError)`** [L23-24] - Out-of-order, repeated or integrity-failed stage invocation (no gate record).
- **function `_utc`** [L27-28]: `def _utc() -> str`
- **function `sha256`** [L31-32]: `def sha256(path: Path) -> str`
- **function `write_new`** [L35-37]: `def write_new(path: Path, obj) -> None`
- **function `save_npz`** [L40-42]: `def save_npz(path: Path, **arrays) -> None`
- **function `_lines`** [L45-48]: `def _lines(path: Path) -> list`
- **function `gates_so_far`** [L51-52]: `def gates_so_far(out: Path) -> list`
- **function `stages_so_far`** [L55-56]: `def stages_so_far(out: Path) -> list`
- **function `_append`** [L59-61]: `def _append(path: Path, entry: dict) -> None`
- **function `record_gate`** [L64-67]: `def record_gate(out: Path, gate: str, status: str, **details) -> str`
- **function `run_gate`** [L70-79]: `def run_gate(out: Path, gate: str, fn)` - Invalid/JoinError -> FAIL_TECHNICAL; Unresolved -> INCONCLUSIVE (spec v2.4 item 1).
- **function `refuse`** [L82-93]: `def refuse(out: Path, stage: str, reason: str, integrity: bool = False)`
- **function `_check_prerequisite`** [L96-119]: `def _check_prerequisite(out: Path, stage: str, models, stages: list, gates: list) -> None`
- **function `begin`** [L122-136]: `def begin(out: Path, stage: str, models) -> None` - Refuse a repeated, out-of-order or integrity-failed invocation; else record STARTED.
- **function `complete`** [L139-150]: `def complete(out: Path, stage: str, files, outcome: str = 'done') -> None`
- **function `attempts_without_completion`** [L153-157]: `def attempts_without_completion(out: Path) -> list`

