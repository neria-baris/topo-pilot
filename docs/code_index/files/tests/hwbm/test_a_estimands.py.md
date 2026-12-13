# `tests/hwbm/test_a_estimands.py`

- Source: [tests/hwbm/test_a_estimands.py](../../../../../tests/hwbm/test_a_estimands.py)
- Kind: python
- Lines: 108

## Module docstring

> Author A (job 0271): losses, increments, the 28-statistic table, theta_from_rows, denominator rule.

## Imports

### Internal (repo files)

- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 13, via same directory)

### External (third-party)

- `numpy` (lines 7)
- `pytest` (lines 8)

### Standard library

- `__future__` (lines 3)
- `collections` (lines 5)
- `pathlib` (lines 10)
- `sys` (lines 9)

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

- **function `_fam`** [L16-17]: `def _fam(spec)`
- **test `test_row_loss_and_loss`** [L20-32]: `def test_row_loss_and_loss()`
- **test `test_variance_norm`** [L35-42]: `def test_variance_norm()`
- **test `test_increment`** [L45-50]: `def test_increment()`
- **test `test_estimand_table_shape`** [L53-67]: `def test_estimand_table_shape()`
- **function `_rows`** [L70-73]: `def _rows(**over)`
- **function `_V`** [L76-77]: `def _V()`
- **test `test_theta_from_rows_ratio_and_dE`** [L80-97]: `def test_theta_from_rows_ratio_and_dE()`
- **test `test_theta_from_rows_no_mutation`** [L100-108]: `def test_theta_from_rows_no_mutation()`

