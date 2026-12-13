# `research/order-study/standalone/network.py`

- Source: [research/order-study/standalone/network.py](../../../../../../research/order-study/standalone/network.py)
- Kind: python
- Lines: 134

## Module docstring

> Read-only inference and calibration checks for the archived slow-walk fits.

## Imports

### Internal (repo files)

- `import oracle` -> [research/order-study/standalone/oracle.py](oracle.py.md) (line 6, via same directory)

### External (third-party)

- `numpy` (lines 5)
- `torch` (lines 76, 77, 114)

### Standard library

- `hashlib` (lines 3)
- `json` (lines 4)
- `pathlib` (lines 2)
- `platform` (lines 114)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/order-study/checkpoints.py](../checkpoints.py.md) (line 18, import)
- [research/order-study/standalone/experiment.py](experiment.py.md) (line 11, import)
- [research/order-study/standalone/experiment.py](experiment.py.md) (line 13, import)
- [research/order-study/standalone/integrity.py](integrity.py.md) (line 5, import)
- [research/order-study/standalone/integrity.py](integrity.py.md) (line 75, import)
- [research/order-study/standalone/prepare.py](prepare.py.md) (line 11, import)
- [research/order-study/standalone/replay_holdout.py](replay_holdout.py.md) (line 11, import)

## Top-level constants

- `MODEL`
- `WORLD`

## Classes and functions

- **function `digest`** [L14-19]: `def digest(path)`
- **function `read`** [L22-23]: `def read(path)`
- **function `folder`** [L26-27]: `def folder(archive)`
- **function `artifacts`** [L30-63]: `def artifacts(archive, key)`
- **function `archived`** [L66-71]: `def archived(archive)`
- **function `predict`** [L74-110]: `def predict(archive, key, h)` - Reconstruct the four blocks without importing the project code.
- **function `identity`** [L113-134]: `def identity(archive)`

