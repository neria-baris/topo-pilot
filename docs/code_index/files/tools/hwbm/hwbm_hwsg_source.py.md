# `tools/hwbm/hwbm_hwsg_source.py`

- Source: [tools/hwbm/hwbm_hwsg_source.py](../../../../../tools/hwbm/hwbm_hwsg_source.py)
- Kind: python
- Lines: 95

## Module docstring

> HWBM registry source for hwsg-store (job 0309 ruling F-1). The worlds study wrote no registry
> obligation file, so this fail-closed source replaces source_obligation(hwsg-store): per-world TRAIN
> ObservationSets (hwsg_registry.source_own), every HIST_*.npz under stages/S3|S7 at any depth
> through the token reader, the study's own registry digest files, and an explicit frozen name rule
> for the non-history arrays. Any other array is `other` and fails the registry closed. Checkpoints
> are never opened; nothing here reads sealed files.

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 14, via same directory)
- `import hwsc_registry` -> [tools/hwsc/hwsc_registry.py](../hwsc/hwsc_registry.py.md) (line 17, via unique basename)
- `import hwsg_config` -> [tools/hwsg/hwsg_config.py](../hwsg/hwsg_config.py.md) (line 18, via unique basename)
- `import hwsg_registry` -> [tools/hwsg/hwsg_registry.py](../hwsg/hwsg_registry.py.md) (line 19, via unique basename)

### External (third-party)

- `numpy` (lines 20)

### Standard library

- `__future__` (lines 9)
- `pathlib` (lines 12)
- `re` (lines 11)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_registry.py](hwbm_registry.py.md) (line 21, import)

## Top-level constants

- `NON_HISTORY`
- `OWN_OBS`
- `REG_DIGESTS`
- `SUPERSEDED`
- `_SPEC`
- `_STAGE`

## Classes and functions

- **function `is_hist`** [L40-43]: `def is_hist(f: Path) -> bool` - HIST_*.npz directly in stages/S3 or stages/S7 (any prefix, so superseded/ at any depth).
- **function `_digest_file`** [L46-55]: `def _digest_file(f: Path, out: dict, need_ids: bool) -> None`
- **function `_hist_ids`** [L58-63]: `def _hist_ids(f: Path, out: dict) -> None`
- **function `source_hwsg_store`** [L66-95]: `def source_hwsg_store(store) -> dict`

