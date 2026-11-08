# `tools/hwbm/hwbm_dry.py`

- Source: [tools/hwbm/hwbm_dry.py](../../../../../tools/hwbm/hwbm_dry.py)
- Kind: python
- Lines: 305

## Module docstring

> HWBM synthetic dry run, scenarios 1-11 (API_CONTRACT.md section 18; design D section 10).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 15, via same directory)
- `import hwbm_jobs` -> [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 18, via same directory)
- `import hwbm_known` -> [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 19, via same directory)
- `import hwbm_ln` -> [tools/hwbm/hwbm_ln.py](hwbm_ln.py.md) (line 20, via same directory)
- `import hwbm_meter` -> [tools/hwbm/hwbm_meter.py](hwbm_meter.py.md) (line 21, via same directory)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 22, via same directory)
- `import hwbm_registry` -> [tools/hwbm/hwbm_registry.py](hwbm_registry.py.md) (line 23, via same directory)
- `import hwbm_support` -> [tools/hwbm/hwbm_support.py](hwbm_support.py.md) (line 24, via same directory)
- `import hws_worlds` -> [tools/hws/hws_worlds.py](../hws/hws_worlds.py.md) (line 25, via unique basename)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 27, via unique basename)
- `from topo_pilot.contracts import SeedTree, SequenceLayout` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 29, via package root)
- `from topo_pilot.dataset import HMMSampler` -> [src/topo_pilot/dataset/__init__.py](../../src/topo_pilot/dataset/__init__.py.md) (line 30, via package root)
- `import hwbm_real` -> [tools/hwbm/hwbm_real.py](hwbm_real.py.md) (line 129, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 26)

### Standard library

- `__future__` (lines 9)
- `json` (lines 11)
- `pathlib` (lines 13)
- `shutil` (lines 12)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_b_endtoend.py](../../tests/hwbm/test_b_endtoend.py.md) (line 16, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 332, import)
- [tools/hwbm/hwbm_numcert.py](hwbm_numcert.py.md) (line 90, import)

## Top-level constants

- `A_MIX`
- `CHAIN`
- `D`
- `FULL`
- `N`
- `ROLE_ID`
- `SCEN`
- `TAG`

## Classes and functions

- **function `kernel`** [L44-54]: `def kernel(sigma: float = 2.5, flat: bool = False) -> dict`
- **function `_readout`** [L57-66]: `def _readout(proc, B1)` - M [36,2]: first-harmonic fit of the log predictive of point beliefs by cell.
- **function `dry_env`** [L69-125]: `def dry_env(scenario: int = 1, sigma: float = 2.5) -> dict`
- **function `real_env`** [L128-131]: `def real_env(ctx) -> dict`
- **function `_ctx`** [L134-136]: `def _ctx(job, stage, store, suffix='', n=None)`
- **function `_o_gates_from`** [L139-143]: `def _o_gates_from(store) -> dict`
- **function `_dry_ladder`** [L146-149]: `def _dry_ladder(store) -> dict`
- **function `run_chain`** [L156-178]: `def run_chain(job: str, scenario: int, store: Path, sigma: float = 2.5, stages=CHAIN) -> dict` - The stages (default O -> E1 -> REL -> E2 -> export) with the actual stage driver;
- **function `_flags`** [L181-183]: `def _flags(store) -> dict`
- **function `_scenario_chain`** [L186-202]: `def _scenario_chain(job, s, root, full=False) -> dict`
- **function `_s5`** [L205-211]: `def _s5(job, root)`
- **function `_s7`** [L214-228]: `def _s7(job, root)`
- **function `_s8`** [L231-249]: `def _s8(job, root)`
- **function `_s10`** [L252-265]: `def _s10(job, root)`
- **function `_s11`** [L268-280]: `def _s11(job, root)`
- **function `run_dry`** [L283-301]: `def run_dry(job_id: str, scenario, scratch_root: Path, rng_master: int, full: bool = False) -> dict`
- **function `cleanup`** [L304-305]: `def cleanup(root: Path) -> None`

