# `tools/hwbm/hwbm_kcr.py`

- Source: [tools/hwbm/hwbm_kcr.py](../../../../../tools/hwbm/hwbm_kcr.py)
- Kind: python
- Lines: 80

## Module docstring

> HWBM real-activation known cases KR1-KR3 (moved verbatim out of hwbm_known to keep every
> module within 400 lines; hwbm_known re-exports kc_r and kr3).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 8, via same directory)
- `import hwbm_carrier` -> [tools/hwbm/hwbm_carrier.py](hwbm_carrier.py.md) (line 11, via same directory)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](hwbm_estimands.py.md) (line 12, via same directory)
- `import hwbm_inference` -> [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 13, via same directory)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 14, via same directory)
- `import hwbm_ln` -> [tools/hwbm/hwbm_ln.py](hwbm_ln.py.md) (line 15, via same directory)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 16, via same directory)
- `import hwbm_probes` -> [tools/hwbm/hwbm_probes.py](hwbm_probes.py.md) (line 17, via same directory)
- `import k4b_scores` -> [tools/k4b/k4b_scores.py](../k4b/k4b_scores.py.md) (line 18, via unique basename)
- `import c2_model` -> [tools/c2_readout/c2_model.py](../c2_readout/c2_model.py.md) (line 26, via unique basename) (inside a function)

### External (third-party)

- `numpy` (lines 19)

### Standard library

- `__future__` (lines 4)
- `copy` (lines 6)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 29, import)

## Top-level constants

- `M`

## Classes and functions

- **function `kc_r`** [L24-43]: `def kc_r(model64, basis: dict, B1: np.ndarray, rows: dict, policy) -> dict` - KR1/KR2 (annihilating head patched at resid_post_3 / ln_final_out) on the real model.
- **function `_decoy_cx`** [L46-54]: `def _decoy_cx(x: dict, cc: dict, D: np.ndarray, zmed: float, a0: np.ndarray) -> dict` - Predictor-set input of one role under the decoy carrier: the decoy coordinates, their
- **function `kr3`** [L57-80]: `def kr3(cal: dict, val: dict, rng: np.random.Generator, draws: int = 200) -> dict` - KR3 (design l.223): G_{R|C} of hwbm_estimands (kappa; sets C and C+r, the same probe

