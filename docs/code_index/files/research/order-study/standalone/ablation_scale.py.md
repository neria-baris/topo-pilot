# `research/order-study/standalone/ablation_scale.py`

- Source: [research/order-study/standalone/ablation_scale.py](../../../../../../research/order-study/standalone/ablation_scale.py)
- Kind: python
- Lines: 58

## Module docstring

> Exploratory output-edit calibration. Run alongside replay_holdout.py.
> Uses stored logits and the exact generator only. No training or new histories.

## Imports

### Internal (repo files)

- `import oracle` -> [research/order-study/standalone/oracle.py](oracle.py.md) (line 9, via same directory)
- `from permutation_score import C, circular_residual, prob_x` -> [research/order-study/standalone/permutation_score.py](permutation_score.py.md) (line 10, via same directory)

### External (third-party)

- `numpy` (lines 8)

### Standard library

- `csv` (lines 4)
- `json` (lines 5)
- `pathlib` (lines 6)
- `sys` (lines 7)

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

- **function `main`** [L13-54]: `def main()`

