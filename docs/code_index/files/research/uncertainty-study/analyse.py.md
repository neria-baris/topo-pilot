# `research/uncertainty-study/analyse.py`

- Source: [research/uncertainty-study/analyse.py](../../../../../research/uncertainty-study/analyse.py)
- Kind: python
- Lines: 279

## Module docstring

> Pre-evaluation implementation of F1; no model selection or threshold tuning.

## Imports

### Internal (repo files)

- `from core import *` -> [research/uncertainty-study/core.py](core.py.md) (line 2, via same directory)
- `from solver import _damped_newton` -> [research/uncertainty-study/solver.py](solver.py.md) (line 4, via same directory)

### External (third-party)

- `scipy` (lines 3)

### Standard library

- `collections` (lines 5)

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

- **function `desc`** [L10-10]: `def desc(x)`
- **function `ci`** [L11-11]: `def ci(x)`
- **function `cor`** [L12-12]: `def cor(a, b)`
- **function `clean`** [L13-20]: `def clean(x)`
- **function `fetch`** [L21-26]: `def fetch(k, arm)`
- **function `states`** [L28-34]: `def states(h, k, m)` decorators: @torch.inference_mode()
- **function `dataset`** [L35-42]: `def dataset(k, B=False)`
- **function `tilt`** [L43-65]: `def tilt(b, tgt)`
- **function `spin`** [L66-68]: `def spin(t)`
- **function `ridge`** [L69-76]: `def ridge(x, y)`
- **function `r2`** [L77-78]: `def r2(y, yp)`
- **function `boot`** [L79-82]: `def boot(x, k)`
- **function `regress`** [L83-97]: `def regress(y, features, k, storage, tag)`
- **function `triple`** [L98-98]: `def triple(dp, dq)`
- **function `acg`** [L99-101]: `def acg(v)`
- **function `report`** [L102-105]: `def report(dp, dq)`
- **function `plane_residual`** [L106-107]: `def plane_residual(dp, t)`
- **function `testA`** [L108-220]: `def testA(k)`
- **function `testB`** [L222-264]: `def testB(k)`

