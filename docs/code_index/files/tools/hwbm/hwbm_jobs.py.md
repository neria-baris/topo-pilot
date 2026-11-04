# `tools/hwbm/hwbm_jobs.py`

- Source: [tools/hwbm/hwbm_jobs.py](../../../../../tools/hwbm/hwbm_jobs.py)
- Kind: python
- Lines: 400

## Module docstring

> HWBM stage drivers and stage records (API_CONTRACT.md section 17; design D sections 8, 9, 14).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 21, via same directory)
- `import hwbm_carrier` -> [tools/hwbm/hwbm_carrier.py](hwbm_carrier.py.md) (line 24, via same directory)
- `import hwbm_decide` -> [tools/hwbm/hwbm_decide.py](hwbm_decide.py.md) (line 25, via same directory)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](hwbm_estimands.py.md) (line 26, via same directory)
- `import hwbm_inference` -> [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 27, via same directory)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 28, via same directory)
- `import hwbm_known` -> [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 29, via same directory)
- `import hwbm_ln` -> [tools/hwbm/hwbm_ln.py](hwbm_ln.py.md) (line 30, via same directory)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 31, via same directory)
- `import hwbm_placebo` -> [tools/hwbm/hwbm_placebo.py](hwbm_placebo.py.md) (line 32, via same directory)
- `import hwbm_registry` -> [tools/hwbm/hwbm_registry.py](hwbm_registry.py.md) (line 33, via same directory)
- `import hwbm_support` -> [tools/hwbm/hwbm_support.py](hwbm_support.py.md) (line 34, via same directory)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 36, via unique basename)
- `from hwbm_registry import data_generator, end_gate, gate_pf, gate_s0, sample_role, t_pre, world_process` -> [tools/hwbm/hwbm_registry.py](hwbm_registry.py.md) (line 37, via same directory)
- `from topo_pilot.contracts import SeedTree` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 47, via package root)
- `import hwbm_dry` -> [tools/hwbm/hwbm_dry.py](hwbm_dry.py.md) (line 391, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 35)

### Standard library

- `__future__` (lines 8)
- `argparse` (lines 10)
- `dataclasses` (lines 11)
- `datetime` (lines 18)
- `hashlib` (lines 12)
- `json` (lines 13)
- `os` (lines 14)
- `pathlib` (lines 19)
- `subprocess` (lines 15)
- `sys` (lines 16)
- `time` (lines 17)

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

## Top-level constants

- `O_NAMES`
- `STAGES`

## Classes and functions

- **class `StageContext`** [L52-62] decorators: @dataclasses.dataclass(frozen=True)
- **function `_now`** [L65-66]: `def _now() -> str`
- **function `atomic_json`** [L69-72]: `def atomic_json(path: Path, obj) -> None`
- **function `sha256_file`** [L75-76]: `def sha256_file(p: Path) -> str`
- **function `stage_dir`** [L79-81]: `def stage_dir(ctx: StageContext) -> Path`
- **class `Gates`** [L84-99] - One gates.jsonl line per gate (append, flushed at once).
- **method `Gates.__init__`** [L87-88]: `def __init__(self, ctx: StageContext, out: Path)`
- **method `Gates.add`** [L90-99]: `def add(self, gate, status='PASS', outcome=None, world=None, model=None, scope='all', values=None, inputs=None)`
- **function `_o_world`** [L103-123]: `def _o_world(env, tag, n, log)`
- **function `stage_O`** [L129-167]: `def stage_O(ctx, env, log) -> dict`
- **function `_suite`** [L171-177]: `def _suite(ctx, env, log, which)`
- **function `stage_KC`** [L180-191]: `def stage_KC(ctx, env, log) -> dict`
- **function `stage_ID_REG1`** [L194-201]: `def stage_ID_REG1(ctx, env, log) -> dict`
- **function `stage_REL`** [L204-208]: `def stage_REL(ctx, env, log) -> dict`
- **function `_model_sets`** [L212-225]: `def _model_sets(env, tag, k, roles)` - Carrier fitted on the first role (CAL; CR gate) and the row sets of every role.
- **function `stage_E1`** [L228-272]: `def stage_E1(ctx, env, log, worlds=None) -> dict`
- **function `stage_E2`** [L275-318]: `def stage_E2(ctx, env, log, n_star=None) -> dict`
- **function `stage_export`** [L321-332]: `def stage_export(ctx, env, log) -> dict`
- **function `run_stage`** [L336-370]: `def run_stage(ctx: StageContext, env: dict) -> dict` - Dispatch one stage; STAGE_COMPLETE.json (atomic) on success, FAILURE.json on a declared
- **function `main`** [L373-396]: `def main(argv: list) -> int`

