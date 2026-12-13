# `research/order-study/audit/check_loop.py`

- Source: [research/order-study/audit/check_loop.py](../../../../../../research/order-study/audit/check_loop.py)
- Kind: python
- Lines: 125

## Module docstring

> Check the link between the GF(47) angle and GF(2) persistence on E4 cylinder O.

## Imports

### Internal (repo files)

- `from e4_output_check import load, agreement, ph` -> [research/order-study/audit/e4_output_check.py](e4_output_check.py.md) (line 18, via same directory)

### External (third-party)

- `numpy` (lines 14)
- `ripser` (lines 16)
- `scipy` (lines 15)

### Standard library

- `csv` (lines 9)
- `json` (lines 10)
- `os` (lines 7)
- `pathlib` (lines 11)
- `sys` (lines 8)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 17: `str(Path(__file__).resolve().parent)` -> `research/order-study/audit`

## Imported by

- [research/order-study/same_cohort.py](../same_cohort.py.md) (line 17, import)

## Top-level constants

- none

## Classes and functions

- **function `verify`** [L21-94]: `def verify(points, target)`
- **function `run`** [L97-121]: `def run(root)`

