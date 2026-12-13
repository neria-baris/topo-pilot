# `research/order-study/checkpoints.py`

- Source: [research/order-study/checkpoints.py](../../../../../research/order-study/checkpoints.py)
- Kind: python
- Lines: 83

## Module docstring

> Recover all synthetic slow-walk predictions from portable float32 parameters.

## Imports

### Internal (repo files)

- `import oracle` -> [research/order-study/standalone/oracle.py](standalone/oracle.py.md) (line 17, via sys.path edit)
- `from network import MODEL, artifacts, digest` -> [research/order-study/standalone/network.py](standalone/network.py.md) (line 18, via sys.path edit)

### External (third-party)

- `numpy` (lines 11)
- `torch` (lines 12, 13)

### Standard library

- `argparse` (lines 8)
- `hashlib` (lines 7)
- `json` (lines 9)
- `pathlib` (lines 6)
- `sys` (lines 10)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 16: `str(ROOT / 'standalone')` -> `research/order-study/standalone`

## Imported by

- [research/order-study/geometry.py](geometry.py.md) (line 14, import)
- [research/order-study/same_cohort.py](same_cohort.py.md) (line 19, import)

## Top-level constants

- `DATA`
- `ROOT`

## Classes and functions

- **function `evaluate`** [L23-45]: `def evaluate(h, perm, d, return_residual=False)`
- **function `main`** [L48-79]: `def main()`

