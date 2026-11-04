# `tests/hwbm/test_numcert_b.py`

- Source: [tests/hwbm/test_numcert_b.py](../../../../../tests/hwbm/test_numcert_b.py)
- Kind: python
- Lines: 577

## Module docstring

> Job 0295, verifier B: the NUM-CERT bounds against high-precision references.

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](../../tools/hwbm/hwbm_config.py.md) (line 29, via sys.path edit)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](../../tools/hwbm/hwbm_estimands.py.md) (line 30, via sys.path edit)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](../../tools/hwbm/hwbm_intervention.py.md) (line 31, via sys.path edit)
- `import hwbm_ln` -> [tools/hwbm/hwbm_ln.py](../../tools/hwbm/hwbm_ln.py.md) (line 32, via sys.path edit)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](../../tools/hwbm/hwbm_oracle.py.md) (line 33, via sys.path edit)
- `import hwbm_probes` -> [tools/hwbm/hwbm_probes.py](../../tools/hwbm/hwbm_probes.py.md) (line 34, via sys.path edit)
- `import hwbm_stage_o` -> [tools/hwbm/hwbm_stage_o.py](../../tools/hwbm/hwbm_stage_o.py.md) (line 35, via sys.path edit)
- `import hws_oracle` -> [tools/hws/hws_oracle.py](../../tools/hws/hws_oracle.py.md) (line 36, via unique basename)

### External (third-party)

- `mpmath` (lines 21)
- `numpy` (lines 22)
- `pytest` (lines 23)

### Standard library

- `__future__` (lines 14)
- `fractions` (lines 19)
- `json` (lines 16)
- `pathlib` (lines 17)
- `sys` (lines 18)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 27: `str(_TOOLS)` -> `tools/hwbm`

## Imported by

- none

## Top-level constants

- `INTERV`
- `O_STATS`
- `TABLE`
- `_TOOLS`

## Classes and functions

- **function `eps`** [L44-46]: `def eps(*names)` - Smallest certified epsilon among the named Theta scalars (all must be certified).
- **function `eps_family`** [L49-50]: `def eps_family(*fams)`
- **function `mpa`** [L53-54]: `def mpa(x)`
- **function `mpf`** [L57-58]: `def mpf(x)`
- **test `test_table_covers_all_scalars`** [L61-62]: `def test_table_covers_all_scalars()`
- **function `_rows`** [L66-84]: `def _rows(rng, n, scale=1.0)`
- **function `_fmean`** [L87-89]: `def _fmean(x)`
- **function `_theta_ref`** [L92-114]: `def _theta_ref(rows, V, idx)`
- **test `test_theta_scalars_exact_fraction`** [L118-134]: `def test_theta_scalars_exact_fraction(case)` decorators: @pytest.mark.parametrize('case', ['plain', 'tinyV', 'subset'])
- **test `test_theta_unidentifiable_is_nan_not_noise`** [L137-141]: `def test_theta_unidentifiable_is_nan_not_noise()`
- **test `test_zero_denominator_ratio_is_nan`** [L144-149]: `def test_zero_denominator_ratio_is_nan()`
- **test `test_row_loss_and_increment`** [L152-165]: `def test_row_loss_and_increment()`
- **test `test_variance_norm`** [L169-183]: `def test_variance_norm(offset)` decorators: @pytest.mark.parametrize('offset', [100.0, 1000000.0])
- **function `_dist`** [L187-189]: `def _dist(rng, n, k, floor=0.0)`
- **test `test_probability_differences_a_rad`** [L192-212]: `def test_probability_differences_a_rad()`
- **test `test_entropy_rows_vs_mp`** [L215-224]: `def test_entropy_rows_vs_mp()`
- **function `_pib`** [L228-230]: `def _pib(rng, n, tiny=False)`
- **test `test_fourier_moments_all_k`** [L233-242]: `def test_fourier_moments_all_k()`
- **test `test_cell_marginal_exact`** [L245-253]: `def test_cell_marginal_exact()`
- **test `test_transition_multiplier_vs_mp`** [L256-261]: `def test_transition_multiplier_vs_mp()`
- **function `_mp_eta`** [L264-274]: `def _mp_eta(target)` - Max-ent eta on the 12-gon by 2-D Newton in mp precision.
- **test `test_max_ent_eta_and_moments`** [L278-290]: `def test_max_ent_eta_and_moments(kappa)` decorators: @pytest.mark.parametrize('kappa', [1e-09, 0.0001, 0.3, 0.8, 0.95])
- **test `test_maxent_moments_k_vs_mp`** [L294-306]: `def test_maxent_moments_k_vs_mp(kappa)` decorators: @pytest.mark.parametrize('kappa', [1e-06, 0.5, 0.95])
- **test `test_projection_disk_near_boundary`** [L309-317]: `def test_projection_disk_near_boundary()`
- **test `test_projection_simplex_vs_mp`** [L320-336]: `def test_projection_simplex_vs_mp()`
- **test `test_clip_unit_exact`** [L339-341]: `def test_clip_unit_exact()`
- **function `_mp_ridge`** [L345-365]: `def _mp_ridge(X, Y, lam, mean, scale)`
- **test `test_ridge_fit_and_predict`** [L369-394]: `def test_ridge_fit_and_predict(case)` decorators: @pytest.mark.parametrize('case', ['well', 'collinear', 'scaled'])
- **function `_mp_iproj`** [L398-428]: `def _mp_iproj(b, s)`
- **test `test_i_projection_b_and_q`** [L432-455]: `def test_i_projection_b_and_q(s)` decorators: @pytest.mark.parametrize('s', [1.1, 0.9, 1.0 + 1e-07])
- **test `test_predictive_rows_exact_fraction`** [L458-469]: `def test_predictive_rows_exact_fraction()`
- **function `_mp_ln`** [L473-478]: `def _mp_ln(a, gamma, beta, e)`
- **test `test_ln_out_sigma_and_logits`** [L482-501]: `def test_ln_out_sigma_and_logits(spread)` decorators: @pytest.mark.parametrize('spread', [1.0, 0.0001, 1e-07])
- **test `test_ln_mediated_logits_ratio_and_softmax`** [L504-533]: `def test_ln_mediated_logits_ratio_and_softmax()`
- **test `test_direct_ln_patch_delta`** [L536-552]: `def test_direct_ln_patch_delta()`
- **test `test_kappa_psibar_and_cap_moment`** [L556-573]: `def test_kappa_psibar_and_cap_moment()`
- **test `test_oracle_stage_scalars_are_certified`** [L576-577]: `def test_oracle_stage_scalars_are_certified()`

