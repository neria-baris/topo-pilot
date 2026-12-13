# `tests/hwbm/test_g_release.py`

- Source: [tests/hwbm/test_g_release.py](../../../../../tests/hwbm/test_g_release.py)
- Kind: python
- Lines: 148

## Module docstring

> Job 0281 tests: release schema hwbm-release-v1, registry loading from release paths, stage
> records that carry the built registry paths, and the Decimal reference rows. Stubbed or
> synthetic only: no payload.npz or state.pt is opened, loaded or hashed.

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 16, via same directory)
- `from test_e_gates import _g0_release` -> [tests/hwbm/test_e_gates.py](test_e_gates.py.md) (line 17, via same directory)

### External (third-party)

- `numpy` (lines 12)
- `pytest` (lines 13)

### Standard library

- `__future__` (lines 5)
- `hashlib` (lines 7)
- `inspect` (lines 144)
- `json` (lines 8)
- `pathlib` (lines 10)
- `sys` (lines 9)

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

- none

## Classes and functions

- **function `_release`** [L20-21]: `def _release(tmp_path, **kw)`
- **test `test_validator_accepts_a_complete_release_for_each_stage`** [L25-33]: `def test_validator_accepts_a_complete_release_for_each_stage(tmp_path)`
- **test `test_validator_refuses_each_missing_key`** [L39-43]: `def test_validator_refuses_each_missing_key(tmp_path, key)` decorators: @pytest.mark.parametrize('key', ['schema', 'addenda', 'freeze_path', 'freeze_sha256', 'protocol_sha256', 'kreg1_path', 'kreg1_sha256', 'kreg1_certificate', 'worker_session', 'attempt_suffix'])
- **test `test_validator_refuses_bad_schema_addenda_paths_and_suffix`** [L46-56]: `def test_validator_refuses_bad_schema_addenda_paths_and_suffix(tmp_path)`
- **test `test_g0_runs_the_validator_first`** [L59-61]: `def test_g0_runs_the_validator_first(tmp_path)`
- **function `_write_registry`** [L65-74]: `def _write_registry(store, name, version, digests, seqs, cert='cert')`
- **test `test_registry_loads_exactly_the_release_path_whatever_the_directory_name`** [L77-94]: `def test_registry_loads_exactly_the_release_path_whatever_the_directory_name(tmp_path)`
- **test `test_real_env_records_the_built_registry_path_and_hash`** [L97-114]: `def test_real_env_records_the_built_registry_path_and_hash(tmp_path, monkeypatch)`
- **test `test_stage_record_carries_the_registry_reference`** [L117-124]: `def test_stage_record_carries_the_registry_reference(tmp_path)`
- **test `test_decimal_reference_rows_agree_with_the_float_oracle_within_2e_12`** [L128-140]: `def test_decimal_reference_rows_agree_with_the_float_oracle_within_2e_12()`
- **test `test_decimal_reference_is_the_eighty_digit_c1_reference`** [L143-148]: `def test_decimal_reference_is_the_eighty_digit_c1_reference()`

