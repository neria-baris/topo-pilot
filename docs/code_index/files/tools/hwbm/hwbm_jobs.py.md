# `tools/hwbm/hwbm_jobs.py`

- Source: [tools/hwbm/hwbm_jobs.py](../../../../../tools/hwbm/hwbm_jobs.py)
- Kind: python
- Lines: 341

## Module docstring

> HWBM stage drivers and stage records (API_CONTRACT.md section 17; design D sections 8, 9, 14).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 17, via same directory)
- `import hwbm_decide` -> [tools/hwbm/hwbm_decide.py](hwbm_decide.py.md) (line 20, via same directory)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](hwbm_estimands.py.md) (line 21, via same directory)
- `import hwbm_gates` -> [tools/hwbm/hwbm_gates.py](hwbm_gates.py.md) (line 22, via same directory)
- `import hwbm_inference` -> [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 23, via same directory)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 24, via same directory)
- `import hwbm_known` -> [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 25, via same directory)
- `import hwbm_placebo` -> [tools/hwbm/hwbm_placebo.py](hwbm_placebo.py.md) (line 26, via same directory)
- `import hwbm_registry` -> [tools/hwbm/hwbm_registry.py](hwbm_registry.py.md) (line 27, via same directory)
- `import hwbm_support` -> [tools/hwbm/hwbm_support.py](hwbm_support.py.md) (line 28, via same directory)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 30, via unique basename)
- `from hwbm_estage import _e1_world, _log_numerical, _model_sets, _scoped_eps, stage_E1` -> [tools/hwbm/hwbm_estage.py](hwbm_estage.py.md) (line 31, via same directory)
- `from hwbm_records import Gates, StageContext, _now, atomic_json, sha256_file, stage_dir` -> [tools/hwbm/hwbm_records.py](hwbm_records.py.md) (line 38, via same directory)
- `from hwbm_registry import data_generator, end_gate, gate_pf, gate_s0, sample_role, t_pre, world_process` -> [tools/hwbm/hwbm_registry.py](hwbm_registry.py.md) (line 46, via same directory)
- `from hwbm_s0 import gate` -> [tools/hwbm/hwbm_s0.py](hwbm_s0.py.md) (line 55, via same directory)
- `from hwbm_stage_o import O_NAMES, stage_O` -> [tools/hwbm/hwbm_stage_o.py](hwbm_stage_o.py.md) (line 56, via same directory)
- `from topo_pilot.contracts import SeedTree` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 58, via package root)
- `import hwbm_numcert` -> [tools/hwbm/hwbm_numcert.py](hwbm_numcert.py.md) (line 85, via same directory) (inside a function)
- `import hwbm_dry` -> [tools/hwbm/hwbm_dry.py](hwbm_dry.py.md) (line 332, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 29)

### Standard library

- `__future__` (lines 8)
- `argparse` (lines 10)
- `json` (lines 11)
- `pathlib` (lines 15)
- `subprocess` (lines 12)
- `sys` (lines 13)
- `time` (lines 14)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_b_endtoend.py](../../tests/hwbm/test_b_endtoend.py.md) (line 17, import)
- [tools/hwbm/hwbm_dry.py](hwbm_dry.py.md) (line 18, import)
- [tools/hwbm/hwbm_dry_mem.py](hwbm_dry_mem.py.md) (line 18, import)

## Top-level constants

- `PF_BASETEMP_ROOT`
- `STAGES`

## Classes and functions

- **function `_suite`** [L64-78]: `def _suite(ctx, env, log, which)`
- **function `stage_JB1`** [L81-92]: `def stage_JB1(ctx, env, log) -> dict` - Oracle-phase suites, then the NUM-CERT table (D 8, 14): written to <store>/stages/JB1/
- **function `stage_KC`** [L95-106]: `def stage_KC(ctx, env, log) -> dict`
- **function `_registry_pass`** [L109-118]: `def _registry_pass(env, log, version, gate) -> dict` - Build/check the registry; any status other than PASS is the stage's failure (F-8).
- **function `stage_ID_REG1`** [L121-133]: `def stage_ID_REG1(ctx, env, log) -> dict`
- **function `stage_REL`** [L136-143]: `def stage_REL(ctx, env, log) -> dict`
- **function `stage_E2`** [L147-186]: `def stage_E2(ctx, env, log, n_star=None) -> dict`
- **function `_e2_world`** [L189-210]: `def _e2_world(ctx, env, log, tag, nt, rows, models=None) -> dict` - One world of E2: H2F, then per model T-PRE, the intervention rows and the pipeline.
- **function `_e2_endpoint`** [L213-245]: `def _e2_endpoint(ctx, env, log, recs, keys, hat, eps, nt, failures, numerical=(), p1=None) -> dict`
- **function `stage_export`** [L248-268]: `def stage_export(ctx, env, log) -> dict`
- **function `run_stage`** [L272-311]: `def run_stage(ctx: StageContext, env: dict) -> dict` - Dispatch one stage; STAGE_COMPLETE.json (atomic) on success, FAILURE.json on a declared
- **function `main`** [L314-337]: `def main(argv: list) -> int`

