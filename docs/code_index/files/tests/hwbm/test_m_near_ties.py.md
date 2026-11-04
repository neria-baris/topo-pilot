# `tests/hwbm/test_m_near_ties.py`

- Source: [tests/hwbm/test_m_near_ties.py](../../../../../tests/hwbm/test_m_near_ties.py)
- Kind: python
- Lines: 126

## Module docstring

> Job 0299 tests: the near-tie bound of the fraction statistics (ruling 5, jobs/0296/review.md).
> Planted ties (permuted distributions: equal entropies in exact arithmetic) flip the float
> decisions; eps_run = tie rows / n + u|theta| must cover the error against a 60-digit reference.
> Without ties eps_run stays at the u|theta| level.

## Imports

### Internal (repo files)

- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 15, via same directory)

### External (third-party)

- `mpmath` (lines 11)
- `numpy` (lines 12)

### Standard library

- `__future__` (lines 6)
- `pathlib` (lines 9)
- `sys` (lines 8)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 14: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- `FR`

## Classes and functions

- **function `_dir`** [L21-23]: `def _dir(rng, n, k, conc)`
- **function `_H`** [L26-27]: `def _H(row)`
- **function `_case`** [L30-43]: `def _case(tied, seed=5, n=200, k=12)`
- **function `_ref_frac`** [L46-61]: `def _ref_frac(pp, p0, pm, qp, q0, qm, kappa, tau)`
- **function `_run`** [L64-82]: `def _run(tied)`
- **test `test_planted_near_ties_flip_and_are_covered`** [L85-92]: `def test_planted_near_ties_flip_and_are_covered()`
- **test `test_no_ties_keep_eps_at_rounding_level`** [L95-101]: `def test_no_ties_keep_eps_at_rounding_level()`
- **test `test_tie_primitives`** [L104-113]: `def test_tie_primitives()`
- **test `test_kappa_e_tie_rows_reach_theta_o_bound`** [L116-126]: `def test_kappa_e_tie_rows_reach_theta_o_bound()`

