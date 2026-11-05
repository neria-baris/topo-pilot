# `tests/hwbm/test_numcert_a_theta.py`

- Source: [tests/hwbm/test_numcert_a_theta.py](../../../../../tests/hwbm/test_numcert_a_theta.py)
- Kind: python
- Lines: 336

## Module docstring

> Job 0297 (verifier A): NUM-CERT against 60-digit references, eps_used = max(table, run)
> (probability differences, Theta, stage O).
> Reference helpers: numcert_ref_a.py; bounds: hwbm_numbound.

## Imports

### Internal (repo files)

- `from numcert_common_a import LOG, bounded, check, xf` -> [tests/hwbm/numcert_common_a.py](numcert_common_a.py.md) (line 16, via same directory)
- `from numcert_ref_a import *` -> [tests/hwbm/numcert_ref_a.py](numcert_ref_a.py.md) (line 17, via same directory)
- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 18, via same directory)
- `from topo_pilot.analysis import x4f_scores` -> [src/topo_pilot/analysis/x4f_scores.py](../../src/topo_pilot/analysis/x4f_scores.py.md) (line 111, via package root) (inside a function)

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
- **function `_dirichlet`** [L32-34]: `def _dirichlet(rng, n, k=36, conc=0.3)`
- **test `test_a_rad_placebo`** [L38-73]: `def test_a_rad_placebo(table, scale)` decorators: @pytest.mark.parametrize('scale', [1.0, 1e-06, 1e-12, 1e-14]) - a_rad and placebo_effects vs a_rad_bound / the same ratio bound. q+ - q- is ~scale.
- **test `test_a_rad_den_zero_is_nan`** [L76-79]: `def test_a_rad_den_zero_is_nan()`
- **test `test_entropy_rows_and_discrete_fractions`** [L82-105]: `def test_entropy_rows_and_discrete_fractions(table)`
- **function `_theta_inputs`** [L109-156]: `def _theta_inputs(seed, vscale=1.0, den_scale=1.0)`
- **function `_theta_reference`** [L159-228]: `def _theta_reference(frozen, rows, tg_c)` - All 28 statistics in 60 digits from the same float inputs (maps, rows, Y_cal).
- **function `F_float`** [L231-232]: `def F_float(a)`
- **function `_disk_mp`** [L235-241]: `def _disk_mp(Fm)`
- **function `_simplex_mp`** [L244-255]: `def _simplex_mp(Fm)`
- **test `test_theta_scalars`** [L259-292]: `def test_theta_scalars(table, case)` decorators: @pytest.mark.parametrize('case', ['base', 'small_V', 'tiny_V', 'tiny_den']) - Every Theta scalar: err <= eps_used = max(table, eps_run) or asserted non-executable.
- **test `test_stage_o_scalar_arithmetic`** [L296-318]: `def test_stage_o_scalar_arithmetic(table)` - Omega/S/H/kappa_E/Delta are the same row arithmetic: increment, normalised loss, d2.
- **test `test_stage_o_increment_small_V_O1_losses`** [L321-336]: `def test_stage_o_increment_small_V_O1_losses()` - Increment (l_base - l_full)/V with V ~ 3e-10 and O(1) losses: err vs increment_err.

