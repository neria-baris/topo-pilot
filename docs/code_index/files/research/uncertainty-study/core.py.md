# `research/uncertainty-study/core.py`

- Source: [research/uncertainty-study/core.py](../../../../../research/uncertainty-study/core.py)
- Kind: python
- Lines: 151

## Module docstring

> F1 frozen training and sensor. No other project data required.

## Imports

### Internal (repo files)

- `from net import ModelConfig, TransformerLM` -> [research/uncertainty-study/net.py](net.py.md) (line 7, via same directory)

### External (third-party)

- `numpy` (lines 4)
- `torch` (lines 5, 6)

### Standard library

- `datetime` (lines 3)
- `hashlib` (lines 3)
- `json` (lines 3)
- `math` (lines 3)
- `os` (lines 3)
- `pathlib` (lines 2)
- `sys` (lines 3)
- `time` (lines 3)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/uncertainty-study/analyse.py](analyse.py.md) (line 2, import)

## Top-level constants

- `PHI`
- `PLAN`
- `RNG`
- `TH`
- `U`

## Classes and functions

- **function `cycle`** [L18-18]: `def cycle(a)`
- **function `sigma`** [L19-19]: `def sigma(k)`
- **function `perm`** [L20-20]: `def perm(k)`
- **function `stamp`** [L21-21]: `def stamp()`
- **function `hasharr`** [L22-22]: `def hasharr(x)`
- **function `digest`** [L23-23]: `def digest(p)`
- **function `checklock`** [L24-28]: `def checklock(file='LOCK.sha256')`
- **function `sensor`** [L29-35]: `def sensor(sig)`
- **function `sample`** [L36-48]: `def sample(n, r, sig, length)` - Independent stationary starts. Blocked emission draws by CDF; rejected y walks stay.
- **function `filtering`** [L49-57]: `def filtering(h, sig)`
- **function `shift`** [L58-58]: `def shift(h)`
- **function `mx`** [L59-59]: `def mx(b)`
- **function `continuation`** [L60-64]: `def continuation(b, joint)`
- **function `model`** [L65-67]: `def model(k)`
- **function `tokens`** [L68-69]: `def tokens(h, k)`
- **function `canonical`** [L70-70]: `def canonical(z, k)`
- **function `training_data`** [L71-77]: `def training_data(k, arm)`
- **function `precheck`** [L78-111]: `def precheck()`
- **function `train`** [L112-146]: `def train(idx)`

