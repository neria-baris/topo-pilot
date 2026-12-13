# `research/order-study/audit/pairs.py`

- Source: [research/order-study/audit/pairs.py](../../../../../../research/order-study/audit/pairs.py)
- Kind: python
- Lines: 141

## Module docstring

> Read-only audit of completed topo-pilot HWSU, C2 and C2ND endpoint arrays.

## Imports

### Internal (repo files)

- none

### External (third-party)

- `numpy` (lines 14)

### Standard library

- `argparse` (lines 9)
- `hashlib` (lines 10)
- `json` (lines 11)
- `pathlib` (lines 12)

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

- **function `report`** [L17-21]: `def report(path, digest)`
- **function `read_array`** [L24-29]: `def read_array(path, key)`
- **function `pairs`** [L32-75]: `def pairs(root)` - Pair by row index, as in PROTOCOL_HWSU_v1.md section 2.1. Do not sort IDs.
- **function `readout`** [L78-117]: `def readout(root)` - Invert the two threshold arrays of c2_attrib.py and nd_attrib.py.
- **function `oracle`** [L120-130]: `def oracle(root)`

