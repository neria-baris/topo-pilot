# `research/order-study/ipf_check.py`

- Source: [research/order-study/ipf_check.py](../../../../../research/order-study/ipf_check.py)
- Kind: python
- Lines: 90

## Module docstring

> IPF projection of weighted order-conditional distributions onto additive logits.

## Imports

### Internal (repo files)

- `import oracle` -> [research/order-study/standalone/oracle.py](standalone/oracle.py.md) (line 74, via sys.path edit) (inside a function)

### External (third-party)

- `numpy` (lines 7)

### Standard library

- `itertools` (lines 3)
- `pathlib` (lines 4)
- `sys` (lines 5)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 73: `str(standalone)` -> `research/order-study/standalone`

## Imported by

- [research/order-study/matched.py](matched.py.md) (line 12, import)
- [research/order-study/test_review.py](test_review.py.md) (line 4, import)

## Top-level constants

- `ORDERS`

## Classes and functions

- **function `_moments`** [L13-22]: `def _moments(probabilities, weights)` - Return slot-item-outcome joint masses under the supplied order weights.
- **function `project`** [L25-67]: `def project(q, a, tol=2e-13, max_iter=100000)` - IPF-project q[n,24,6] onto additive slot-by-item logits.
- **function `_self_check`** [L70-86]: `def _self_check()` - Check eight saved histories against the standalone exact HMM oracle.

