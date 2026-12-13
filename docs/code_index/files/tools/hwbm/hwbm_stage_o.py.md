# `tools/hwbm/hwbm_stage_o.py`

- Source: [tools/hwbm/hwbm_stage_o.py](../../../../../tools/hwbm/hwbm_stage_o.py)
- Kind: python
- Lines: 99

## Module docstring

> HWBM stage O driver (split out of hwbm_jobs to keep every module within 400 lines).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 10, via same directory)
- `import hwbm_decide` -> [tools/hwbm/hwbm_decide.py](hwbm_decide.py.md) (line 13, via same directory)
- `import hwbm_gates` -> [tools/hwbm/hwbm_gates.py](hwbm_gates.py.md) (line 14, via same directory)
- `import hwbm_inference` -> [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 15, via same directory)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 16, via same directory)
- `import hwbm_numbound` -> [tools/hwbm/hwbm_numbound.py](hwbm_numbound.py.md) (line 17, via same directory)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 18, via same directory)
- `import hwbm_registry` -> [tools/hwbm/hwbm_registry.py](hwbm_registry.py.md) (line 19, via same directory)
- `from hwbm_records import atomic_json, stage_dir` -> [tools/hwbm/hwbm_records.py](hwbm_records.py.md) (line 21, via same directory)
- `from topo_pilot.contracts import SeedTree` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 23, via package root)

### External (third-party)

- `numpy` (lines 20)

### Standard library

- `__future__` (lines 8)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_numcert_b.py](../../tests/hwbm/test_numcert_b.py.md) (line 22, import)
- [tests/hwbm/test_numcert_b_oracle.py](../../tests/hwbm/test_numcert_b_oracle.py.md) (line 15, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 56, import)
- [tools/hwbm/hwbm_numbound.py](hwbm_numbound.py.md) (line 287, import)
- [tools/hwbm/hwbm_numcert.py](hwbm_numcert.py.md) (line 25, import)

## Top-level constants

- `O_NAMES`

## Classes and functions

- **function `o_world`** [L28-48]: `def o_world(env, tag, n, log)`
- **function `theta_o`** [L51-54]: `def theta_o(per, tag, idx)`
- **function `stage_O`** [L57-99]: `def stage_O(ctx, env, log) -> dict`

