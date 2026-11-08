# `tests/hwbm/test_r_real_gates.py`

- Source: [tests/hwbm/test_r_real_gates.py](../../../../../tests/hwbm/test_r_real_gates.py)
- Kind: python
- Lines: 102

## Module docstring

> Job 0309 tests: F-4 (KR3 wired into the real KC-R) and F-5 (H2 isolation between worlds).

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 13, via same directory)

### External (third-party)

- `numpy` (lines 9)
- `pytest` (lines 10)

### Standard library

- `__future__` (lines 3)
- `pathlib` (lines 7)
- `sys` (lines 5)
- `types` (lines 6)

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

- none

## Classes and functions

- **function `_gates`** [L16-22]: `def _gates(tmp_path)`
- **test `test_h2_failure_of_one_world_does_not_fail_the_others`** [L25-47]: `def test_h2_failure_of_one_world_does_not_fail_the_others(tmp_path, monkeypatch)`
- **function `_sets`** [L50-54]: `def _sets()`
- **test `test_kc_r_runs_the_real_kr3_on_the_row_sets_and_seals_its_values`** [L57-74]: `def test_kc_r_runs_the_real_kr3_on_the_row_sets_and_seals_its_values(tmp_path, monkeypatch)`
- **test `test_kc_r_passing_kr3_puts_only_pass_in_the_line`** [L77-88]: `def test_kc_r_passing_kr3_puts_only_pass_in_the_line(tmp_path, monkeypatch)`
- **test `test_kc_r_kr3_failure_is_a_known_case_failure_without_the_value`** [L91-102]: `def test_kc_r_kr3_failure_is_a_known_case_failure_without_the_value(tmp_path, monkeypatch)`

