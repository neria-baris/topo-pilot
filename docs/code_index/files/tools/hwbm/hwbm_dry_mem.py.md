# `tools/hwbm/hwbm_dry_mem.py`

- Source: [tools/hwbm/hwbm_dry_mem.py](../../../../../tools/hwbm/hwbm_dry_mem.py)
- Kind: python
- Lines: 61

## Module docstring

> Run one dry HWBM stage in this process and report its peak committed memory (job 0282).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 15, via same directory)
- `import hwbm_jobs` -> [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 18, via same directory)

### External (third-party)

- none

### Standard library

- `__future__` (lines 8)
- `ctypes` (lines 27, 28)
- `json` (lines 10)
- `pathlib` (lines 13)
- `resource` (lines 23)
- `sys` (lines 11)
- `time` (lines 12)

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

- **function `peak_bytes`** [L21-46]: `def peak_bytes() -> tuple`
- **function `main`** [L49-57]: `def main(argv: list) -> int`

