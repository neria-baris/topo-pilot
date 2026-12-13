# `tests/hwbm/test_numcert_b_ties.py`

- Source: [tests/hwbm/test_numcert_b_ties.py](../../../../../tests/hwbm/test_numcert_b_ties.py)
- Kind: python
- Lines: 400

## Module docstring

> Job 0301, verifier B: the certified tie band (R-0299-1) against 60-digit references.

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](../../tools/hwbm/hwbm_config.py.md) (line 10, via paired directory)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](../../tools/hwbm/hwbm_estimands.py.md) (line 11, via paired directory)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](../../tools/hwbm/hwbm_intervention.py.md) (line 12, via paired directory)
- `import hwbm_numbound` -> [tools/hwbm/hwbm_numbound.py](../../tools/hwbm/hwbm_numbound.py.md) (line 13, via paired directory)
- `import hwbm_numties` -> [tools/hwbm/hwbm_numties.py](../../tools/hwbm/hwbm_numties.py.md) (line 14, via paired directory)
- `from numcert_common_b import mpf` -> [tests/hwbm/numcert_common_b.py](numcert_common_b.py.md) (line 18, via same directory)
- `from test_numcert_b import _rows` -> [tests/hwbm/test_numcert_b.py](test_numcert_b.py.md) (line 19, via same directory)

### External (third-party)

- `mpmath` (lines 15)
- `numpy` (lines 16)
- `pytest` (lines 17)

### Standard library

- `__future__` (lines 8)
- `fractions` (lines 331)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- none

## Top-level constants

- `FR`
- `K`

## Classes and functions

- **function `_dist`** [L25-27]: `def _dist(rng, n, k=K, power=3)`
- **function `_H`** [L30-31]: `def _H(row)`
- **function `_sharp`** [L34-38]: `def _sharp(p, t=0.9)` - A distribution with clearly lower entropy than p (mixture with a point mass).
- **function `_near_tie_pair`** [L41-47]: `def _near_tie_pair(rng, n, scales)` - p_nat and p_minus whose entropy difference H- - H0 is tiny (a zero-sum tilt of size t).
- **test `test_exact_ties_exact_operands_not_counted`** [L51-69]: `def test_exact_ties_exact_operands_not_counted()`
- **test `test_exact_tie_statistic_is_executable`** [L72-87]: `def test_exact_tie_statistic_is_executable()`
- **function `_classify`** [L91-101]: `def _classify(rng, n=3000)` - Rows whose second entropy margin H- - H0 spans 1e-17 .. 1e-2; exact margins in mp.
- **test `test_entropy_band_decision_and_ambiguity_vs_exact`** [L104-118]: `def test_entropy_band_decision_and_ambiguity_vs_exact()`
- **test `test_band_statistic_not_strict_statistic_is_computed`** [L121-137]: `def test_band_statistic_not_strict_statistic_is_computed()`
- **test `test_fraction_limit_is_M_and_ambiguous_count_enters`** [L141-159]: `def test_fraction_limit_is_M_and_ambiguous_count_enters(n_amb, executable)` decorators: @pytest.mark.parametrize('n_amb,executable', [(5, True), (11, False)])
- **test `test_mode_band_vs_exact_gaps`** [L163-187]: `def test_mode_band_vs_exact_gaps()`
- **function `_q_rows`** [L191-193]: `def _q_rows(rng, n, scales)`
- **test `test_eligibility_band_vs_exact_and_coverage`** [L196-223]: `def test_eligibility_band_vs_exact_and_coverage()`
- **test `test_kappa_E_limit_and_count`** [L226-250]: `def test_kappa_E_limit_and_count()`
- **function `_ar_rows`** [L254-258]: `def _ar_rows(rng, n, ncol=K)`
- **function `_rows_for`** [L261-266]: `def _rows_for(mask, d, dp, pp, base)`
- **function `_elig_err`** [L269-275]: `def _elig_err(amb, d, dp, pp=None)` - Row errors of the ambiguous-eligibility propagation, built here from unmasked row terms.
- **function `_exact_arad`** [L278-287]: `def _exact_arad(mask, d, dp, pp)`
- **test `test_arad_eligibility_propagation`** [L292-324]: `def test_arad_eligibility_propagation(flipped_is_eligible, n, ncol)` decorators: @pytest.mark.parametrize('n,ncol', [(60, K), (1500, 4)]) @pytest.mark.parametrize('flipped_is_eligible', [True, False])
- **test `test_arad_propagation_executable_regime_exact_fractions`** [L329-363]: `def test_arad_propagation_executable_regime_exact_fractions(excluded, scale)` decorators: @pytest.mark.parametrize('excluded,scale', [(False, 10.0), (True, 10.0), (True, 40.0)]) - Large eligible set (eps_run < M/100): one ambiguous row toggled, exact Fraction ratio.
- **test `test_arad_small_D_toggle_bound_vs_exact`** [L366-400]: `def test_arad_small_D_toggle_bound_vs_exact()` - Small eligible denominator: the exact toggle form (k maxnum + |t| k maxden)/(D - k maxden)

