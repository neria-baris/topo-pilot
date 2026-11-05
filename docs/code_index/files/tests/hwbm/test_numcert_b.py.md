# `tests/hwbm/test_numcert_b.py`

- Source: [tests/hwbm/test_numcert_b.py](../../../../../tests/hwbm/test_numcert_b.py)
- Kind: python
- Lines: 190

## Module docstring

> Jobs 0295/0298, verifier B (1/3): the Theta scalars and the intervention functions against exact
> Fraction / 60-digit references, compared with eps_used = max(table, eps_run) (ruling R-0294-1).
> The table is the session fixture `numcert_table`; eps_run is hwbm_numbound on the same rows.

## Imports

### Internal (repo files)

- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](../../tools/hwbm/hwbm_estimands.py.md) (line 9, via paired directory)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](../../tools/hwbm/hwbm_intervention.py.md) (line 10, via paired directory)
- `import hwbm_numbound` -> [tools/hwbm/hwbm_numbound.py](../../tools/hwbm/hwbm_numbound.py.md) (line 11, via paired directory)
- `import hws_oracle` -> [tools/hws/hws_oracle.py](../../tools/hws/hws_oracle.py.md) (line 12, via unique basename)
- `from numcert_common_b import judge, mpf, own, tmin` -> [tests/hwbm/numcert_common_b.py](numcert_common_b.py.md) (line 16, via same directory)
- `import hwbm_stage_o` -> [tools/hwbm/hwbm_stage_o.py](../../tools/hwbm/hwbm_stage_o.py.md) (line 22, via paired directory) (inside a function)

### External (third-party)

- `mpmath` (lines 13)
- `numpy` (lines 14)
- `pytest` (lines 15)

### Standard library

- `__future__` (lines 5)
- `fractions` (lines 7)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_numcert_b_ties.py](test_numcert_b_ties.py.md) (line 19, import)

## Top-level constants

- `INTERV`
- `OUTCOMES`
- `_CASES`

## Classes and functions

- **test `test_table_covers_all_scalars`** [L21-24]: `def test_table_covers_all_scalars(numcert_table)`
- **function `_rows`** [L27-45]: `def _rows(rng, n, scale=1.0, tiny_gap=0.001)`
- **function `_fmean`** [L48-50]: `def _fmean(x)`
- **function `_theta_ref`** [L53-75]: `def _theta_ref(rows, V, idx)`
- **test `test_theta_scalars_exact_fraction`** [L86-102]: `def test_theta_scalars_exact_fraction(case, numcert_table)` decorators: @pytest.mark.parametrize('case', list(_CASES))
- **test `test_theta_unidentifiable_is_nan_not_noise`** [L105-109]: `def test_theta_unidentifiable_is_nan_not_noise()`
- **test `test_zero_denominator_ratio_is_nan`** [L112-117]: `def test_zero_denominator_ratio_is_nan()`
- **test `test_row_loss_and_increment`** [L120-133]: `def test_row_loss_and_increment(numcert_table)`
- **test `test_variance_norm`** [L137-146]: `def test_variance_norm(offset)` decorators: @pytest.mark.parametrize('offset', [100.0, 1000000.0])
- **function `_dist`** [L150-152]: `def _dist(rng, n, k)`
- **test `test_probability_differences_a_rad`** [L156-178]: `def test_probability_differences_a_rad(gap, numcert_table)` decorators: @pytest.mark.parametrize('gap', [1e-09, 1e-08, 1e-14])
- **test `test_entropy_rows_vs_mp`** [L181-190]: `def test_entropy_rows_vs_mp(numcert_table)`

