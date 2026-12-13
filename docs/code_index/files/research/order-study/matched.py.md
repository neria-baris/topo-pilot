# `research/order-study/matched.py`

- Source: [research/order-study/matched.py](../../../../../research/order-study/matched.py)
- Kind: python
- Lines: 127

## Module docstring

> Post-review controls on the used sample. No new decision or model training.
> Fit a separate saturated item-by-slot multinomial-logit family per group.
> Use exact order probabilities and the horizontal task for every reported loss.

## Imports

### Internal (repo files)

- `from ipf_check import project` -> [research/order-study/ipf_check.py](ipf_check.py.md) (line 12, via same directory)
- `from permutation_score import D, prob_x, circular_residual, C` -> [research/order-study/standalone/permutation_score.py](standalone/permutation_score.py.md) (line 16, via sys.path edit)
- `import oracle` -> [research/order-study/standalone/oracle.py](standalone/oracle.py.md) (line 17, via sys.path edit)

### External (third-party)

- `numpy` (lines 11)

### Standard library

- `json` (lines 7)
- `os` (lines 8)
- `pathlib` (lines 5)
- `sys` (lines 6)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 15: `str(ROOT / 'standalone')` -> `research/order-study/standalone`

## Imported by

- [research/order-study/test_review.py](test_review.py.md) (line 3, import)

## Top-level constants

- `DATA`
- `ROOT`
- `X`
- `XX`

## Classes and functions

- **function `additive`** [L25-49]: `def additive(t, a)` - Newton solution in an orthonormal design with class six as reference.
- **function `bootstrap`** [L52-64]: `def bootstrap(values)`
- **function `analyze`** [L67-121]: `def analyze()`

