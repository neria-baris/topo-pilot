# `research/order-study/audit/history_audit.py`

- Source: [research/order-study/audit/history_audit.py](../../../../../../research/order-study/audit/history_audit.py)
- Kind: python
- Lines: 174

## Module docstring

> Recompute oracle scales and compare short-window controls in topo-pilot.

## Imports

### Internal (repo files)

- none

### External (third-party)

- `numpy` (lines 24)

### Standard library

- `__future__` (lines 14)
- `csv` (lines 16)
- `json` (lines 17)
- `os` (lines 18)
- `pathlib` (lines 20)
- `sys` (lines 19)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/order-study/audit/memory_profile.py](memory_profile.py.md) (line 23, import)

## Top-level constants

- `CENTERS`
- `FIELDS`
- `PHASE`
- `STATES`
- `TOKEN`
- `WINDOWS`
- `WORLDS`

## Classes and functions

- **function `coords`** [L38-39]: `def coords(n)`
- **function `distances`** [L48-51]: `def distances(points)`
- **function `law`** [L54-58]: `def law(sigma, p)`
- **function `filter_suffix`** [L61-67]: `def filter_suffix(h, k, t, e)`
- **function `unit`** [L70-73]: `def unit(z)`
- **function `dot`** [L76-77]: `def dot(a, b)`
- **function `histories`** [L80-82]: `def histories(path)`
- **function `read_json`** [L85-86]: `def read_json(path)`
- **function `se`** [L89-90]: `def se(x)`
- **function `emit`** [L93-100]: `def emit(writer, world, metric, source, oracle, values, **extra)`
- **function `phase_audit`** [L103-133]: `def phase_audit(writer, path, name, sigma, p)`
- **function `pair_audit`** [L136-162]: `def pair_audit(writer, path)`
- **function `main`** [L165-170]: `def main(root)`

