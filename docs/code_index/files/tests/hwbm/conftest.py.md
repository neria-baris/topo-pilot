# `tests/hwbm/conftest.py`

- Source: [tests/hwbm/conftest.py](../../../../../tests/hwbm/conftest.py)
- Kind: python
- Lines: 28

## Module docstring

> tests/hwbm shared fixtures (job 0296, ruling R-0294-1 point 6).

## Imports

### Internal (repo files)

- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 18, via same directory)

### External (third-party)

- `pytest` (lines 15)

### Standard library

- `__future__` (lines 8)
- `json` (lines 10)
- `os` (lines 11)
- `pathlib` (lines 13)
- `sys` (lines 12)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 17: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- none

## Classes and functions

- **function `numcert_table`** [L22-28]: `def numcert_table() -> dict` decorators: @pytest.fixture(scope='session') - The NUM-CERT table {"eps": {stat: bound}, ...}, computed once per session.

