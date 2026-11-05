# `tests/hwbm/test_numcert_b_oracle.py`

- Source: [tests/hwbm/test_numcert_b_oracle.py](../../../../../tests/hwbm/test_numcert_b_oracle.py)
- Kind: python
- Lines: 221

## Module docstring

> Jobs 0295/0298, verifier B (2/3): oracle-side components (moments, eta Newton, projections,
> I-projection, predictive rows, caps) against 60-digit references. eta is compared with its own
> a-posteriori bound (hwbm_numbound.eta_bound); the other blocks have no run-time block (ruling 4 of
> job 0296) and are compared with the smallest certified table epsilon among the scalars they feed.

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](../../tools/hwbm/hwbm_config.py.md) (line 10, via paired directory)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](../../tools/hwbm/hwbm_estimands.py.md) (line 11, via paired directory)
- `import hwbm_numbound` -> [tools/hwbm/hwbm_numbound.py](../../tools/hwbm/hwbm_numbound.py.md) (line 12, via paired directory)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](../../tools/hwbm/hwbm_oracle.py.md) (line 13, via paired directory)
- `import hwbm_probes` -> [tools/hwbm/hwbm_probes.py](../../tools/hwbm/hwbm_probes.py.md) (line 14, via paired directory)
- `import hwbm_stage_o` -> [tools/hwbm/hwbm_stage_o.py](../../tools/hwbm/hwbm_stage_o.py.md) (line 15, via paired directory)
- `from numcert_common_b import mpf, own, tmin` -> [tests/hwbm/numcert_common_b.py](numcert_common_b.py.md) (line 19, via same directory)

### External (third-party)

- `mpmath` (lines 16)
- `numpy` (lines 17)
- `pytest` (lines 18)

### Standard library

- `__future__` (lines 6)
- `fractions` (lines 8)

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

- `INTERV`
- `O_STATS`

## Classes and functions

- **function `_pib`** [L25-27]: `def _pib(rng, n)`
- **test `test_fourier_moments_all_k`** [L30-38]: `def test_fourier_moments_all_k(numcert_table)`
- **test `test_cell_marginal_exact`** [L41-49]: `def test_cell_marginal_exact(numcert_table)`
- **test `test_transition_multiplier_vs_mp`** [L52-58]: `def test_transition_multiplier_vs_mp(numcert_table)`
- **function `_mp_eta`** [L61-70]: `def _mp_eta(target)`
- **test `test_max_ent_eta_own_bound`** [L74-83]: `def test_max_ent_eta_own_bound(kappa, numcert_table)` decorators: @pytest.mark.parametrize('kappa', [1e-09, 0.0001, 0.3, 0.8, 0.95, 0.96])
- **test `test_maxent_moments_k_vs_mp`** [L87-98]: `def test_maxent_moments_k_vs_mp(kappa, numcert_table)` decorators: @pytest.mark.parametrize('kappa', [1e-06, 0.5, 0.95])
- **test `test_projection_disk_near_boundary`** [L101-108]: `def test_projection_disk_near_boundary(numcert_table)`
- **test `test_projection_simplex_vs_mp`** [L111-127]: `def test_projection_simplex_vs_mp(numcert_table)`
- **test `test_clip_unit_exact`** [L130-132]: `def test_clip_unit_exact()`
- **function `_mp_iproj`** [L135-165]: `def _mp_iproj(b, s)`
- **test `test_i_projection_b_and_q`** [L169-188]: `def test_i_projection_b_and_q(s, numcert_table)` decorators: @pytest.mark.parametrize('s', [1.1, 0.9, 1.0 + 1e-07])
- **test `test_predictive_rows_exact`** [L191-202]: `def test_predictive_rows_exact(numcert_table)`
- **test `test_kappa_psibar_and_cap_moment`** [L205-221]: `def test_kappa_psibar_and_cap_moment(numcert_table)`

