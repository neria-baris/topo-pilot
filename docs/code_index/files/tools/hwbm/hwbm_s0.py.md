# `tools/hwbm/hwbm_s0.py`

- Source: [tools/hwbm/hwbm_s0.py](../../../../../tools/hwbm/hwbm_s0.py)
- Kind: python
- Lines: 139

## Module docstring

> HWBM gate S0, dispatch BINDING (job 0286; design HWBM-DESIGN-v1 section 8, line 135).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 20, via same directory)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 23, via unique basename)

### External (third-party)

- none

### Standard library

- `__future__` (lines 10)
- `ast` (lines 12)
- `hashlib` (lines 13)
- `importlib` (lines 14, 15)
- `json` (lines 16)
- `pathlib` (lines 18)
- `subprocess` (lines 17)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- `import_module` line 60: `dynamic: f.stem`

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 51, import)

## Top-level constants

- `ALLOWED`
- `HERE`
- `INVALID`

## Classes and functions

- **function `_sha`** [L30-31]: `def _sha(p) -> str`
- **function `_imported_names`** [L34-42]: `def _imported_names(path: Path) -> set`
- **function `_origin`** [L45-50]: `def _origin(name: str)`
- **function `reuse_files`** [L53-73]: `def reuse_files(repo=None) -> list` - Sorted repo-relative posix paths of every file outside tools/hwbm that tools/hwbm imports,
- **function `reuse_table`** [L76-81]: `def reuse_table(repo, paths, rev=None) -> dict`
- **function `_git_lines`** [L84-86]: `def _git_lines(repo, *args) -> list`
- **function `s0`** [L89-125]: `def s0(release: dict, repo=None, stub_git: bool = False, current_reuse=None) -> dict`
- **function `gate`** [L128-139]: `def gate(ctx, log)` - Dispatch hook: first gate of every real stage. A dry stage without a freeze in its release

