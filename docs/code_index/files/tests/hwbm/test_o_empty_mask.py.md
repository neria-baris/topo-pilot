# `tests/hwbm/test_o_empty_mask.py`

- Source: [tests/hwbm/test_o_empty_mask.py](../../../../../tests/hwbm/test_o_empty_mask.py)
- Kind: python
- Lines: 53

## Module docstring

> Job 0309 F-2: an empty eligible mask is an outcome, not an exception (real functions).

## Imports

### Internal (repo files)

- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 11, via same directory)

### External (third-party)

- `numpy` (lines 8)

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

- line 10: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- `OUT`

## Classes and functions

- **function `_sets`** [L16-23]: `def _sets()`
- **test `test_sup_e1_logs_an_empty_mask_as_its_outcome`** [L26-31]: `def test_sup_e1_logs_an_empty_mask_as_its_outcome()`
- **test `test_empty_mask_runs_the_real_intervention_chain_to_nan_statistics`** [L34-53]: `def test_empty_mask_runs_the_real_intervention_chain_to_nan_statistics()`

