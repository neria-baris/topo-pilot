# `research/order-study/verify.py`

- Source: [research/order-study/verify.py](../../../../../research/order-study/verify.py)
- Kind: python
- Lines: 82

## Module docstring

> Offline reproduction of the order study. Use --full for inference and geometry.

## Imports

### Internal (repo files)

- none

### External (third-party)

- `numpy` (lines 11)

### Standard library

- `argparse` (lines 2)
- `csv` (lines 3)
- `hashlib` (lines 4)
- `io` (lines 5)
- `json` (lines 6)
- `pathlib` (lines 7)
- `subprocess` (lines 8)
- `sys` (lines 9)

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

- `HERE`

## Classes and functions

- **function `run`** [L16-21]: `def run(*args, capture=False)`
- **function `compare`** [L24-36]: `def compare(got, expected, label, atol=5e-11)`
- **function `check_json`** [L39-43]: `def check_json(name, atol=5e-11)`
- **function `check_panels`** [L46-55]: `def check_panels()`
- **function `main`** [L58-78]: `def main()`

