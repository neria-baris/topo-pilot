# `tests/hwbm/test_x_export_scope.py`

- Source: [tests/hwbm/test_x_export_scope.py](../../../../../tests/hwbm/test_x_export_scope.py)
- Kind: python
- Lines: 161

## Module docstring

> Job 0316: J-1 (EXPORT reads only a finished E2), J-2 (worlds attempted), J-3 (H2F isolation),
> J-4 (decision inputs in the record), J-5 (worlds failed in E2). Dry data, real stage drivers.

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate, seal_e2` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 16, via same directory)

### External (third-party)

- `numpy` (lines 12)
- `pytest` (lines 13)

### Standard library

- `__future__` (lines 4)
- `dataclasses` (lines 6)
- `json` (lines 7)
- `pathlib` (lines 10)
- `sys` (lines 8)
- `types` (lines 9)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 15: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- `FAIL`

## Classes and functions

- **function `_gate`** [L21-29]: `def _gate(*bad)`
- **function `_env`** [L32-35]: `def _env(gates)`
- **function `_stage`** [L38-42]: `def _stage(stage, store, env, suffix='', **release)`
- **function `runs`** [L46-53]: `def runs(tmp_path_factory)` decorators: @pytest.fixture(scope='module') - E1 drops mid; E2 attempt 'x' loses both remaining worlds; attempt 'r' loses only lo.
- **test `test_j2_no_world_left_in_e2_is_a_declared_failure`** [L56-60]: `def test_j2_no_world_left_in_e2_is_a_declared_failure(runs)`
- **test `test_j5_a_world_failed_in_e2_gets_failed_records_listed_in_the_stage_record`** [L63-75]: `def test_j5_a_world_failed_in_e2_gets_failed_records_listed_in_the_stage_record(runs)`
- **test `test_j5_does_not_overwrite_an_existing_record`** [L78-80]: `def test_j5_does_not_overwrite_an_existing_record(runs)`
- **test `test_j4_the_outcome_keeps_what_the_decision_used`** [L83-88]: `def test_j4_the_outcome_keeps_what_the_decision_used(runs)`
- **function `_dir`** [L92-98]: `def _dir(tmp_path, n=2)`
- **function `_export`** [L101-103]: `def _export(tmp_path)`
- **test `test_j1_a_finished_e2_is_exported`** [L106-108]: `def test_j1_a_finished_e2_is_exported(tmp_path)`
- **test `test_j1_outcomes_beside_a_failure_record_are_refused`** [L111-115]: `def test_j1_outcomes_beside_a_failure_record_are_refused(tmp_path)`
- **test `test_j1_no_stage_record_is_refused`** [L118-120]: `def test_j1_no_stage_record_is_refused(tmp_path)`
- **test `test_j1_a_tampered_or_unlisted_or_missing_file_is_refused`** [L123-133]: `def test_j1_a_tampered_or_unlisted_or_missing_file_is_refused(tmp_path)`
- **test `test_j3_h2f_failure_of_one_world_does_not_fail_the_others`** [L137-161]: `def test_j3_h2f_failure_of_one_world_does_not_fail_the_others(tmp_path, monkeypatch)`

