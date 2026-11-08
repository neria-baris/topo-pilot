# `tests/hwbm/test_s_kr3.py`

- Source: [tests/hwbm/test_s_kr3.py](../../../../../tests/hwbm/test_s_kr3.py)
- Kind: python
- Lines: 59

## Module docstring

> Job 0310 F-10: KR3 is the G_{R|C} statistic of the design with a decoy carrier (pass/fail).

## Imports

### Internal (repo files)

- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 12, via same directory)

### External (third-party)

- `numpy` (lines 8)
- `pytest` (lines 9)

### Standard library

- `__future__` (lines 3)
- `pathlib` (lines 6)
- `sys` (lines 5)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 11: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- none

## Classes and functions

- **function `_kr3`** [L15-20]: `def _kr3(scenario)`
- **test `test_kr3_passes_where_the_radius_adds_nothing_beyond_the_confounds`** [L24-26]: `def test_kr3_passes_where_the_radius_adds_nothing_beyond_the_confounds(scenario)` decorators: @pytest.mark.parametrize('scenario', [2, 3])
- **test `test_kr3_on_the_dry_moment_code_model_now_passes_with_the_decoy_group_6`** [L29-32]: `def test_kr3_on_the_dry_moment_code_model_now_passes_with_the_decoy_group_6()`
- **function `_planted_rows`** [L35-52]: `def _planted_rows(n, rng, true_carrier=True)` - Job 0311 G-1: the decoy IS the true carrier. canon random, phi = sha_phase(canon), kappa
- **test `test_kr3_fires_when_the_decoy_is_the_true_carrier`** [L55-59]: `def test_kr3_fires_when_the_decoy_is_the_true_carrier()`

