# `tools/hwbm/hwbm_freeze.py`

- Source: [tools/hwbm/hwbm_freeze.py](../../../../../tools/hwbm/hwbm_freeze.py)
- Kind: python
- Lines: 92

## Module docstring

> HWBM execution-freeze writer (job 0283; pattern: hwsg_records.freeze_g).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 14, via same directory)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 17, via unique basename)
- `from hwbm_s0 import REGISTERED_GLOBALS` -> [tools/hwbm/hwbm_s0.py](hwbm_s0.py.md) (line 18, via same directory)
- `from hwsc_records import environment, utc` -> [tools/hwsc/hwsc_records.py](../hwsc/hwsc_records.py.md) (line 19, via unique basename)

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
- `MEMORY`
- `SCHEMA`
- `TRACKED`

## Classes and functions

- **function `_git`** [L30-31]: `def _git(repo, *args) -> bytes`
- **function `_sha`** [L34-35]: `def _sha(data: bytes) -> str`
- **function `_file_sha`** [L38-39]: `def _file_sha(path) -> str`
- **function `design_sha`** [L42-48]: `def design_sha(design_path, design_sha_path) -> str` - sha256 of the frozen design; it must equal the .sha256 sidecar (case-insensitive).
- **function `implementation_sha256`** [L51-57]: `def implementation_sha256(repo, h_exec) -> str` - sha256 of the sorted {path: sha256} map of tools/hwbm and tests/hwbm at h_exec.
- **function `freeze_hwbm`** [L60-92]: `def freeze_hwbm(store, repo, h_exec, design_path, design_sha_path, request_path, dry_report, pf_record, stage_measure=None, reuse_paths=(), name='FREEZE.json') -> dict`

