# `tests/hwbm/numcert_common_a.py`

- Source: [tests/hwbm/numcert_common_a.py](../../../../../tests/hwbm/numcert_common_a.py)
- Kind: python
- Lines: 40

## Module docstring

> Job 0297 verifier A: shared assertions. eps_used = max(table, run); a statistic whose run-time
> bound exceeds the executability limit M/100 is asserted NON-EXECUTABLE (family INCONCLUSIVE/
> NUMERICAL), never a silent pass.

## Imports

### Internal (repo files)

- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 9, via same directory)

### External (third-party)

- `numpy` (lines 7)
- `pytest` (lines 8)

### Standard library

- `__future__` (lines 5)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_numcert_a_blocks.py](test_numcert_a_blocks.py.md) (line 16, import)
- [tests/hwbm/test_numcert_a_ln.py](test_numcert_a_ln.py.md) (line 15, import)
- [tests/hwbm/test_numcert_a_theta.py](test_numcert_a_theta.py.md) (line 16, import)

## Top-level constants

- `LOG`

## Classes and functions

- **function `xf`** [L14-16]: `def xf(reason_needed)`
- **function `check`** [L19-23]: `def check(name, err, eps)` - Plain comparison against a fixed bound (components without an a-posteriori block).
- **function `bounded`** [L26-40]: `def bounded(name, err, run, table_eps=0.0)` - err = measured |float64 - reference| (scalar or array), run = eps_run of the same shape.

