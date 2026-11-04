# `tools/hwbm/hwbm_release.py`

- Source: [tools/hwbm/hwbm_release.py](../../../../../tools/hwbm/hwbm_release.py)
- Kind: python
- Lines: 130

## Module docstring

> HWBM release schema hwbm-release-v1 and registry loading from release paths (job 0281).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 13, via same directory)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 16, via unique basename)
- `import c2_registry` -> [tools/c2_readout/c2_registry.py](../c2_readout/c2_registry.py.md) (line 69, via unique basename) (inside a function)

### External (third-party)

- `numpy` (lines 82)

### Standard library

- `__future__` (lines 7)
- `hashlib` (lines 9)
- `json` (lines 10)
- `pathlib` (lines 11)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_gates.py](hwbm_gates.py.md) (line 22, import)
- [tools/hwbm/hwbm_real.py](hwbm_real.py.md) (line 29, import)
- [tools/hwbm/hwbm_real_gates.py](hwbm_real_gates.py.md) (line 14, import)

## Top-level constants

- `ADDENDA`
- `AUTH`
- `COMMON`
- `K4B`
- `RELEASE_B`
- `S0_KEYS`
- `SCHEMA`
- `STAGE_KEYS`

## Classes and functions

- **function `sha256_file`** [L26-27]: `def sha256_file(p) -> str`
- **function `_bad`** [L30-31]: `def _bad(msg)`
- **function `_rel_path`** [L34-37]: `def _rel_path(v, key)`
- **function `validate`** [L40-63]: `def validate(release: dict, stage: str = 'E1', attempt_suffix=None) -> dict` - Validate a hwbm-release-v1 release. E2 and REL (release B) additionally need kreg2_*.
- **function `load_registry`** [L66-77]: `def load_registry(store, release: dict, which: str)` - The c2_registry.Registry whose manifest is exactly release[<which>_path] (which = kreg1 or
- **function `_registry_at`** [L80-94]: `def _registry_at(c2_registry, reg: Path, man: dict)` - c2_registry.Registry.load for a registry directory of any name (same re-hash rules).
- **function `missing_for`** [L114-116]: `def missing_for(release: dict, stage: str) -> list`
- **function `build_release`** [L119-130]: `def build_release(path, stage: str, **keys) -> dict` - Write a release document for `stage` exclusively (never overwrites); every key of

