# `research/order-study/test_review.py`

- Source: [research/order-study/test_review.py](../../../../../research/order-study/test_review.py)
- Kind: python
- Lines: 64

## Module docstring

> Small independent examples for the controls added during revision.

## Imports

### Internal (repo files)

- `from matched import D, additive` -> [research/order-study/matched.py](matched.py.md) (line 3, via same directory)
- `from ipf_check import project` -> [research/order-study/ipf_check.py](ipf_check.py.md) (line 4, via same directory)
- `import oracle_design` -> [research/order-study/oracle_design.py](oracle_design.py.md) (line 6, via same directory)

### External (third-party)

- `numpy` (lines 5)

### Standard library

- `unittest` (lines 2)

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

- **function `softmax`** [L9-11]: `def softmax(x)`
- **class `ReviewTests(unittest.TestCase)`** [L14-60]
- **method `ReviewTests.setUp`** [L15-17]: `def setUp(self)`
- **test `ReviewTests.test_projection_fixes_additive_logits`** [L19-23]: `def test_projection_fixes_additive_logits(self)`
- **test `ReviewTests.test_projection_preserves_moments_and_decomposes_kl`** [L25-38]: `def test_projection_preserves_moments_and_decomposes_kl(self)`
- **test `ReviewTests.test_invariance_to_labeling_and_logit_offsets`** [L40-45]: `def test_invariance_to_labeling_and_logit_offsets(self)`
- **test `ReviewTests.test_joint_output_recovers_the_posterior_across_both_tasks`** [L47-60]: `def test_joint_output_recovers_the_posterior_across_both_tasks(self)`

