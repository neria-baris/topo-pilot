# `research/matched-targets-study/fixed_chain.py`

- Source: [research/matched-targets-study/fixed_chain.py](../../../../../research/matched-targets-study/fixed_chain.py)
- Kind: python
- Lines: 91

## Module docstring

> A world-grounded chain test on the three public slow-walk networks.

## Imports

### Internal (repo files)

- `import oracle` -> [src/topo_pilot/oracle/__init__.py](../../src/topo_pilot/oracle/__init__.py.md) (line 49, via unique basename) (inside a function)

### External (third-party)

- `checkpoints` (lines 64)
- `numpy` (lines 9)
- `scipy` (lines 10, 11)

### Standard library

- `argparse` (lines 2)
- `csv` (lines 3)
- `hashlib` (lines 4)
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

- line 48: `str(src / 'standalone')` -> not statically determinable
- line 63: `str(src)` -> not statically determinable

## Imported by

- none

## Top-level constants

- none

## Classes and functions

- **function `fixed_chain`** [L14-21]: `def fixed_chain(theta)`
- **function `score`** [L24-39]: `def score(x, moment, chain)`
- **function `main`** [L42-86]: `def main()`

