# `research/order-study/standalone/test_oracle.py`

- Source: [research/order-study/standalone/test_oracle.py](../../../../../../research/order-study/standalone/test_oracle.py)
- Kind: python
- Lines: 129

## Module docstring

> Synthetic checks against direct cylinder and forward-likelihood calculations.

## Imports

### Internal (repo files)

- `from oracle import draw, evaluate, expand, process, recency` -> [research/order-study/standalone/oracle.py](oracle.py.md) (line 8, via same directory)

### External (third-party)

- `numpy` (lines 6)

### Standard library

- `itertools` (lines 3)
- `unittest` (lines 4)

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

- **function `toy_histories`** [L11-17]: `def toy_histories()`
- **class `OracleTests(unittest.TestCase)`** [L20-125]
- **test `OracleTests.test_process_matches_coordinate_definition`** [L21-44]: `def test_process_matches_coordinate_definition(self)`
- **test `OracleTests.test_draw_repeats_a_direct_inverse_cdf_simulation`** [L46-66]: `def test_draw_repeats_a_direct_inverse_cdf_simulation(self)`
- **test `OracleTests.test_expand_keeps_labeled_repeats_and_outside_positions`** [L68-77]: `def test_expand_keeps_labeled_repeats_and_outside_positions(self)`
- **test `OracleTests.test_evaluate_matches_unscaled_densely_filtered_histories`** [L79-99]: `def test_evaluate_matches_unscaled_densely_filtered_histories(self)`
- **test `OracleTests.test_recency_matches_a_scalar_recurrence`** [L101-115]: `def test_recency_matches_a_scalar_recurrence(self)`
- **test `OracleTests.test_array_validation_and_empty_batch`** [L117-125]: `def test_array_validation_and_empty_batch(self)`

