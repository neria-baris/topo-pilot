# `research/order-study/standalone/experiment.py`

- Source: [research/order-study/standalone/experiment.py](../../../../../../research/order-study/standalone/experiment.py)
- Kind: python
- Lines: 137

## Module docstring

> Run one planned local study. Use the bundled replay for independent analysis.

## Imports

### Internal (repo files)

- `import oracle` -> [research/order-study/standalone/oracle.py](oracle.py.md) (line 11, via same directory)
- `import network` -> [research/order-study/standalone/network.py](network.py.md) (line 11, via same directory)
- `import integrity` -> [research/order-study/standalone/integrity.py](integrity.py.md) (line 11, via same directory)
- `import measure` -> [research/order-study/standalone/measure.py](measure.py.md) (line 11, via same directory)
- `import inference` -> [research/order-study/standalone/inference.py](inference.py.md) (line 11, via same directory)
- `from prepare import test_suite, save` -> [research/order-study/standalone/prepare.py](prepare.py.md) (line 12, via same directory)
- `from network import digest, read` -> [research/order-study/standalone/network.py](network.py.md) (line 13, via same directory)

### External (third-party)

- `numpy` (lines 10)
- `torch` (lines 72)

### Standard library

- `datetime` (lines 9)
- `hashlib` (lines 8)
- `json` (lines 8)
- `os` (lines 2)
- `pathlib` (lines 3)
- `platform` (lines 72)
- `sys` (lines 2)
- `time` (lines 8)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 7: `str(HERE)` -> `research/order-study/standalone`

## Imported by

- [research/order-study/standalone/replay_holdout.py](replay_holdout.py.md) (line 8, import)

## Top-level constants

- `HERE`
- `N`
- `SEED`
- `SEED_LABEL`

## Classes and functions

- **function `now`** [L20-21]: `def now()`
- **function `freeze`** [L24-33]: `def freeze(dest)`
- **function `check_lock`** [L36-44]: `def check_lock(dest)`
- **function `score`** [L47-59]: `def score(h, logits)`
- **function `atomic_npz`** [L62-68]: `def atomic_npz(path, **data)`
- **function `run`** [L71-127]: `def run(archive, dest)`

