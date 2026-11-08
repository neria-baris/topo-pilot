# `tools/hwbm/hwbm_real.py`

- Source: [tools/hwbm/hwbm_real.py](../../../../../tools/hwbm/hwbm_real.py)
- Kind: python
- Lines: 352

## Module docstring

> HWBM real-root env (job 0278; design D sections 2, 8, 12; API_CONTRACT.md section 17).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 23, via same directory)
- `import hwbm_inference` -> [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 26, via same directory)
- `import hwbm_readonly` -> [tools/hwbm/hwbm_readonly.py](hwbm_readonly.py.md) (line 27, via same directory)
- `import hwbm_registry` -> [tools/hwbm/hwbm_registry.py](hwbm_registry.py.md) (line 28, via same directory)
- `import hwbm_release` -> [tools/hwbm/hwbm_release.py](hwbm_release.py.md) (line 29, via same directory)
- `import hwsc_config` -> [tools/hwsc/hwsc_config.py](../hwsc/hwsc_config.py.md) (line 30, via unique basename)
- `import hwsc_data` -> [tools/hwsc/hwsc_data.py](../hwsc/hwsc_data.py.md) (line 31, via unique basename)
- `import hwsg_bind` -> [tools/hwsg/hwsg_bind.py](../hwsg/hwsg_bind.py.md) (line 32, via unique basename)
- `import hwsg_config` -> [tools/hwsg/hwsg_config.py](../hwsg/hwsg_config.py.md) (line 33, via unique basename)
- `import hwsg_handoff` -> [tools/hwsg/hwsg_handoff.py](../hwsg/hwsg_handoff.py.md) (line 34, via unique basename)
- `import hwsg_oracle` -> [tools/hwsg/hwsg_oracle.py](../hwsg/hwsg_oracle.py.md) (line 35, via unique basename)
- `import hwsg_registry` -> [tools/hwsg/hwsg_registry.py](../hwsg/hwsg_registry.py.md) (line 36, via unique basename)
- `import stage_records` -> [tools/x4_circle_history/stage_records.py](../x4_circle_history/stage_records.py.md) (line 38, via unique basename)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 39, via unique basename)
- `from topo_pilot.contracts import SeedTree` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 41, via package root)
- `import hwsc_gates` -> [tools/hwsc/hwsc_gates.py](../hwsc/hwsc_gates.py.md) (line 162, via unique basename) (inside a function)
- `import k4b_config` -> [tools/k4b/k4b_config.py](../k4b/k4b_config.py.md) (line 163, via unique basename) (inside a function)
- `import k4b_driver` -> [tools/k4b/k4b_driver.py](../k4b/k4b_driver.py.md) (line 164, via unique basename) (inside a function)
- `from topo_pilot.contracts import Checkpoint` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 184, via package root) (inside a function)
- `import c1_model` -> [tools/c1prime/c1_model.py](../c1prime/c1_model.py.md) (line 192, via unique basename) (inside a function)
- `import chart` -> [tools/x4_circle_history/chart.py](../x4_circle_history/chart.py.md) (line 204, via unique basename) (inside a function)
- `import k4b_charts` -> [tools/k4b/k4b_charts.py](../k4b/k4b_charts.py.md) (line 205, via unique basename) (inside a function)
- `import k4b_config` -> [tools/k4b/k4b_config.py](../k4b/k4b_config.py.md) (line 219, via unique basename) (inside a function)
- `import c2_model` -> [tools/c2_readout/c2_model.py](../c2_readout/c2_model.py.md) (line 225, via unique basename) (inside a function)
- `import k4b_charts` -> [tools/k4b/k4b_charts.py](../k4b/k4b_charts.py.md) (line 226, via unique basename) (inside a function)
- `import k4b_data` -> [tools/k4b/k4b_data.py](../k4b/k4b_data.py.md) (line 227, via unique basename) (inside a function)
- `import c2_model` -> [tools/c2_readout/c2_model.py](../c2_readout/c2_model.py.md) (line 245, via unique basename) (inside a function)
- `import c2_model` -> [tools/c2_readout/c2_model.py](../c2_readout/c2_model.py.md) (line 254, via unique basename) (inside a function)
- `import hwsb_eval` -> [tools/hwsb/hwsb_eval.py](../hwsb/hwsb_eval.py.md) (line 266, via unique basename) (inside a function)
- `import k4b_charts` -> [tools/k4b/k4b_charts.py](../k4b/k4b_charts.py.md) (line 281, via unique basename) (inside a function)
- `import k4b_charts` -> [tools/k4b/k4b_charts.py](../k4b/k4b_charts.py.md) (line 295, via unique basename) (inside a function)
- `import k4b_data` -> [tools/k4b/k4b_data.py](../k4b/k4b_data.py.md) (line 296, via unique basename) (inside a function)
- `from hwbm_real_gates import RealGates` -> [tools/hwbm/hwbm_real_gates.py](hwbm_real_gates.py.md) (line 342, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 37)
- `torch` (lines 193)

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

- **function `process_code_g`** [L50-58]: `def process_code_g()` decorators: @contextlib.contextmanager - hwsg_bind.process_code_g (six-field process of the hwsg worlds) on hwsc_data only, for the
- **class `HwbmPolicy`** [L61-72] - The c2_model policy interface (`require(kind)`), keyed on the stage instead of the C2 gate
- **method `HwbmPolicy.__init__`** [L65-66]: `def __init__(self, stage: str)`
- **method `HwbmPolicy.require`** [L68-70]: `def require(self, kind) -> None`
- **function `scope_key`** [L75-79]: `def scope_key(tag: str) -> tuple` - (scope, world key) of the parent lineage: w* is the hwsc-v1 world, lo and mid are hwsg.
- **function `checkpoint_expectation`** [L82-90]: `def checkpoint_expectation(tag: str, j: int, record: dict) -> dict` - Expected checkpoint meta of a parent TRAIN record (hwsc_gates.expected_meta_c with the
- **class `RealEnv`** [L93-338]
- **method `RealEnv.__init__`** [L94-101]: `def __init__(self, ctx, root=None)`
- **method `RealEnv.wdir`** [L104-106]: `def wdir(self, tag) -> Path` - Parent store directory of a world: hwsc-store itself for w*, hwsg-store/worlds/<key>.
- **method `RealEnv.masters`** [L108-109]: `def masters(self, tag) -> tuple`
- **method `RealEnv.train_record`** [L111-113]: `def train_record(self, tag, j) -> tuple`
- **method `RealEnv.proc`** [L116-127]: `def proc(self, tag) -> dict`
- **method `RealEnv._draw`** [L129-135]: `def _draw(self, tag, role, n, block)`
- **method `RealEnv.sample`** [L137-138]: `def sample(self, tag, role, n, block)`
- **method `RealEnv.ids`** [L140-141]: `def ids(self, tag, role, n, block)`
- **method `RealEnv.identity`** [L144-157]: `def identity(self, tag) -> bool`
- **method `RealEnv.check_checkpoints`** [L159-179]: `def check_checkpoints(self, tag) -> dict` - Meta (id, step 5000, payload_sha256 = parent TRAIN_RECORD) before any state.pt load;
- **method `RealEnv._checkpoint`** [L182-189]: `def _checkpoint(self, tag, j)`
- **method `RealEnv._model`** [L191-199]: `def _model(self, tag, j)`
- **method `RealEnv.production_charts`** [L202-216]: `def production_charts(self, tag) -> dict` - Frozen production charts of the parent world, re-hashed by require_frozen; no refit.
- **method `RealEnv.chart_cfg`** [L218-221]: `def chart_cfg(self) -> dict`
- **method `RealEnv.model_rows`** [L223-237]: `def model_rows(self, tag, k, role, canon) -> dict` - a = resid_post_3 at position 32; phi, supported = production chart extension.
- **method `RealEnv.extension`** [L239-242]: `def extension(self, tag, k, role, n) -> types.SimpleNamespace` - The production-chart extension of the first n rows of the latest `role` draw.
- **method `RealEnv.head`** [L244-249]: `def head(self, tag, k) -> dict`
- **method `RealEnv.logits`** [L251-261]: `def logits(self, tag, k, rep) -> np.ndarray` - Patched logits at (resid_post_3, 32) on the rows of the latest draw of the stage's
- **method `RealEnv.learning`** [L264-276]: `def learning(self, tag, k) -> str` - hwsb_eval.b1 unchanged on the VAL draw (float32 model predictive vs the oracle).
- **method `RealEnv._cf_dir`** [L278-291]: `def _cf_dir(self, tag) -> Path` - Per-world hwbm chart workspace: the frozen parent chart files, copied and re-hashed by
- **method `RealEnv.chart_fidelity`** [L293-303]: `def chart_fidelity(self, tag, k, val_a, val_ids) -> dict` - CF: k4b_charts.c0_val_gate on the VAL landmark rows, one direct chart per model.
- **method `RealEnv.o_gates`** [L306-310]: `def o_gates(self, tag) -> dict`
- **method `RealEnv.eps_for`** [L312-316]: `def eps_for(self, name) -> float`
- **method `RealEnv.registry`** [L318-332]: `def registry(self, version) -> dict`
- **method `RealEnv.registry_ref`** [L334-338]: `def registry_ref(self, version) -> dict` - Path (relative to the store) and sha256 of the manifest built in this stage.
- **function `real_env`** [L341-351]: `def real_env(ctx, root=None) -> dict`

