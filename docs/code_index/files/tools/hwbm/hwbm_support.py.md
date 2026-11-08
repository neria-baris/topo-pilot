# `tools/hwbm/hwbm_support.py`

- Source: [tools/hwbm/hwbm_support.py](../../../../../tools/hwbm/hwbm_support.py)
- Kind: python
- Lines: 124

## Module docstring

> HWBM support screen: N2 references per arm, the exact-fraction cap and the per-arm gate
> (API_CONTRACT.md section 10; design D section 6.4, RC-2).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 12, via same directory)
- `import c1_gates` -> [tools/c1prime/c1_gates.py](../c1prime/c1_gates.py.md) (line 15, via unique basename)
- `import c2_code` -> [tools/c2_readout/c2_code.py](../c2_readout/c2_code.py.md) (line 16, via unique basename)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 18, via unique basename)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 72, via same directory) (inside a function)
- `import hwbm_ln` -> [tools/hwbm/hwbm_ln.py](hwbm_ln.py.md) (line 73, via same directory) (inside a function)
- `import hwbm_numties` -> [tools/hwbm/hwbm_numties.py](hwbm_numties.py.md) (line 74, via same directory) (inside a function)
- `import hwbm_placebo` -> [tools/hwbm/hwbm_placebo.py](hwbm_placebo.py.md) (line 75, via same directory) (inside a function)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 112, via same directory) (inside a function)
- `import hwbm_placebo` -> [tools/hwbm/hwbm_placebo.py](hwbm_placebo.py.md) (line 113, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 17)

### Standard library

- `__future__` (lines 8)
- `fractions` (lines 10)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_b_patching.py](../../tests/hwbm/test_b_patching.py.md) (line 18, import)
- [tools/hwbm/hwbm_dry.py](hwbm_dry.py.md) (line 24, import)
- [tools/hwbm/hwbm_estage.py](hwbm_estage.py.md) (line 22, import)
- [tools/hwbm/hwbm_gates.py](hwbm_gates.py.md) (line 24, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 28, import)
- [tools/hwbm/hwbm_numcert.py](hwbm_numcert.py.md) (line 26, import)

## Top-level constants

- `DOSE_ARMS`
- `SUPPORT`

## Classes and functions

- **function `fit_support`** [L24-28]: `def fit_support(a_cal_site: np.ndarray, w32_cal: np.ndarray) -> dict`
- **function `arm_fraction`** [L31-34]: `def arm_fraction(fit: dict, w32: np.ndarray, states: np.ndarray, mask: np.ndarray) -> float`
- **function `_exact`** [L37-38]: `def _exact(x: float) -> Fraction`
- **function `support_gate`** [L41-65]: `def support_gate(fit: dict, w32: np.ndarray, nat: np.ndarray, arms: dict, mask: np.ndarray) -> dict` - F_D = natural fraction on E; cap = max(1/20, F_D + 1/50) in exact Fractions; per-arm
- **function `intervention_rows`** [L68-106]: `def intervention_rows(a, carrier, c, w32, ref, kappa, frames, logits_fn, head, fit) -> dict` - Arms, patched-versus-closed-form agreement, the eligible mask, the p arrays for the
- **function `e1_support`** [L109-124]: `def e1_support(a, carrier, c, w32, ref, kappa, frames, fit) -> dict` - E1 SUP gate on VAL: the same arms and per-arm cap as `intervention_rows`, built from

