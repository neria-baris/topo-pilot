# `research/order-study/standalone/measure.py`

- Source: [research/order-study/standalone/measure.py](../../../../../../research/order-study/standalone/measure.py)
- Kind: python
- Lines: 57

## Module docstring

> Primary and secondary per-history endpoints, with cross-checks.

## Imports

### Internal (repo files)

- `import oracle` -> [research/order-study/standalone/oracle.py](oracle.py.md) (line 3, via same directory)
- `import independent` -> [research/order-study/standalone/independent.py](independent.py.md) (line 3, via same directory)
- `from permutation_score import C, circular_residual, prob_x, components, checks` -> [research/order-study/standalone/permutation_score.py](permutation_score.py.md) (line 4, via same directory)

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

- [research/order-study/standalone/experiment.py](experiment.py.md) (line 11, import)
- [research/order-study/standalone/prepare.py](prepare.py.md) (line 11, import)

## Top-level constants

- none

## Classes and functions

- **function `measure`** [L7-22]: `def measure(logq, z, a)`
- **function `assess`** [L25-30]: `def assess(h, logq, a, z)`
- **function `controls`** [L33-47]: `def controls(h, logq, a)`

