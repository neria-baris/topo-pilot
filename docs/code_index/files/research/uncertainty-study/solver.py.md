# `research/uncertainty-study/solver.py`

- Source: [research/uncertainty-study/solver.py](../../../../../research/uncertainty-study/solver.py)
- Kind: python
- Lines: 43

## Module docstring

(none)

## Imports

### Internal (repo files)

- none

### External (third-party)

- `numpy` (lines 2)

### Standard library

- none

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/uncertainty-study/analyse.py](analyse.py.md) (line 4, import)

## Top-level constants

- none

## Classes and functions

- **function `_damped_newton`** [L3-43]: `def _damped_newton(fun, target, x0, tol, max_iter, bound=1000.0)` - Per-row damped Newton on fun(x, idx) = target[idx]; fun returns (value[k,2], jac[k,2,2])

