# `tools/hwbm/hwbm_known.py`

- Source: [tools/hwbm/hwbm_known.py](../../../../../tools/hwbm/hwbm_known.py)
- Kind: python
- Lines: 379

## Module docstring

> HWBM known cases: deterministic synthetic fixtures KS1-KS10, KI1-KI6, KP1 and the real-activation
> KC-R (API_CONTRACT.md section 14; design D section 11). Every builder takes an explicit rng.

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 13, via same directory)
- `import hwbm_carrier` -> [tools/hwbm/hwbm_carrier.py](hwbm_carrier.py.md) (line 16, via same directory)
- `import hwbm_decide` -> [tools/hwbm/hwbm_decide.py](hwbm_decide.py.md) (line 17, via same directory)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](hwbm_estimands.py.md) (line 18, via same directory)
- `import hwbm_inference` -> [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 19, via same directory)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 20, via same directory)
- `import hwbm_ln` -> [tools/hwbm/hwbm_ln.py](hwbm_ln.py.md) (line 21, via same directory)
- `import hwbm_numbound` -> [tools/hwbm/hwbm_numbound.py](hwbm_numbound.py.md) (line 22, via same directory)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 23, via same directory)
- `import hwbm_placebo` -> [tools/hwbm/hwbm_placebo.py](hwbm_placebo.py.md) (line 24, via same directory)
- `import hwbm_probes` -> [tools/hwbm/hwbm_probes.py](hwbm_probes.py.md) (line 25, via same directory)
- `import hwbm_reportonly` -> [tools/hwbm/hwbm_reportonly.py](hwbm_reportonly.py.md) (line 26, via same directory)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 28, via unique basename)
- `from hwbm_kcr import kc_r, kr3` -> [tools/hwbm/hwbm_kcr.py](hwbm_kcr.py.md) (line 29, via same directory)

### External (third-party)

- `numpy` (lines 27)

### Standard library

- `__future__` (lines 9)
- `dataclasses` (lines 11)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_b_endtoend.py](../../tests/hwbm/test_b_endtoend.py.md) (line 18, import)
- [tools/hwbm/hwbm_dry.py](hwbm_dry.py.md) (line 19, import)
- [tools/hwbm/hwbm_estage.py](hwbm_estage.py.md) (line 17, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 25, import)
- [tools/hwbm/hwbm_numcert.py](hwbm_numcert.py.md) (line 23, import)
- [tools/hwbm/hwbm_real_gates.py](hwbm_real_gates.py.md) (line 91, import)

## Top-level constants

- `GATES`
- `KC_FAIL`
- `M`
- `O_GATES`
- `_KS`

## Classes and functions

- **class `KnownCase`** [L38-43] decorators: @dataclasses.dataclass
- **class `PlantedModel`** [L46-62] - Toy final stage with the c2_model interface: ln_final then a bias-free unembed.
- **method `PlantedModel.__init__`** [L49-52]: `def __init__(self, W_U, gamma, beta, eps, B1, a0)`
- **method `PlantedModel.activations3`** [L54-57]: `def activations3(self, inputs) -> dict`
- **method `PlantedModel.patched_logits`** [L59-62]: `def patched_logits(self, inputs, site, rep) -> np.ndarray`
- **class `PlantedChart`** [L65-71]
- **method `PlantedChart.__init__`** [L66-67]: `def __init__(self, B1, a0)`
- **method `PlantedChart.extend`** [L69-71]: `def extend(self, rows) -> np.ndarray`
- **function `_capped_eta`** [L75-80]: `def _capped_eta(mu1) -> np.ndarray` - eta Newton of the capped moment; non-convergence is a technical failure (D section 4).
- **function `_beliefs`** [L83-94]: `def _beliefs(rng, n, zeta=0.0, kmax=4.0)`
- **function `_rows`** [L97-121]: `def _rows(rng, n, code, zeta=0.0, conf=False, kmax=4.0, extra=None)`
- **function `_targets`** [L124-127]: `def _targets(d)`
- **function `_cx`** [L130-138]: `def _cx(d, D)`
- **function `run_pipeline`** [L141-186]: `def run_pipeline(cal: dict, tst: dict, rng, B: int = 200, *, eps=None, interv=None, gates=None, o_gates=None, report_only=False) -> dict` - Production functions on rows -> {"stats", "theta", "V", "classification"}; eps [28]
- **function `_labels`** [L189-205]: `def _labels(out: dict) -> set`
- **function `_extra`** [L226-234]: `def _extra(kind)`
- **function `make_ks`** [L237-247]: `def make_ks(case: str, rng: np.random.Generator, n: int) -> KnownCase`
- **function `_ki_model`** [L251-256]: `def _ki_model(rng, d=24, zero_head=False, flip=False, eps=1.0, zero_beta=False)`
- **function `_ki_rows`** [L259-263]: `def _ki_rows(rng, m, n, perp_scale)`
- **function `make_ki`** [L266-268]: `def make_ki(case: str, rng: np.random.Generator, n: int) -> KnownCase`
- **function `make_kp`** [L271-272]: `def make_kp() -> KnownCase`
- **function `_check`** [L275-276]: `def _check(name, ok, observed)`
- **function `_run_ki`** [L279-333]: `def _run_ki(kc: KnownCase) -> dict`
- **function `_run_kp`** [L336-350]: `def _run_kp() -> dict`
- **function `run_known_case`** [L353-379]: `def run_known_case(kc: KnownCase) -> dict`

