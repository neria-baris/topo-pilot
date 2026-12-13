# `research/order-study/standalone/test_inference.py`

- Source: [research/order-study/standalone/test_inference.py](../../../../../../research/order-study/standalone/test_inference.py)
- Kind: python
- Lines: 162

## Module docstring

> Artificial score vectors exercise the paired inference contract.

## Imports

### Internal (repo files)

- `from inference import analyze, pilot` -> [research/order-study/standalone/inference.py](inference.py.md) (line 9, via same directory)

### External (third-party)

- `numpy` (lines 7)

### Standard library

- `json` (lines 3)
- `statistics` (lines 4)
- `unittest` (lines 5)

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

- none

## Classes and functions

- **function `_scores`** [L12-27]: `def _scores(e, d)`
- **class `InferenceTests(unittest.TestCase)`** [L30-158]
- **test `InferenceTests.test_intersections_and_zero_boundary`** [L31-49]: `def test_intersections_and_zero_boundary(self)`
- **test `InferenceTests.test_paired_bootstrap_matches_single_draw_matrix`** [L51-91]: `def test_paired_bootstrap_matches_single_draw_matrix(self)`
- **test `InferenceTests.test_top_energy_exclusion_uses_fixed_size_and_stable_ties`** [L93-105]: `def test_top_energy_exclusion_uses_fixed_size_and_stable_ties(self)`
- **test `InferenceTests.test_exact_oracle_and_additive_residual_controls`** [L107-119]: `def test_exact_oracle_and_additive_residual_controls(self)`
- **test `InferenceTests.test_zero_energy_and_empty_retained_draws_serialize_as_null`** [L121-130]: `def test_zero_energy_and_empty_retained_draws_serialize_as_null(self)`
- **test `InferenceTests.test_pilot_projected_precision`** [L132-144]: `def test_pilot_projected_precision(self)`
- **test `InferenceTests.test_invalid_data_and_unpaired_oracles_fail`** [L146-158]: `def test_invalid_data_and_unpaired_oracles_fail(self)`

