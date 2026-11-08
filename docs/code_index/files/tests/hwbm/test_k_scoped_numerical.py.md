# `tests/hwbm/test_k_scoped_numerical.py`

- Source: [tests/hwbm/test_k_scoped_numerical.py](../../../../../tests/hwbm/test_k_scoped_numerical.py)
- Kind: python
- Lines: 159

## Module docstring

> Job 0293 tests: NUM-CERT attempt suffix (OQ-4) and family-scoped numerical failure (OQ-5).

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 13, via same directory)

### External (third-party)

- `pytest` (lines 10)

### Standard library

- `__future__` (lines 3)
- `hashlib` (lines 5)
- `json` (lines 6)
- `pathlib` (lines 8)
- `sys` (lines 7)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 12: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- `CERT`

## Classes and functions

- **function `_ctx`** [L18-21]: `def _ctx(store, stage, suffix='', n=None)`
- **test `test_jb1_writer_and_loader_use_the_attempt_directory`** [L26-38]: `def test_jb1_writer_and_loader_use_the_attempt_directory(tmp_path, suffix)` decorators: @pytest.mark.parametrize('suffix', ['', 'GATES'])
- **test `test_loader_checks_the_record_of_its_own_attempt`** [L41-54]: `def test_loader_checks_the_record_of_its_own_attempt(tmp_path)`
- **test `test_a_missing_statistic_is_nobound_but_a_missing_table_is_not`** [L58-70]: `def test_a_missing_statistic_is_nobound_but_a_missing_table_is_not()`
- **test `test_scoped_eps_makes_the_whole_family_infinite_and_leaves_the_rest`** [L73-87]: `def test_scoped_eps_makes_the_whole_family_infinite_and_leaves_the_rest()`
- **function `_env`** [L90-100]: `def _env(missing)`
- **test `test_e1_numerical_family_is_marked_and_other_families_continue`** [L103-118]: `def test_e1_numerical_family_is_marked_and_other_families_continue(tmp_path)`
- **test `test_e1_without_any_table_still_stops_the_stage`** [L121-128]: `def test_e1_without_any_table_still_stops_the_stage(tmp_path)`
- **test `test_stage_o_with_a_missing_oracle_bound_stops_all_worlds`** [L131-136]: `def test_stage_o_with_a_missing_oracle_bound_stops_all_worlds(tmp_path)`
- **test `test_e2_numerical_family_loses_its_claims_and_the_rest_continue`** [L139-159]: `def test_e2_numerical_family_loses_its_claims_and_the_rest_continue(tmp_path)`

