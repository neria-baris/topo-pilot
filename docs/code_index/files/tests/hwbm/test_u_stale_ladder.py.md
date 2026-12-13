# `tests/hwbm/test_u_stale_ladder.py`

- Source: [tests/hwbm/test_u_stale_ladder.py](../../../../../tests/hwbm/test_u_stale_ladder.py)
- Kind: python
- Lines: 38

## Module docstring

> Job 0311 G-4: e1_suffix is a required E2 release key; E2 refuses a ladder whose N* differs
> from the release N.

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 10, via same directory)

### External (third-party)

- none

### Standard library

- `__future__` (lines 4)
- `pathlib` (lines 7)
- `sys` (lines 6)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 9: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- none

## Classes and functions

- **test `test_e1_suffix_is_required_for_e2_and_may_be_empty`** [L13-20]: `def test_e1_suffix_is_required_for_e2_and_may_be_empty()`
- **function `_stage`** [L23-31]: `def _stage(n_release, n_star, dry)`
- **test `test_e2_refuses_a_release_n_that_differs_from_the_ladder_n_star`** [L34-38]: `def test_e2_refuses_a_release_n_that_differs_from_the_ladder_n_star()`

