# `research/order-study/same_cohort.py`

- Source: [research/order-study/same_cohort.py](../../../../../research/order-study/same_cohort.py)
- Kind: python
- Lines: 75

## Module docstring

> Post-review descriptive bridge on the unpermuted 2048 holdout histories.
> Use four adjacent panels of 512 in draw order, no fitting, training or labels.
> The reference direction is the exact posterior mean direction, not latent truth.

## Imports

### Internal (repo files)

- `from check_loop import verify` -> [research/order-study/audit/check_loop.py](audit/check_loop.py.md) (line 17, via sys.path edit)
- `from e4_output_check import agreement, softmax` -> [research/order-study/audit/e4_output_check.py](audit/e4_output_check.py.md) (line 18, via sys.path edit)
- `from checkpoints import evaluate, oracle, MODEL, DATA, torch` -> [research/order-study/checkpoints.py](checkpoints.py.md) (line 19, via same directory)

### External (third-party)

- `numpy` (lines 14)
- `ripser` (lines 16)
- `scipy` (lines 15)

### Standard library

- `csv` (lines 8)
- `json` (lines 9)
- `os` (lines 5)
- `pathlib` (lines 6)
- `sys` (lines 7)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 13: `str(ROOT / 'audit')` -> `research/order-study/audit`

## Imported by

- none

## Top-level constants

- `ROOT`

## Classes and functions

- **function `persistence`** [L22-26]: `def persistence(x)`
- **function `main`** [L29-71]: `def main()`

