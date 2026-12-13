# `research/order-study/standalone/replay_holdout.py`

- Source: [research/order-study/standalone/replay_holdout.py](../../../../../../research/order-study/standalone/replay_holdout.py)
- Kind: python
- Lines: 64

## Module docstring

> Post-run replay aid. Keep next to experiment.py.
> Use Python 3.10+ and NumPy. No project checkout, torch or network needed.

## Imports

### Internal (repo files)

- `import experiment` -> [research/order-study/standalone/experiment.py](experiment.py.md) (line 8, via same directory)
- `import oracle` -> [research/order-study/standalone/oracle.py](oracle.py.md) (line 10, via same directory)
- `from network import digest, read` -> [research/order-study/standalone/network.py](network.py.md) (line 11, via same directory)

### External (third-party)

- `numpy` (lines 9)

### Standard library

- `hashlib` (lines 12)
- `pathlib` (lines 5)
- `sys` (lines 4)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 7: `str(HERE)` -> `research/order-study/standalone`

## Imported by

- none

## Top-level constants

- `HERE`

## Classes and functions

- **function `main`** [L15-60]: `def main()`

