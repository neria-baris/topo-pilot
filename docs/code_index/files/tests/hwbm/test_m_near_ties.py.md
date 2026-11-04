# `tests/hwbm/test_m_near_ties.py`

- Source: [tests/hwbm/test_m_near_ties.py](../../../../../tests/hwbm/test_m_near_ties.py)
- Kind: python
- Lines: 175

## Module docstring

> Jobs 0299/0300 tests: the certified tie band of the fraction statistics (ruling R-0299-1).
> Exact ties of exact operands are decided as exact arithmetic decides them (strict inequality
> false, lowest index) and never counted; only ambiguous rows (|m^| in (b, 3b]) enter eps_run; the
> fraction statistics are executable up to M (1 % ambiguous rows); ambiguous eligibility rows
> propagate into A_rad and A_rad - mean A_p.

## Imports

### Internal (repo files)

- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 16, via same directory)

### External (third-party)

- `mpmath` (lines 12)
- `numpy` (lines 13)

### Standard library

- `__future__` (lines 7)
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

- `FR`

## Classes and functions

- **function `_dir`** [L23-25]: `def _dir(rng, n, k, conc)`
- **function `_H`** [L28-29]: `def _H(row)`
- **function `_case`** [L32-45]: `def _case(seed=5)` - Exact symmetric ties: p+ a permutation of p0 on even rows, q+ a permutation of q0 on
- **function `_plant_mode_gap`** [L48-57]: `def _plant_mode_gap(q, rows, factor, err_fn)` - Second-largest entry set to max - factor * b (b = 2 max err): an ambiguous argmax.
- **function `_ref`** [L60-72]: `def _ref(pp, p0, pm, qp, q0, qm, tau, kappa)` - Exact arithmetic on the float operands: strict entropy order, unique argmax.
- **function `_run`** [L75-94]: `def _run(arrs, with_amb=True)`
- **test `test_exact_symmetric_ties_are_decided_exactly_and_executable`** [L97-105]: `def test_exact_symmetric_ties_are_decided_exactly_and_executable()`
- **test `test_planted_ambiguous_rows_counted_and_covered`** [L108-121]: `def test_planted_ambiguous_rows_counted_and_covered()`
- **test `test_one_percent_or_more_ambiguous_is_not_executable`** [L124-134]: `def test_one_percent_or_more_ambiguous_is_not_executable()`
- **test `test_eligibility_ambiguity_propagates_into_a_rad`** [L137-149]: `def test_eligibility_ambiguity_propagates_into_a_rad()`
- **test `test_band_primitives`** [L152-164]: `def test_band_primitives()`
- **test `test_kappa_e_ambiguous_rows_reach_theta_o_bound`** [L167-175]: `def test_kappa_e_ambiguous_rows_reach_theta_o_bound()`

