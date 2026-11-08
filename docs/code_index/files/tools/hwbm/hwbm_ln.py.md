# `tools/hwbm/hwbm_ln.py`

- Source: [tools/hwbm/hwbm_ln.py](../../../../../tools/hwbm/hwbm_ln.py)
- Kind: python
- Lines: 67

## Module docstring

> HWBM LayerNorm closed form of the final stage and the carrier-annihilating head
> (API_CONTRACT.md section 8; design D sections 6.4, 11, RC-1).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 9, via same directory)

### External (third-party)

- `numpy` (lines 12)

### Standard library

- `__future__` (lines 7)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_b_endtoend.py](../../tests/hwbm/test_b_endtoend.py.md) (line 84, import)
- [tests/hwbm/test_b_ln.py](../../tests/hwbm/test_b_ln.py.md) (line 13, import)
- [tests/hwbm/test_numcert_b_ridge_ln.py](../../tests/hwbm/test_numcert_b_ridge_ln.py.md) (line 8, import)
- [tools/hwbm/hwbm_dry.py](hwbm_dry.py.md) (line 20, import)
- [tools/hwbm/hwbm_estage.py](hwbm_estage.py.md) (line 18, import)
- [tools/hwbm/hwbm_kcr.py](hwbm_kcr.py.md) (line 15, import)
- [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 21, import)
- [tools/hwbm/hwbm_support.py](hwbm_support.py.md) (line 73, import)

## Top-level constants

- none

## Classes and functions

- **function `_centre`** [L15-17]: `def _centre(x: np.ndarray) -> np.ndarray`
- **function `sigma`** [L20-21]: `def sigma(x: np.ndarray, eps: float) -> np.ndarray`
- **function `ln_out`** [L24-25]: `def ln_out(a: np.ndarray, gamma: np.ndarray, beta: np.ndarray, eps: float) -> np.ndarray`
- **function `closed_form_logits`** [L28-30]: `def closed_form_logits(a, WU, gamma, beta, eps) -> np.ndarray` - The independent route: ln_out(a) @ WU^T (the unembed has no bias).
- **function `softmax`** [L33-36]: `def softmax(z: np.ndarray) -> np.ndarray`
- **function `relative_agreement`** [L39-42]: `def relative_agreement(x: np.ndarray, y: np.ndarray) -> float` - max|x - y| / max(1, max|y|): the formula of the technical agreement gates.
- **function `annihilating_head`** [L45-54]: `def annihilating_head(WU: np.ndarray, gamma: np.ndarray, B1: np.ndarray) -> np.ndarray` - W' = WU (I - Pi_B), Pi_B the orthogonal projector onto span(diag(gamma) J B1) (KI2b; the
- **function `ln_mediated_logits`** [L57-61]: `def ln_mediated_logits(Wp, a, a_pm, gamma, beta, eps) -> np.ndarray` - Wp beta + (sigma(a)/sigma(a_pm)) Wp (u - beta), u = ln_out(a) (KI2b closed form).
- **function `direct_ln_patch_delta`** [L64-67]: `def direct_ln_patch_delta(gamma, J, B1, c, sigma_a, dose) -> np.ndarray` - dose * gamma * (J B1 c) / sigma(a) (KI2c direction at ln_final_out).

