# `tests/hwbm/test_a_inference.py`

- Source: [tests/hwbm/test_a_inference.py](../../../../../tests/hwbm/test_a_inference.py)
- Kind: python
- Lines: 162

## Module docstring

> Author A (job 0271): bootstrap indices, simultaneous bounds, VAL report, projected power, rung rule.

## Imports

### Internal (repo files)

- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 14, via same directory)

### External (third-party)

- `numpy` (lines 8)
- `pytest` (lines 9)

### Standard library

- `__future__` (lines 3)
- `math` (lines 5)
- `pathlib` (lines 11)
- `statistics` (lines 6)
- `sys` (lines 10)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 13: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- `PHI`

## Classes and functions

- **test `test_index_stream`** [L19-27]: `def test_index_stream()`
- **test `test_bootstrap_theta`** [L30-37]: `def test_bootstrap_theta()`
- **function `_q95_inverted`** [L40-43]: `def _q95_inverted(x)`
- **test `test_simultaneous_bounds_single_coordinate`** [L46-55]: `def test_simultaneous_bounds_single_coordinate()`
- **test `test_simultaneous_bounds_max_over_coordinates_and_eps`** [L58-78]: `def test_simultaneous_bounds_max_over_coordinates_and_eps()`
- **test `test_simultaneous_bounds_se_zero_rule`** [L81-95]: `def test_simultaneous_bounds_se_zero_rule()`
- **test `test_centred_val_report_keys_and_value`** [L98-110]: `def test_centred_val_report_keys_and_value()`
- **test `test_projected_halfwidth_and_power`** [L113-127]: `def test_projected_halfwidth_and_power()`
- **function `_rung_args`** [L130-141]: `def _rung_args(passing_at)` - Families of one registered increment statistic each (G_R, G_RC, G_RC_T2); passing_at maps
- **test `test_rung_rule`** [L151-162]: `def test_rung_rule(pa, expect)` decorators: @pytest.mark.parametrize('pa,expect', [({'a': 8192, 'b': 8192}, 8192), ({'a': 8192, 'b': 32768}, 32768), ({'a': 16384, 'b': 8192}, 16384), ({'a': None, 'b': None}, None), ({'a': None, 'b': 16384}, 16384)])

