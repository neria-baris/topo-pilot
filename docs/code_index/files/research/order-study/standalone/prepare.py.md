# `research/order-study/standalone/prepare.py`

- Source: [research/order-study/standalone/prepare.py](../../../../../../research/order-study/standalone/prepare.py)
- Kind: python
- Lines: 50

## Module docstring

> Prepare a local precision record using only prior rows, never fresh samples.

## Imports

### Internal (repo files)

- `import network` -> [research/order-study/standalone/network.py](network.py.md) (line 11, via same directory)
- `import oracle` -> [research/order-study/standalone/oracle.py](oracle.py.md) (line 11, via same directory)
- `import measure` -> [research/order-study/standalone/measure.py](measure.py.md) (line 11, via same directory)
- `import inference` -> [research/order-study/standalone/inference.py](inference.py.md) (line 11, via same directory)

### External (third-party)

- `numpy` (lines 10)

### Standard library

- `datetime` (lines 8)
- `json` (lines 7)
- `os` (lines 2)
- `pathlib` (lines 3)
- `sys` (lines 2)
- `unittest` (lines 9)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 6: `str(Path(__file__).resolve().parent)` -> `research/order-study/standalone`

## Imported by

- [research/order-study/standalone/experiment.py](experiment.py.md) (line 12, import)

## Top-level constants

- none

## Classes and functions

- **function `save`** [L14-16]: `def save(path, obj)`
- **function `test_suite`** [L19-24]: `def test_suite()`
- **function `run`** [L27-46]: `def run(archive, dest)`

