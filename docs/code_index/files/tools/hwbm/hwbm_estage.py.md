# `tools/hwbm/hwbm_estage.py`

- Source: [tools/hwbm/hwbm_estage.py](../../../../../tools/hwbm/hwbm_estage.py)
- Kind: python
- Lines: 179

## Module docstring

> HWBM stage E1 (split out of hwbm_jobs by size; hwbm_jobs re-exports these names): the per-world
> gates, every learned model's validation statistics and the P1 ladder (API_CONTRACT.md section 17;
> design D sections 7.3, 8.1). Job 0309: the VAL intervention rows (F-7), the O-gate exclusions
> from the ladder (F-8), the LRN record (F-6) and the sealed KR3 values (F-4).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 9, via same directory)
- `import hwbm_carrier` -> [tools/hwbm/hwbm_carrier.py](hwbm_carrier.py.md) (line 12, via same directory)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](hwbm_estimands.py.md) (line 13, via same directory)
- `import hwbm_gates` -> [tools/hwbm/hwbm_gates.py](hwbm_gates.py.md) (line 14, via same directory)
- `import hwbm_inference` -> [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 15, via same directory)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 16, via same directory)
- `import hwbm_known` -> [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 17, via same directory)
- `import hwbm_ln` -> [tools/hwbm/hwbm_ln.py](hwbm_ln.py.md) (line 18, via same directory)
- `import hwbm_numbound` -> [tools/hwbm/hwbm_numbound.py](hwbm_numbound.py.md) (line 19, via same directory)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 20, via same directory)
- `import hwbm_placebo` -> [tools/hwbm/hwbm_placebo.py](hwbm_placebo.py.md) (line 21, via same directory)
- `import hwbm_support` -> [tools/hwbm/hwbm_support.py](hwbm_support.py.md) (line 22, via same directory)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 24, via unique basename)
- `from hwbm_records import atomic_json, stage_dir` -> [tools/hwbm/hwbm_records.py](hwbm_records.py.md) (line 25, via same directory)
- `from topo_pilot.contracts import SeedTree` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 27, via package root)

### External (third-party)

- `numpy` (lines 23)

### Standard library

- `__future__` (lines 7)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 31, import)

## Top-level constants

- none

## Classes and functions

- **function `_log_numerical`** [L32-36]: `def _log_numerical(log, numerical, run) -> None`
- **function `o_excluded`** [L39-54]: `def o_excluded(o: dict) -> list` - Statistic names that carry no claim in a world from its O gates (design 8.1; job 0309 F-8):
- **function `_model_sets`** [L57-70]: `def _model_sets(env, tag, k, roles)` - Carrier fitted on the first role (CAL; CR gate) and the row sets of every role.
- **function `_val_interv`** [L73-89]: `def _val_interv(env, tag, k, key, cal, val, carrier, head, cache)` - The intervention rows on VAL through the same path as E2 (F-7), or None on an empty
- **function `_e1_world`** [L92-129]: `def _e1_world(ctx, env, log, tag, rows)` - One world of E1: its gates and every learned model's validation statistics.
- **function `stage_E1`** [L132-179]: `def stage_E1(ctx, env, log, worlds=None) -> dict`

