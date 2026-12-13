# `research/order-study/standalone/independent.py`

- Source: [research/order-study/standalone/independent.py](../../../../../../research/order-study/standalone/independent.py)
- Kind: python
- Lines: 135

## Module docstring

> Small-batch verification of the slow-walk permutation experiment.

## Imports

### Internal (repo files)

- none

### External (third-party)

- `numpy` (lines 5)

### Standard library

- `itertools` (lines 3)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/order-study/standalone/measure.py](measure.py.md) (line 3, import)
- [research/order-study/standalone/test_independent.py](test_independent.py.md) (line 9, import)

## Top-level constants

- `ATOL`
- `ORDERS`
- `PHASE`

## Classes and functions

- **function `_advance`** [L13-22]: `def _advance(belief)` - Apply the reflecting vertical and periodic horizontal slow walk.
- **function `_oracle`** [L25-48]: `def _oracle(h)` - Filter all labeled orders and return predictive log laws and orbit weights.
- **function `_interaction`** [L51-62]: `def _interaction(log_joint)`
- **function `_log_normalize`** [L65-66]: `def _log_normalize(values)`
- **function `_horizontal`** [L69-70]: `def _horizontal(log_joint)`
- **function `_checking_metrics`** [L73-103]: `def _checking_metrics(logq, weights, logits)`
- **function `verify`** [L106-135]: `def verify(h, logq, weights, logits, metrics)` - Raise on disagreement and return the maximum absolute error per array.

