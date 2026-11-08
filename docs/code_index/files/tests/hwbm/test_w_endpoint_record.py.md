# `tests/hwbm/test_w_endpoint_record.py`

- Source: [tests/hwbm/test_w_endpoint_record.py](../../../../../tests/hwbm/test_w_endpoint_record.py)
- Kind: python
- Lines: 190

## Module docstring

> Job 0315: H-1 (the endpoint record keeps its numbers), H-2 (E2 honours E1's failures), H-3
> (report-only failures cannot lose the endpoint), H-4 (e1_suffix), H-5 (e2_suffix). Dry data, real
> stage drivers, temp stores only.

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate, seal_e2` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 17, via same directory)
- `from test_j_prelaunch import _fail_for, _two_world_env` -> [tests/hwbm/test_j_prelaunch.py](test_j_prelaunch.py.md) (line 18, via same directory)
- `from test_v_amendment1 import _rows, _run` -> [tests/hwbm/test_v_amendment1.py](test_v_amendment1.py.md) (line 19, via same directory)

### External (third-party)

- `numpy` (lines 13)
- `pytest` (lines 14)

### Standard library

- `__future__` (lines 5)
- `dataclasses` (lines 7)
- `json` (lines 8)
- `pathlib` (lines 10)
- `sys` (lines 9)
- `types` (lines 11)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 16: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- `KEYS`

## Classes and functions

- **function `_stage`** [L25-28]: `def _stage(dry, stage, store, env, **release)`
- **function `chain`** [L32-42]: `def chain(tmp_path_factory)` decorators: @pytest.fixture(scope='module') - Two worlds, 'lo' dropped in E1 (H2 lineage), model 1 of w* NOT_LEARNED; E1 -> E2 -> export.
- **function `_out`** [L45-47]: `def _out(store)`
- **test `test_e1_p1_lists_reached_and_not_reached_with_statuses_only`** [L50-58]: `def test_e1_p1_lists_reached_and_not_reached_with_statuses_only(chain)`
- **test `test_e2_draws_no_test_rows_for_unreached_worlds_and_writes_failed_records`** [L61-72]: `def test_e2_draws_no_test_rows_for_unreached_worlds_and_writes_failed_records(chain)`
- **test `test_the_real_outcome_keeps_its_numbers`** [L75-86]: `def test_the_real_outcome_keeps_its_numbers(chain)`
- **test `test_failed_models_stay_in_the_denominator_and_block_claims`** [L89-97]: `def test_failed_models_stay_in_the_denominator_and_block_claims(chain)`
- **test `test_a_failed_record_is_failed_in_a_3_of_3_world`** [L100-113]: `def test_a_failed_record_is_failed_in_a_3_of_3_world(tmp_path)`
- **test `test_guard_refuses_an_outcome_for_a_model_e1_did_not_reach`** [L116-121]: `def test_guard_refuses_an_outcome_for_a_model_e1_did_not_reach()`
- **function `_nd_env`** [L124-127]: `def _nd_env()`
- **test `test_e2_outside_dry_needs_e1_suffix_and_reached`** [L130-144]: `def test_e2_outside_dry_needs_e1_suffix_and_reached(tmp_path)`
- **test `test_report_only_failure_cannot_lose_the_endpoint`** [L149-162]: `def test_report_only_failure_cannot_lose_the_endpoint(monkeypatch, where)` decorators: @pytest.mark.parametrize('where', ['build', 'theta', 'finish'])
- **test `test_export_reads_the_release_named_e2_directory_and_requires_outcomes`** [L166-178]: `def test_export_reads_the_release_named_e2_directory_and_requires_outcomes(tmp_path)`
- **test `test_export_outside_dry_needs_e2_suffix_and_the_release_key_is_required`** [L181-190]: `def test_export_outside_dry_needs_e2_suffix_and_the_release_key_is_required()`

