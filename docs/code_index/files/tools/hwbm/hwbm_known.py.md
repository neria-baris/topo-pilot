# `tools/hwbm/hwbm_known.py`

- Source: [tools/hwbm/hwbm_known.py](../../../../../tools/hwbm/hwbm_known.py)
- Kind: python
- Lines: 407

## Module docstring

> HWBM known cases: deterministic synthetic fixtures KS1-KS10, KI1-KI6, KP1 and the real-activation
> KC-R (API_CONTRACT.md section 14; design D section 11). Every builder takes an explicit rng.

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 14, via same directory)
- `import hwbm_carrier` -> [tools/hwbm/hwbm_carrier.py](hwbm_carrier.py.md) (line 17, via same directory)
- `import hwbm_decide` -> [tools/hwbm/hwbm_decide.py](hwbm_decide.py.md) (line 18, via same directory)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](hwbm_estimands.py.md) (line 19, via same directory)
- `import hwbm_inference` -> [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 20, via same directory)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 21, via same directory)
- `import hwbm_ln` -> [tools/hwbm/hwbm_ln.py](hwbm_ln.py.md) (line 22, via same directory)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 23, via same directory)
- `import hwbm_placebo` -> [tools/hwbm/hwbm_placebo.py](hwbm_placebo.py.md) (line 24, via same directory)
- `import hwbm_probes` -> [tools/hwbm/hwbm_probes.py](hwbm_probes.py.md) (line 25, via same directory)
- `import k4b_scores` -> [tools/k4b/k4b_scores.py](../k4b/k4b_scores.py.md) (line 26, via unique basename)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 28, via unique basename)
- `import c2_model` -> [tools/c2_readout/c2_model.py](../c2_readout/c2_model.py.md) (line 368, via unique basename) (inside a function)

### External (third-party)

- `numpy` (lines 27)

### Standard library

- `__future__` (lines 9)
- `copy` (lines 11)
- `dataclasses` (lines 12)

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
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 29, import)
- [tools/hwbm/hwbm_real.py](hwbm_real.py.md) (line 26, import)

## Top-level constants

- `GATES`
- `KC_FAIL`
- `M`
- `O_GATES`
- `_KS`

## Classes and functions

- **class `KnownCase`** [L37-42] decorators: @dataclasses.dataclass
- **class `PlantedModel`** [L45-61] - Toy final stage with the c2_model interface: ln_final then a bias-free unembed.
- **method `PlantedModel.__init__`** [L48-51]: `def __init__(self, W_U, gamma, beta, eps, B1, a0)`
- **method `PlantedModel.activations3`** [L53-56]: `def activations3(self, inputs) -> dict`
- **method `PlantedModel.patched_logits`** [L58-61]: `def patched_logits(self, inputs, site, rep) -> np.ndarray`
- **class `PlantedChart`** [L64-70]
- **method `PlantedChart.__init__`** [L65-66]: `def __init__(self, B1, a0)`
- **method `PlantedChart.extend`** [L68-70]: `def extend(self, rows) -> np.ndarray`
- **function `_capped_eta`** [L74-79]: `def _capped_eta(mu1) -> np.ndarray` - eta Newton of the capped moment; non-convergence is a technical failure (D section 4).
- **function `_beliefs`** [L82-93]: `def _beliefs(rng, n, zeta=0.0, kmax=4.0)`
- **function `_rows`** [L96-120]: `def _rows(rng, n, code, zeta=0.0, conf=False, kmax=4.0, extra=None)`
- **function `_targets`** [L123-126]: `def _targets(d)`
- **function `_cx`** [L129-137]: `def _cx(d, D)`
- **function `run_pipeline`** [L140-171]: `def run_pipeline(cal: dict, tst: dict, rng, B: int = 200, *, eps=None, interv=None, gates=None, o_gates=None) -> dict` - Production functions on rows -> {"stats", "theta", "V", "classification"}; eps [28]
- **function `_labels`** [L174-189]: `def _labels(out: dict) -> set`
- **function `_extra`** [L210-218]: `def _extra(kind)`
- **function `make_ks`** [L221-231]: `def make_ks(case: str, rng: np.random.Generator, n: int) -> KnownCase`
- **function `_ki_model`** [L235-240]: `def _ki_model(rng, d=24, zero_head=False, flip=False, eps=1.0, zero_beta=False)`
- **function `_ki_rows`** [L243-247]: `def _ki_rows(rng, m, n, perp_scale)`
- **function `make_ki`** [L250-252]: `def make_ki(case: str, rng: np.random.Generator, n: int) -> KnownCase`
- **function `make_kp`** [L255-256]: `def make_kp() -> KnownCase`
- **function `_check`** [L259-260]: `def _check(name, ok, observed)`
- **function `_run_ki`** [L263-317]: `def _run_ki(kc: KnownCase) -> dict`
- **function `_run_kp`** [L320-334]: `def _run_kp() -> dict`
- **function `run_known_case`** [L337-363]: `def run_known_case(kc: KnownCase) -> dict`
- **function `kc_r`** [L366-385]: `def kc_r(model64, basis: dict, B1: np.ndarray, rows: dict, policy) -> dict` - KR1/KR2 (annihilating head patched at resid_post_3 / ln_final_out) on the real model.
- **function `kr3`** [L388-407]: `def kr3(cal: dict, val: dict, rng: np.random.Generator, draws: int = 200) -> dict` - KR3: a carrier fitted on the SHA-phase decoy must not give a lower bound of the radius

