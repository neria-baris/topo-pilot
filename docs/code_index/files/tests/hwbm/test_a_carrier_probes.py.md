# `tests/hwbm/test_a_carrier_probes.py`

- Source: [tests/hwbm/test_a_carrier_probes.py](../../../../../tests/hwbm/test_a_carrier_probes.py)
- Kind: python
- Lines: 143

## Module docstring

> Author A (job 0271): carrier algebra, D / D_eta fits, probes (folds, ridge, projections).

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 11, via same directory)

### External (third-party)

- `numpy` (lines 5)
- `pytest` (lines 6)

### Standard library

- `__future__` (lines 3)
- `pathlib` (lines 8)
- `sys` (lines 7)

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

- none

## Classes and functions

- **function `_planted`** [L14-21]: `def _planted(n=400, d=128, seed=0)`
- **test `test_fit_carrier_exact_planted`** [L24-35]: `def test_fit_carrier_exact_planted()`
- **test `test_fit_carrier_unidentifiable`** [L38-46]: `def test_fit_carrier_unidentifiable()`
- **test `test_carrier_coords_identities_and_toy`** [L49-62]: `def test_carrier_coords_identities_and_toy()`
- **test `test_fit_D_known`** [L65-79]: `def test_fit_D_known()`
- **test `test_moment_estimate`** [L82-89]: `def test_moment_estimate()`
- **test `test_contiguous_folds`** [L92-103]: `def test_contiguous_folds()`
- **test `test_fit_ridge_known_and_closed_form`** [L106-127]: `def test_fit_ridge_known_and_closed_form()`
- **test `test_projections`** [L130-143]: `def test_projections()`

