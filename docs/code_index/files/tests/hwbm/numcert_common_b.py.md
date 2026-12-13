# `tests/hwbm/numcert_common_b.py`

- Source: [tests/hwbm/numcert_common_b.py](../../../../../tests/hwbm/numcert_common_b.py)
- Kind: python
- Lines: 51

## Module docstring

> Shared helpers of verifier B's NUM-CERT files (jobs 0295, 0298): sys.path, mpmath precision, the
> epsilon_used comparison (ruling R-0294-1: max(table, run-time bound), or non-executable).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](../../tools/hwbm/hwbm_config.py.md) (line 16, via sys.path edit)
- `import hwbm_numbound` -> [tools/hwbm/hwbm_numbound.py](../../tools/hwbm/hwbm_numbound.py.md) (line 17, via sys.path edit)

### External (third-party)

- `mpmath` (lines 9)
- `pytest` (lines 10)

### Standard library

- `__future__` (lines 4)
- `pathlib` (lines 6)
- `sys` (lines 7)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 14: `str(_TOOLS)` -> `tools/hwbm`

## Imported by

- [tests/hwbm/test_numcert_b.py](test_numcert_b.py.md) (line 16, import)
- [tests/hwbm/test_numcert_b_oracle.py](test_numcert_b_oracle.py.md) (line 19, import)
- [tests/hwbm/test_numcert_b_ridge_ln.py](test_numcert_b_ridge_ln.py.md) (line 14, import)
- [tests/hwbm/test_numcert_b_ties.py](test_numcert_b_ties.py.md) (line 18, import)

## Top-level constants

- `_TOOLS`

## Classes and functions

- **function `mpf`** [L22-23]: `def mpf(x)`
- **function `tmin`** [L26-28]: `def tmin(tab, *names)` - Smallest certified table epsilon among the named statistics.
- **function `judge`** [L31-41]: `def judge(err, used, run, label)` - err <= used passes. Otherwise eps_run > M/100 is the asserted non-executable outcome
- **function `own`** [L44-51]: `def own(err, bound, label)` - A component against its own a-posteriori bound (ruling point 4).

