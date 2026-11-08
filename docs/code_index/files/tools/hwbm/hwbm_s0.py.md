# `tools/hwbm/hwbm_s0.py`

- Source: [tools/hwbm/hwbm_s0.py](../../../../../tools/hwbm/hwbm_s0.py)
- Kind: python
- Lines: 174

## Module docstring

> HWBM gate S0, dispatch BINDING (job 0286; design HWBM-DESIGN-v1 section 8, line 135).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 21, via same directory)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 24, via unique basename)

### External (third-party)

- `numpy` (lines 98)
- `torch` (lines 99)

### Standard library

- `__future__` (lines 11)
- `ast` (lines 13)
- `hashlib` (lines 14)
- `importlib` (lines 15, 16)
- `json` (lines 17)
- `os` (lines 95)
- `pathlib` (lines 19)
- `subprocess` (lines 18)
- `sys` (lines 96)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- `import_module` line 64: `dynamic: f.stem`

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_freeze.py](hwbm_freeze.py.md) (line 18, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 55, import)

## Top-level constants

- `ALLOWED`
- `HERE`
- `INVALID`
- `REGISTERED_GLOBALS`
- `THREAD_ENV`

## Classes and functions

- **function `_sha`** [L34-35]: `def _sha(p) -> str`
- **function `_imported_names`** [L38-46]: `def _imported_names(path: Path) -> set`
- **function `_origin`** [L49-54]: `def _origin(name: str)`
- **function `reuse_files`** [L57-77]: `def reuse_files(repo=None) -> list` - Sorted repo-relative posix paths of every file outside tools/hwbm that tools/hwbm imports,
- **function `reuse_table`** [L80-85]: `def reuse_table(repo, paths, rev=None) -> dict`
- **function `_git_lines`** [L88-90]: `def _git_lines(repo, *args) -> list`
- **function `runtime_globals`** [L93-104]: `def runtime_globals() -> dict` - The live process globals S0(d) audits (versions as hwsc_records.environment reports).
- **function `audit_globals`** [L107-119]: `def audit_globals(fz: dict, live: dict) -> list` - Mismatches between the live globals and the registered values / the freeze environment.
- **function `s0`** [L122-160]: `def s0(release: dict, repo=None, stub_git: bool = False, current_reuse=None, live_globals=None) -> dict`
- **function `gate`** [L163-174]: `def gate(ctx, log)` - Dispatch hook: first gate of every real stage. A dry stage without a freeze in its release

