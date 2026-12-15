# `research/topology-study/world.py`

- Source: [research/topology-study/world.py](../../../../../research/topology-study/world.py)
- Kind: python
- Lines: 107

## Module docstring

> Partial-observation lattice. Adapted from the preceding TOPO-PILOT scripts under LICENSE.

## Imports

### Internal (repo files)

- `from net import TransformerLM, ModelConfig` -> [research/topology-study/net.py](net.py.md) (line 4, via same directory)

### External (third-party)

- `numpy` (lines 2)
- `torch` (lines 2, 5)

### Standard library

- `datetime` (lines 2)
- `hashlib` (lines 2)
- `math` (lines 2)
- `pathlib` (lines 3)
- `sys` (lines 2)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/topology-study/evaluate.py](evaluate.py.md) (line 1, import)

## Top-level constants

- none

## Classes and functions

- **function `check`** [L9-13]: `def check(file='LOCK.sha256')`
- **function `digest`** [L14-14]: `def digest(f)`
- **function `stamp`** [L15-15]: `def stamp()`
- **function `say`** [L16-16]: `def say(*a)`
- **function `wrap`** [L17-17]: `def wrap(x)`
- **function `perm`** [L18-18]: `def perm(seed)`
- **function `tokens`** [L19-19]: `def tokens(h, seed)`
- **function `model`** [L20-21]: `def model(seed)`
- **function `settings`** [L22-34]: `def settings(arm, seed)`
- **function `histories`** [L35-49]: `def histories(arm, seed, n, r, held=False)` - Reversible kernel, stationary time 31. Draw emissions backwards then reverse.
- **function `predict`** [L50-58]: `def predict(arm, seed, h)`
- **function `preflight`** [L59-76]: `def preflight()`
- **function `train`** [L77-103]: `def train(arm, seed)`

