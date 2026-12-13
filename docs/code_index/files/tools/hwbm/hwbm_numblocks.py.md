# `tools/hwbm/hwbm_numblocks.py`

- Source: [tools/hwbm/hwbm_numblocks.py](../../../../../tools/hwbm/hwbm_numblocks.py)
- Kind: python
- Lines: 95

## Module docstring

> HWBM building-block a-posteriori bounds (split out of hwbm_numbound for the 400-line rule):
> the constants u, SAFETY, gamma_n, and the LN closed form, logits, LN-mediated logits, softmax and
> eta Newton bounds (ruling R-0294-1 point 4). See hwbm_numbound for the model.

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 8, via same directory)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 84, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 11)

### Standard library

- `__future__` (lines 6)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_numbound.py](hwbm_numbound.py.md) (line 25, import)
- [tools/hwbm/hwbm_numties.py](hwbm_numties.py.md) (line 19, import)

## Top-level constants

- `SAFETY`
- `U`

## Classes and functions

- **function `gamma`** [L17-19]: `def gamma(n: int) -> float`
- **function `_2d`** [L22-24]: `def _2d(x)`
- **function `ln_bound`** [L27-43]: `def ln_bound(a, g, beta, eps) -> dict` - hwbm_ln.sigma and ln_out: centring (proportional to u |mean| / sigma), sigma, output.
- **function `logits_bound`** [L46-50]: `def logits_bound(a, WU, g, beta, eps) -> np.ndarray` - hwbm_ln.closed_form_logits: ln_out(a) @ WU^T.
- **function `ln_mediated_bound`** [L53-67]: `def ln_mediated_bound(Wp, a, a_pm, g, beta, eps) -> np.ndarray` - hwbm_ln.ln_mediated_logits: Wp beta + (sigma(a)/sigma(a_pm)) Wp (u - beta).
- **function `softmax_bound`** [L70-78]: `def softmax_bound(z, dz=0.0) -> np.ndarray` - hwbm_ln.softmax with logits carrying the absolute error dz.
- **function `eta_bound`** [L81-95]: `def eta_bound(eta, target) -> np.ndarray` - eta Newton (hwbm_oracle.max_ent_eta): |eta - eta*| <= ||C^-1|| (|m(eta) - t| + err(m)),

