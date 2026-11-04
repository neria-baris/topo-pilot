# `tests/hwbm/test_a_oracle_math.py`

- Source: [tests/hwbm/test_a_oracle_math.py](../../../../../tests/hwbm/test_a_oracle_math.py)
- Kind: python
- Lines: 274

## Module docstring

> Author A (job 0271): circular moments, max-ent eta, polygon cap, I-projection, harmonics.

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 17, via same directory)

### External (third-party)

- `numpy` (lines 11)
- `pytest` (lines 12)

### Standard library

- `__future__` (lines 6)
- `fractions` (lines 9)
- `math` (lines 8)
- `pathlib` (lines 14)
- `sys` (lines 13)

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

- `TH`
- `U`

## Classes and functions

- **function `ref_mu`** [L23-24]: `def ref_mu(pi, k)`
- **function `ref_pi_eta`** [L27-29]: `def ref_pi_eta(eta)`
- **function `onehot`** [L32-35]: `def onehot(x, n=1)`
- **test `test_fourier_point_mass_and_uniform`** [L38-45]: `def test_fourier_point_mass_and_uniform()`
- **test `test_fourier_two_point_mass_and_k6_real`** [L48-59]: `def test_fourier_two_point_mass_and_k6_real()`
- **test `test_fourier_no_mutation_and_determinism`** [L62-67]: `def test_fourier_no_mutation_and_determinism()`
- **test `test_cell_marginal_onehot`** [L70-77]: `def test_cell_marginal_onehot()`
- **test `test_kappa_psibar_and_zero_rule`** [L80-86]: `def test_kappa_psibar_and_zero_rule()`
- **test `test_transition_multiplier_known_and_exact`** [L89-106]: `def test_transition_multiplier_known_and_exact()`
- **test `test_multiplier_vs_brute_force_T`** [L109-131]: `def test_multiplier_vs_brute_force_T()` - O-1 on a toy kernel: stay w.p. p else one of 4 neighbours; axial moves reflect (circular coord kept).
- **test `test_polygon_radial`** [L134-150]: `def test_polygon_radial()`
- **test `test_cap_moment`** [L153-165]: `def test_cap_moment()`
- **test `test_max_ent_eta_known`** [L168-173]: `def test_max_ent_eta_known()`
- **test `test_max_ent_eta_round_trip`** [L177-183]: `def test_max_ent_eta_round_trip(eta0)` decorators: @pytest.mark.parametrize('eta0', [(1.0, 0.0), (0.0, -2.0), (1.5, 0.7), (-0.3, 0.2), (4.0, 3.0)])
- **test `test_max_ent_eta_moment_match_on_capped_random`** [L186-195]: `def test_max_ent_eta_moment_match_on_capped_random()`
- **test `test_max_ent_eta_polygon_boundary`** [L198-212]: `def test_max_ent_eta_polygon_boundary()` - Capped vertex moment 0.99: iterations bounded by 200; uncapped vertex cannot converge.
- **test `test_maxent_moments`** [L215-224]: `def test_maxent_moments()`
- **function `_toy_b`** [L227-231]: `def _toy_b(w0, w6)`
- **test `test_i_projection_two_cell_closed_form`** [L234-246]: `def test_i_projection_two_cell_closed_form()`
- **test `test_i_projection_constraints_random`** [L249-261]: `def test_i_projection_constraints_random()`
- **test `test_harmonic_basis`** [L264-274]: `def test_harmonic_basis()`

