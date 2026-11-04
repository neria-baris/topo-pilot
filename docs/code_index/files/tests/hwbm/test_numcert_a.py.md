# `tests/hwbm/test_numcert_a.py`

- Source: [tests/hwbm/test_numcert_a.py](../../../../../tests/hwbm/test_numcert_a.py)
- Kind: python
- Lines: 635

## Module docstring

> Job 0294 (verifier A): NUM-CERT bounds against 60-digit references (mpmath).

## Imports

### Internal (repo files)

- `from numcert_ref_a import M, maxerr, ref_entropy, ref_eta, ref_filter, ref_fourier, ref_iproj, ref_ln, ref_moment, ref_project_disk, ref_project_simplex, ref_ridge_cv, ref_ridge_map_predict, ref_ridge_predict, ref_softmax` -> [tests/hwbm/numcert_ref_a.py](numcert_ref_a.py.md) (line 22, via same directory)
- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 39, via same directory)
- `from topo_pilot.analysis import x4f_scores` -> [src/topo_pilot/analysis/x4f_scores.py](../../src/topo_pilot/analysis/x4f_scores.py.md) (line 185, via package root) (inside a function)
- `from topo_pilot.analysis import x4f_scores` -> [src/topo_pilot/analysis/x4f_scores.py](../../src/topo_pilot/analysis/x4f_scores.py.md) (line 438, via package root) (inside a function)

### External (third-party)

- `mpmath` (lines 21)
- `numpy` (lines 17)
- `pytest` (lines 18)

### Standard library

- `__future__` (lines 10)
- `json` (lines 12)
- `os` (lines 13)
- `pathlib` (lines 15)
- `sys` (lines 14)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 20: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- `LOG`
- `_LNX`

## Classes and functions

- **function `table`** [L45-50]: `def table()` decorators: @pytest.fixture(scope='module')
- **function `eps_min`** [L54-55]: `def eps_min(table)` decorators: @pytest.fixture(scope='module')
- **function `check`** [L58-61]: `def check(name, err, eps)`
- **function `xf`** [L64-66]: `def xf(reason_needed)`
- **function `_filter_case`** [L70-80]: `def _filter_case(seed, floor)`
- **test `test_filter_moments_and_predictive`** [L84-105]: `def test_filter_moments_and_predictive(table, eps_min, floor)` decorators: @pytest.mark.parametrize('floor', [0.001, 1e-14, 1e-30]) - b32, the circular Fourier moments mu_1..6, kappa and the predictive q (c1_oracle route).
- **function `_eta_targets`** [L109-116]: `def _eta_targets()`
- **test `test_eta_newton_moment_match`** [L119-130]: `def test_eta_newton_moment_match(table, eps_min)` - The float eta reproduces the target moment: |mean(eta_float) - target| in 60 digits.
- **test `test_eta_newton_parameter_error`** [L134-144]: `def test_eta_newton_parameter_error(table, eps_min)` decorators: @xf('2.1e-11 on eta itself (0.99 x polygon radius; residual-stopped Newton)') - The float eta itself against the 60-digit root (conditioning: grows as |mu| -> boundary).
- **test `test_maxent_moments_k2_k3`** [L147-162]: `def test_maxent_moments_k2_k3(eps_min)` - maxent_moments(eta, 3) vs 60-digit exp-family moments at the same eta.
- **function `_ridge_data`** [L166-177]: `def _ridge_data(seed, n=120, kind='mild')`
- **test `test_ridge_fit_predict`** [L182-191]: `def test_ridge_fit_predict(eps_min, kind, lam)` decorators: @pytest.mark.parametrize('kind', ['mild', 'ill']) @pytest.mark.parametrize('lam', [0.001, 1.0, 10.0])
- **test `test_ridge_select_and_fit`** [L195-206]: `def test_ridge_select_and_fit(eps_min, kind)` decorators: @pytest.mark.parametrize('kind', ['mild', 'ill'])
- **test `test_project_disk`** [L210-219]: `def test_project_disk(eps_min)`
- **test `test_project_simplex`** [L222-231]: `def test_project_simplex(eps_min)`
- **test `test_i_projection`** [L237-253]: `def test_i_projection(eps_min, kind, s)` decorators: @pytest.mark.parametrize('kind', ['smooth', 'sparse']) @pytest.mark.parametrize('s', [1.1, 0.9])
- **test `test_predictive_rows`** [L256-264]: `def test_predictive_rows(eps_min)`
- **function `_ln_case`** [L268-276]: `def _ln_case(kind, rng, d=128)`
- **function `_ln_params`** [L283-290]: `def _ln_params()`
- **test `test_ln_out_and_logits`** [L294-312]: `def test_ln_out_and_logits(eps_min, kind, eps)` decorators: @pytest.mark.parametrize('kind,eps', _ln_params())
- **test `test_softmax_extreme`** [L315-319]: `def test_softmax_extreme(eps_min)`
- **test `test_ln_mediated_and_head_and_direct`** [L322-363]: `def test_ln_mediated_and_head_and_direct(eps_min)`
- **function `_dirichlet`** [L367-369]: `def _dirichlet(rng, n, k=36, conc=0.3)`
- **test `test_a_rad_placebo_and_entropy`** [L375-400]: `def test_a_rad_placebo_and_entropy(table, scale)` decorators: @pytest.mark.parametrize('scale', [1.0, pytest.param(1e-06, marks=xf('A_rad 1.8e-10 (q+ - q- ~1e-8, float subtraction)')), pytest.param(1e-12, marks=xf('A_rad 1.2e-4 (q+ - q- ~1e-14, float subtraction)'))])
- **test `test_a_rad_den_zero_is_nan`** [L403-406]: `def test_a_rad_den_zero_is_nan()`
- **test `test_entropy_rows_and_discrete_fractions`** [L409-432]: `def test_entropy_rows_and_discrete_fractions(table)`
- **function `_theta_inputs`** [L436-483]: `def _theta_inputs(seed, vscale=1.0, den_scale=1.0)`
- **function `_theta_reference`** [L486-555]: `def _theta_reference(frozen, rows, tg_c)` - All 28 statistics in 60 digits from the same float inputs (maps, rows, Y_cal).
- **function `F_float`** [L558-559]: `def F_float(a)`
- **function `_disk_mp`** [L562-568]: `def _disk_mp(Fm)`
- **function `_simplex_mp`** [L571-582]: `def _simplex_mp(Fm)`
- **test `test_theta_scalars`** [L589-609]: `def test_theta_scalars(table, case)` decorators: @pytest.mark.parametrize('case', ['base', pytest.param('small_V', marks=xf('E1 2.1e-9, dE 3.3e-9 (target variance ~1e-8)')), pytest.param('tiny_den', marks=xf('A_rad 1.2e-8, A_rad_minus_placebo 2.7e-9 (den ~1e-18)'))])
- **test `test_stage_o_scalar_arithmetic`** [L613-635]: `def test_stage_o_scalar_arithmetic(table)` - Omega/S/H/kappa_E/Delta are the same row arithmetic: increment, normalised loss, d2.

