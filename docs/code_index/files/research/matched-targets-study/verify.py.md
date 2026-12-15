# `research/matched-targets-study/verify.py`

- Source: [research/matched-targets-study/verify.py](../../../../../research/matched-targets-study/verify.py)
- Kind: python
- Lines: 58

## Module docstring

> No-retraining verification of parameters, conditional profiles and JSON metrics.

## Imports

### Internal (repo files)

- `from run import ARMS, Net, SEEDS, belief, calibrate, draw, dynamics, forecast, inference, panel, target_kernel` -> [research/matched-targets-study/run.py](run.py.md) (line 9, via same directory)
- `from summarize import load_rows` -> [research/matched-targets-study/summarize.py](summarize.py.md) (line 11, via same directory)

### External (third-party)

- `numpy` (lines 6)
- `torch` (lines 7)

### Standard library

- `argparse` (lines 2)
- `json` (lines 3)
- `pathlib` (lines 4)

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

- **function `assert_equal`** [L14-23]: `def assert_equal(a, b)`
- **function `main`** [L26-53]: `def main()`

