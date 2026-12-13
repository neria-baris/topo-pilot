# `research/order-study/standalone/test_independent.py`

- Source: [research/order-study/standalone/test_independent.py](../../../../../../research/order-study/standalone/test_independent.py)
- Kind: python
- Lines: 132

## Module docstring

> Synthetic tests for the independent verifier.

## Imports

### Internal (repo files)

- `from independent import verify` -> [research/order-study/standalone/independent.py](independent.py.md) (line 9, via same directory)

### External (third-party)

- `numpy` (lines 7)

### Standard library

- `itertools` (lines 3)
- `json` (lines 4)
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

- **function `dense_reference`** [L12-35]: `def dense_reference(h)`
- **function `assignment_reference`** [L38-80]: `def assignment_reference(logq, weights, logits)`
- **class `IndependentVerificationTest(unittest.TestCase)`** [L83-128]
- **method `IndependentVerificationTest.setUpClass`** [L85-91]: `def setUpClass(cls)` decorators: @classmethod
- **test `IndependentVerificationTest.test_dense_oracle_and_assignment_fit_agree`** [L93-97]: `def test_dense_oracle_and_assignment_fit_agree(self)`
- **test `IndependentVerificationTest.test_repeat_orders_have_equal_probability`** [L99-106]: `def test_repeat_orders_have_equal_probability(self)`
- **test `IndependentVerificationTest.test_oracle_predictor_attains_primary_score_and_information_ceiling`** [L108-112]: `def test_oracle_predictor_attains_primary_score_and_information_ceiling(self)`
- **test `IndependentVerificationTest.test_rejects_swapped_prediction_rows`** [L114-118]: `def test_rejects_swapped_prediction_rows(self)`
- **test `IndependentVerificationTest.test_rejects_wrong_weights`** [L120-123]: `def test_rejects_wrong_weights(self)`
- **test `IndependentVerificationTest.test_rejects_wrong_ablation_score`** [L125-128]: `def test_rejects_wrong_ablation_score(self)`

