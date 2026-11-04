# `tests/hwbm/test_b_ln.py`

- Source: [tests/hwbm/test_b_ln.py](../../../../../tests/hwbm/test_b_ln.py)
- Kind: python
- Lines: 163

## Module docstring

> Author B: LayerNorm closed forms, annihilating head, LN-mediated logits (contract section 8).

## Imports

### Internal (repo files)

- `import hwbm_ln` -> [tools/hwbm/hwbm_ln.py](../../tools/hwbm/hwbm_ln.py.md) (line 13, via sys.path edit)

### External (third-party)

- `numpy` (lines 8)
- `pytest` (lines 9)

### Standard library

- `__future__` (lines 3)
- `pathlib` (lines 6)
- `sys` (lines 5)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 11: `str(Path(__file__).resolve().parents[2] / 'tools' / 'hwbm')` -> `tools/hwbm`

## Imported by

- none

## Top-level constants

- none

## Classes and functions

- **function `J`** [L16-17]: `def J(d)`
- **function `toy`** [L20-27]: `def toy(d=16, n=7, seed=3)`
- **test `test_sigma_hand_case`** [L30-32]: `def test_sigma_hand_case()`
- **test `test_sigma_eps_and_shift_invariance`** [L35-41]: `def test_sigma_eps_and_shift_invariance()`
- **test `test_ln_out_identity_case`** [L44-47]: `def test_ln_out_identity_case()`
- **test `test_ln_out_scale_invariance_eps0`** [L50-52]: `def test_ln_out_scale_invariance_eps0()`
- **test `test_ln_out_matches_torch_layer_norm`** [L55-62]: `def test_ln_out_matches_torch_layer_norm()`
- **test `test_closed_form_logits_identity_head`** [L65-69]: `def test_closed_form_logits_identity_head()`
- **test `test_closed_form_logits_equals_ln_out_times_wu`** [L72-76]: `def test_closed_form_logits_equals_ln_out_times_wu()`
- **test `test_softmax_and_agreement`** [L79-86]: `def test_softmax_and_agreement()`
- **test `test_annihilating_head_kills_carrier_direction`** [L89-93]: `def test_annihilating_head_kills_carrier_direction()`
- **test `test_annihilating_head_is_projection_of_wu`** [L96-103]: `def test_annihilating_head_is_projection_of_wu()`
- **test `test_annihilating_head_empty_span_returns_wu`** [L106-108]: `def test_annihilating_head_empty_span_returns_wu()`
- **test `test_ln_mediated_no_change_when_apm_equals_a`** [L111-115]: `def test_ln_mediated_no_change_when_apm_equals_a()`
- **test `test_ln_mediated_scale_case_eps0`** [L118-129]: `def test_ln_mediated_scale_case_eps0()` - eps = 0: LayerNorm is scale invariant, and the closed form (valid when Wp annihilates
- **test `test_ln_mediated_equals_true_patched_computation`** [L132-142]: `def test_ln_mediated_equals_true_patched_computation()` - Independent route: Wp applied to the real LayerNorm of the patched state.
- **test `test_direct_ln_patch_delta_annihilated`** [L145-154]: `def test_direct_ln_patch_delta_annihilated()`
- **test `test_pure_no_mutation`** [L157-163]: `def test_pure_no_mutation()`

