# `research/order-study/standalone/integrity.py`

- Source: [research/order-study/standalone/integrity.py](../../../../../../research/order-study/standalone/integrity.py)
- Kind: python
- Lines: 85

## Module docstring

> History screening against the archived digest union and the three fits.

## Imports

### Internal (repo files)

- `from network import digest, read, folder, artifacts, MODEL` -> [research/order-study/standalone/network.py](network.py.md) (line 5, via same directory)
- `from oracle import expand` -> [research/order-study/standalone/oracle.py](oracle.py.md) (line 6, via same directory)
- `from network import archived` -> [research/order-study/standalone/network.py](network.py.md) (line 75, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 4)

### Standard library

- `hashlib` (lines 2)
- `pathlib` (lines 3)
- `zipfile` (lines 2)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/order-study/standalone/experiment.py](experiment.py.md) (line 11, import)

## Top-level constants

- `REG`
- `SHA`

## Classes and functions

- **function `scan`** [L12-38]: `def scan(archive, needles)`
- **function `orbit_rows`** [L41-45]: `def orbit_rows(hist)`
- **function `history_check`** [L48-85]: `def history_check(archive, h)`

