# `research/order-study/standalone/permutation_score.py`

- Source: [research/order-study/standalone/permutation_score.py](../../../../../../research/order-study/standalone/permutation_score.py)
- Kind: python
- Lines: 88

## Module docstring

> Score the proposed held-out experiment. This is not a project runner.

## Imports

### Internal (repo files)

- none

### External (third-party)

- `numpy` (lines 11)

### Standard library

- `itertools` (lines 9)
- `sys` (lines 10)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/order-study/matched.py](../matched.py.md) (line 16, import)
- [research/order-study/standalone/ablation_scale.py](ablation_scale.py.md) (line 10, import)
- [research/order-study/standalone/diagnostics.py](diagnostics.py.md) (line 10, import)
- [research/order-study/standalone/measure.py](measure.py.md) (line 4, import)

## Top-level constants

- `C`
- `D`
- `ORDERS`
- `R`

## Classes and functions

- **function `circular_residual`** [L21-23]: `def circular_residual(logits)`
- **function `prob_x`** [L26-29]: `def prob_x(logits)`
- **function `components`** [L32-50]: `def components(oracle_log_probs, model_logits, order_weights)`
- **function `summary`** [L53-60]: `def summary(data)`
- **function `checks`** [L63-81]: `def checks()`

