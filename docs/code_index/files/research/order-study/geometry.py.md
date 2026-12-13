# `research/order-study/geometry.py`

- Source: [research/order-study/geometry.py](../../../../../research/order-study/geometry.py)
- Kind: python
- Lines: 89

## Module docstring

> Exploratory matched-cohort probes. No new samples or gradient training.
> The target is posterior entropy over all 144 states under the known process.

## Imports

### Internal (repo files)

- `from checkpoints import DATA, ROOT, MODEL, torch, oracle, evaluate` -> [research/order-study/checkpoints.py](checkpoints.py.md) (line 14, via same directory)

### External (third-party)

- `numpy` (lines 9)
- `scipy` (lines 10, 11, 12)

### Standard library

- `json` (lines 7)
- `os` (lines 4)
- `pathlib` (lines 8)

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

- **function `probes`** [L17-36]: `def probes(matrices, y)`
- **function `main`** [L39-85]: `def main()`

