# `research/matched-targets-study/period.py`

- Source: [research/matched-targets-study/period.py](../../../../../research/matched-targets-study/period.py)
- Kind: python
- Lines: 81

## Module docstring

> Independent marked period via spanning tree and Smith normal form.

## Imports

### Internal (repo files)

- none

### External (third-party)

- `numpy` (lines 6)
- `scipy` (lines 7)
- `sympy` (lines 8, 9)

### Standard library

- `functools` (lines 2)
- `itertools` (lines 3)
- `math` (lines 4)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/matched-targets-study/run.py](run.py.md) (line 14, import)
- [research/matched-targets-study/test_theory.py](test_theory.py.md) (line 9, import)

## Top-level constants

- `EDGES`
- `INDEX`
- `NEEDED`
- `TRI`

## Classes and functions

- **function `smith`** [L18-23]: `def smith(rows)`
- **function `marked`** [L27-53]: `def marked(edge_ids)` decorators: @lru_cache(maxsize=8192) - None if ineligible; otherwise nonnegative generator of eval(H^1; cycle).
- **function `measure`** [L56-80]: `def measure(profile)` - Collect normalized positive widths; group ties to relative tolerance 1e-10.

