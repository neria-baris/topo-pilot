# `tools/hwbm/hwbm_real.py`

- Source: [tools/hwbm/hwbm_real.py](../../../../../tools/hwbm/hwbm_real.py)
- Kind: python
- Lines: 331

## Module docstring

> HWBM real-root env (job 0278; design D sections 2, 8, 12; API_CONTRACT.md section 17).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 23, via same directory)
- `import hwbm_inference` -> [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 26, via same directory)
- `import hwbm_registry` -> [tools/hwbm/hwbm_registry.py](hwbm_registry.py.md) (line 28, via same directory)
- `import hwsc_config` -> [tools/hwsc/hwsc_config.py](../hwsc/hwsc_config.py.md) (line 29, via unique basename)
- `import hwsc_data` -> [tools/hwsc/hwsc_data.py](../hwsc/hwsc_data.py.md) (line 30, via unique basename)
- `import hwsg_bind` -> [tools/hwsg/hwsg_bind.py](../hwsg/hwsg_bind.py.md) (line 31, via unique basename)
- `import hwsg_config` -> [tools/hwsg/hwsg_config.py](../hwsg/hwsg_config.py.md) (line 32, via unique basename)
- `import hwsg_handoff` -> [tools/hwsg/hwsg_handoff.py](../hwsg/hwsg_handoff.py.md) (line 33, via unique basename)
- `import hwsg_oracle` -> [tools/hwsg/hwsg_oracle.py](../hwsg/hwsg_oracle.py.md) (line 34, via unique basename)
- `import stage_records` -> [tools/x4_circle_history/stage_records.py](../x4_circle_history/stage_records.py.md) (line 36, via unique basename)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 37, via unique basename)
- `from topo_pilot.contracts import SeedTree` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 39, via package root)
- `import hwsc_gates` -> [tools/hwsc/hwsc_gates.py](../hwsc/hwsc_gates.py.md) (line 158, via unique basename) (inside a function)
- `import k4b_config` -> [tools/k4b/k4b_config.py](../k4b/k4b_config.py.md) (line 159, via unique basename) (inside a function)
- `import k4b_driver` -> [tools/k4b/k4b_driver.py](../k4b/k4b_driver.py.md) (line 160, via unique basename) (inside a function)
- `from topo_pilot.contracts import Checkpoint` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 180, via package root) (inside a function)
- `import c1_model` -> [tools/c1prime/c1_model.py](../c1prime/c1_model.py.md) (line 188, via unique basename) (inside a function)
- `import chart` -> [tools/x4_circle_history/chart.py](../x4_circle_history/chart.py.md) (line 200, via unique basename) (inside a function)
- `import k4b_charts` -> [tools/k4b/k4b_charts.py](../k4b/k4b_charts.py.md) (line 201, via unique basename) (inside a function)
- `import k4b_config` -> [tools/k4b/k4b_config.py](../k4b/k4b_config.py.md) (line 215, via unique basename) (inside a function)
- `import c2_model` -> [tools/c2_readout/c2_model.py](../c2_readout/c2_model.py.md) (line 221, via unique basename) (inside a function)
- `import k4b_charts` -> [tools/k4b/k4b_charts.py](../k4b/k4b_charts.py.md) (line 222, via unique basename) (inside a function)
- `import k4b_data` -> [tools/k4b/k4b_data.py](../k4b/k4b_data.py.md) (line 223, via unique basename) (inside a function)
- `import c2_model` -> [tools/c2_readout/c2_model.py](../c2_readout/c2_model.py.md) (line 241, via unique basename) (inside a function)
- `import c2_model` -> [tools/c2_readout/c2_model.py](../c2_readout/c2_model.py.md) (line 250, via unique basename) (inside a function)
- `import hwsb_eval` -> [tools/hwsb/hwsb_eval.py](../hwsb/hwsb_eval.py.md) (line 262, via unique basename) (inside a function)
- `import k4b_charts` -> [tools/k4b/k4b_charts.py](../k4b/k4b_charts.py.md) (line 276, via unique basename) (inside a function)
- `import k4b_charts` -> [tools/k4b/k4b_charts.py](../k4b/k4b_charts.py.md) (line 290, via unique basename) (inside a function)
- `import k4b_data` -> [tools/k4b/k4b_data.py](../k4b/k4b_data.py.md) (line 291, via unique basename) (inside a function)

### External (third-party)

- `hwbm_readonly` (lines 27)
- `hwbm_real_gates` (lines 323)
- `numpy` (lines 35)
- `torch` (lines 189)

### Standard library

- `__future__` (lines 15)
- `contextlib` (lines 17)
- `json` (lines 18)
- `pathlib` (lines 21)
- `shutil` (lines 19)
- `types` (lines 20)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_dry.py](hwbm_dry.py.md) (line 129, import)

## Top-level constants

- `CHART_FILES`
- `KINDS`
- `STEP`
- `WORLDS`

## Classes and functions

- **function `process_code_g`** [L48-56]: `def process_code_g()` decorators: @contextlib.contextmanager - hwsg_bind.process_code_g (six-field process of the hwsg worlds) on hwsc_data only, for the
- **class `HwbmPolicy`** [L59-70] - The c2_model policy interface (`require(kind)`), keyed on the stage instead of the C2 gate
- **method `HwbmPolicy.__init__`** [L63-64]: `def __init__(self, stage: str)`
- **method `HwbmPolicy.require`** [L66-68]: `def require(self, kind) -> None`
- **function `scope_key`** [L73-77]: `def scope_key(tag: str) -> tuple` - (scope, world key) of the parent lineage: w* is the hwsc-v1 world, lo and mid are hwsg.
- **function `checkpoint_expectation`** [L80-88]: `def checkpoint_expectation(tag: str, j: int, record: dict) -> dict` - Expected checkpoint meta of a parent TRAIN record (hwsc_gates.expected_meta_c with the
- **class `RealEnv`** [L91-319]
- **method `RealEnv.__init__`** [L92-97]: `def __init__(self, ctx, root=None)`
- **method `RealEnv.wdir`** [L100-102]: `def wdir(self, tag) -> Path` - Parent store directory of a world: hwsc-store itself for w*, hwsg-store/worlds/<key>.
- **method `RealEnv.masters`** [L104-105]: `def masters(self, tag) -> tuple`
- **method `RealEnv.train_record`** [L107-109]: `def train_record(self, tag, j) -> tuple`
- **method `RealEnv.proc`** [L112-123]: `def proc(self, tag) -> dict`
- **method `RealEnv._draw`** [L125-131]: `def _draw(self, tag, role, n, block)`
- **method `RealEnv.sample`** [L133-134]: `def sample(self, tag, role, n, block)`
- **method `RealEnv.ids`** [L136-137]: `def ids(self, tag, role, n, block)`
- **method `RealEnv.identity`** [L140-153]: `def identity(self, tag) -> bool`
- **method `RealEnv.check_checkpoints`** [L155-175]: `def check_checkpoints(self, tag) -> dict` - Meta (id, step 5000, payload_sha256 = parent TRAIN_RECORD) before any state.pt load;
- **method `RealEnv._checkpoint`** [L178-185]: `def _checkpoint(self, tag, j)`
- **method `RealEnv._model`** [L187-195]: `def _model(self, tag, j)`
- **method `RealEnv.production_charts`** [L198-212]: `def production_charts(self, tag) -> dict` - Frozen production charts of the parent world, re-hashed by require_frozen; no refit.
- **method `RealEnv.chart_cfg`** [L214-217]: `def chart_cfg(self) -> dict`
- **method `RealEnv.model_rows`** [L219-233]: `def model_rows(self, tag, k, role, canon) -> dict` - a = resid_post_3 at position 32; phi, supported = production chart extension.
- **method `RealEnv.extension`** [L235-238]: `def extension(self, tag, k, role, n) -> types.SimpleNamespace` - The production-chart extension of the first n rows of the latest `role` draw.
- **method `RealEnv.head`** [L240-245]: `def head(self, tag, k) -> dict`
- **method `RealEnv.logits`** [L247-257]: `def logits(self, tag, k, rep) -> np.ndarray` - Patched logits at (resid_post_3, 32) on the rows of the latest draw of the stage's
- **method `RealEnv.learning`** [L260-271]: `def learning(self, tag, k) -> str` - hwsb_eval.b1 unchanged on the VAL draw (float32 model predictive vs the oracle).
- **method `RealEnv._cf_dir`** [L273-286]: `def _cf_dir(self, tag) -> Path` - Per-world hwbm chart workspace: the frozen parent chart files, copied and re-hashed by
- **method `RealEnv.chart_fidelity`** [L288-298]: `def chart_fidelity(self, tag, k, val_a, val_ids) -> dict` - CF: k4b_charts.c0_val_gate on the VAL landmark rows, one direct chart per model.
- **method `RealEnv.o_gates`** [L301-305]: `def o_gates(self, tag) -> dict`
- **method `RealEnv.eps_for`** [L307-310]: `def eps_for(self, name) -> float`
- **method `RealEnv.registry`** [L312-319]: `def registry(self, version) -> dict`
- **function `real_env`** [L322-330]: `def real_env(ctx, root=None) -> dict`

