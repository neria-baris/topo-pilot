# `tests/hwbm/test_l_runtime_bound.py`

- Source: [tests/hwbm/test_l_runtime_bound.py](../../../../../tests/hwbm/test_l_runtime_bound.py)
- Kind: python
- Lines: 389

## Module docstring

> Job 0296 tests: the NUM-CERT run-time a-posteriori bound and the executability limit
> (ruling R-0294-1). For every regime the verifiers found, either the float64 result lies within the
> run-time bound of a 60-digit mpmath / exact Fraction reference, or the statistic is declared not
> executable (eps_run > M/100). A silent pass is impossible: each case asserts one of the two.

## Imports

### Internal (repo files)

- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 17, via same directory)

### External (third-party)

- `mpmath` (lines 12)
- `numpy` (lines 13)
- `pytest` (lines 14)

### Standard library

- `__future__` (lines 6)
- `fractions` (lines 9)
- `pathlib` (lines 10)
- `sys` (lines 8)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 16: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- `OUT`

## Classes and functions

- **function `M`** [L23-24]: `def M(x)`
- **function `covered_or_not_executable`** [L27-33]: `def covered_or_not_executable(name, err, bound)`
- **test `test_limit_is_m_over_100`** [L36-39]: `def test_limit_is_m_over_100()`
- **function `_ln_ref`** [L43-49]: `def _ln_ref(a, g, be, e)`
- **test `test_ln_out_sigma_logits`** [L56-75]: `def test_ln_out_sigma_logits(base, spread, d, e)` decorators: @pytest.mark.parametrize('base,spread,d,e', [(0.0, 1.0, 64, 1e-05), (1000.0, 1.0, 64, 1e-05), (7.0, 1e-09, 64, 1e-05), (7.0, 1e-09, 64, 1e-12), (1000000.0, 0.001, 64, 1e-05), (1000000.0, 0.001, 64, 1e-12), (5.0, 0.0001, 24, 1e-05), (5.0, 1e-07, 24, 1e-05)])
- **test `test_ln_mediated_and_softmax`** [L78-102]: `def test_ln_mediated_and_softmax()`
- **function `_dirichlet`** [L106-108]: `def _dirichlet(rng, n, k=36, conc=0.3)`
- **test `test_a_rad_q_differences`** [L112-130]: `def test_a_rad_q_differences(scale)` decorators: @pytest.mark.parametrize('scale', [1.0, 1e-06, 1e-12])
- **function `_theta_case`** [L134-163]: `def _theta_case(vscale=1.0, den_scale=1.0, seed=61)`
- **function `_project_mp`** [L166-179]: `def _project_mp(target, F)`
- **function `_theta_ref`** [L182-238]: `def _theta_ref(frozen, trows, tg_c, rows)`
- **test `test_theta_scalars_runtime_bound`** [L242-255]: `def test_theta_scalars_runtime_bound(case)` decorators: @pytest.mark.parametrize('case', ['base', 'small_V', 'tiny_den'])
- **test `test_theta_o1_losses_tiny_V`** [L260-288]: `def test_theta_o1_losses_tiny_V(scale)` decorators: @pytest.mark.parametrize('scale', [3e-10, 1.0])
- **test `test_variance_norm_bound`** [L293-302]: `def test_variance_norm_bound(offset)` decorators: @pytest.mark.parametrize('offset', [100.0, 1000000.0])
- **test `test_ridge_ill_conditioned`** [L306-334]: `def test_ridge_ill_conditioned(case)` decorators: @pytest.mark.parametrize('case', ['well', 'collinear', 'scaled'])
- **test `test_eta_newton_bound`** [L339-357]: `def test_eta_newton_bound(frac)` decorators: @pytest.mark.parametrize('frac', [0.5, 0.9, 0.99])
- **test `test_scoped_eps_max_and_limit_family_only`** [L361-376]: `def test_scoped_eps_max_and_limit_family_only()`
- **test `test_theta_o_bound_rows`** [L379-389]: `def test_theta_o_bound_rows()`

