# `tools/hwbm/hwbm_freeze.py`

- Source: [tools/hwbm/hwbm_freeze.py](../../../../../tools/hwbm/hwbm_freeze.py)
- Kind: python
- Lines: 80

## Module docstring

> HWBM execution-freeze writer (job 0283; pattern: hwsg_records.freeze_g).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 14, via same directory)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 17, via unique basename)
- `from hwsc_records import environment, utc` -> [tools/hwsc/hwsc_records.py](../hwsc/hwsc_records.py.md) (line 18, via unique basename)

### External (third-party)

- none

### Standard library

- `__future__` (lines 7)
- `hashlib` (lines 9)
- `json` (lines 10)
- `pathlib` (lines 12)
- `subprocess` (lines 11)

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

- `API_CONTRACT`
- `BINDING`
- `INVENTORY`
- `MEMORY_RULING`
- `SCHEMA`
- `TRACKED`

## Classes and functions

- **function `_git`** [L32-33]: `def _git(repo, *args) -> bytes`
- **function `_sha`** [L36-37]: `def _sha(data: bytes) -> str`
- **function `_file_sha`** [L40-41]: `def _file_sha(path) -> str`
- **function `design_sha`** [L44-50]: `def design_sha(design_path, design_sha_path) -> str` - sha256 of the frozen design; it must equal the .sha256 sidecar (case-insensitive).
- **function `freeze_hwbm`** [L53-80]: `def freeze_hwbm(store, repo, h_exec, design_path, design_sha_path, dry_report, pf_record, stage_measure=None, reuse_paths=()) -> dict`

