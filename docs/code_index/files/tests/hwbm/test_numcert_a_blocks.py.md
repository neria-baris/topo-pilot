# `tests/hwbm/test_numcert_a_blocks.py`

- Source: [tests/hwbm/test_numcert_a_blocks.py](../../../../../tests/hwbm/test_numcert_a_blocks.py)
- Kind: python
- Lines: 259

## Module docstring

> Job 0297 (verifier A): NUM-CERT against 60-digit references, eps_used = max(table, run)
> (filter, eta, ridge, projections, I-projection).
> Reference helpers: numcert_ref_a.py; bounds: hwbm_numbound.

## Imports

### Internal (repo files)

- `from numcert_common_a import LOG, bounded, check, xf` -> [tests/hwbm/numcert_common_a.py](numcert_common_a.py.md) (line 16, via same directory)
- `from numcert_ref_a import *` -> [tests/hwbm/numcert_ref_a.py](numcert_ref_a.py.md) (line 17, via same directory)
- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 18, via same directory)
- `from topo_pilot.analysis import x4f_scores` -> [src/topo_pilot/analysis/x4f_scores.py](../../src/topo_pilot/analysis/x4f_scores.py.md) (line 146, via package root) (inside a function)
- `from topo_pilot.analysis import x4f_scores` -> [src/topo_pilot/analysis/x4f_scores.py](../../src/topo_pilot/analysis/x4f_scores.py.md) (line 235, via package root) (inside a function)

### External (third-party)

- `mpmath` (lines 11)
- `numpy` (lines 12)
- `pytest` (lines 13)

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

- line 15: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- none

## Classes and functions

- **function `eps_min`** [L22-23]: `def eps_min(numcert_table)` decorators: @pytest.fixture(scope='module')
- **function `table`** [L27-28]: `def table(numcert_table)` decorators: @pytest.fixture(scope='module')
- **function `_filter_case`** [L32-42]: `def _filter_case(seed, floor)`
- **test `test_filter_moments_and_predictive`** [L46-67]: `def test_filter_moments_and_predictive(table, eps_min, floor)` decorators: @pytest.mark.parametrize('floor', [0.001, 1e-14, 1e-30]) - b32, the circular Fourier moments mu_1..6, kappa and the predictive q (c1_oracle route).
- **function `_eta_targets`** [L71-78]: `def _eta_targets()`
- **test `test_eta_newton_moment_match`** [L81-92]: `def test_eta_newton_moment_match(table, eps_min)` - The float eta reproduces the target moment: |mean(eta_float) - target| in 60 digits.
- **test `test_eta_newton_parameter_error`** [L95-105]: `def test_eta_newton_parameter_error(eps_min)` - The float eta against the 60-digit root, per row, vs hwbm_numbound.eta_bound.
- **test `test_maxent_moments_k2_k3`** [L108-123]: `def test_maxent_moments_k2_k3(eps_min)` - maxent_moments(eta, 3) vs 60-digit exp-family moments at the same eta.
- **function `_ridge_data`** [L127-138]: `def _ridge_data(seed, n=120, kind='mild')`
- **test `test_ridge_fit_predict`** [L143-152]: `def test_ridge_fit_predict(eps_min, kind, lam)` decorators: @pytest.mark.parametrize('kind', ['mild', 'ill']) @pytest.mark.parametrize('lam', [0.001, 1.0, 10.0])
- **test `test_ridge_select_and_fit`** [L156-167]: `def test_ridge_select_and_fit(eps_min, kind)` decorators: @pytest.mark.parametrize('kind', ['mild', 'ill'])
- **test `test_project_disk`** [L171-180]: `def test_project_disk(eps_min)`
- **test `test_project_simplex`** [L183-192]: `def test_project_simplex(eps_min)`
- **test `test_i_projection`** [L198-214]: `def test_i_projection(eps_min, kind, s)` decorators: @pytest.mark.parametrize('kind', ['smooth', 'sparse']) @pytest.mark.parametrize('s', [1.1, 0.9])
- **test `test_predictive_rows`** [L217-225]: `def test_predictive_rows(eps_min)`
- **test `test_ridge_fit_error_bound`** [L231-244]: `def test_ridge_fit_error_bound(kind, lam)` decorators: @pytest.mark.parametrize('kind', ['mild', 'ill']) @pytest.mark.parametrize('lam', [0.001, 1.0, 10.0]) - ridge_fit_err: float fit_ridge prediction vs the exact (60-digit) ridge prediction, and
- **test `test_project_err_blocks`** [L247-259]: `def test_project_err_blocks()` - project_err (disk, simplex, clip) with exact inputs: the float projection error.

