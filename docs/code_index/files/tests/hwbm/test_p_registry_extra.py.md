# `tests/hwbm/test_p_registry_extra.py`

- Source: [tests/hwbm/test_p_registry_extra.py](../../../../../tests/hwbm/test_p_registry_extra.py)
- Kind: python
- Lines: 52

## Module docstring

> Job 0309 F-3: the K-REG2 role tables reach the real hwsc_registry_build `extra` loop.

## Imports

### Internal (repo files)

- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 11, via same directory)
- `from test_d_real_env import _planted, make` -> [tests/hwbm/test_d_real_env.py](test_d_real_env.py.md) (line 12, via same directory)

### External (third-party)

- `numpy` (lines 8)

### Standard library

- `__future__` (lines 3)
- `pathlib` (lines 6)
- `sys` (lines 5)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 10: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- none

## Classes and functions

- **function `_ok`** [L15-17]: `def _ok(**kw)`
- **test `test_real_build_extra_loop_accepts_what_realenv_registry_passes`** [L20-52]: `def test_real_build_extra_loop_accepts_what_realenv_registry_passes(tmp_path, monkeypatch)`

