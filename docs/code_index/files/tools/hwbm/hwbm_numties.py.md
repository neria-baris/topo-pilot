# `tools/hwbm/hwbm_numties.py`

- Source: [tools/hwbm/hwbm_numties.py](../../../../../tools/hwbm/hwbm_numties.py)
- Kind: python
- Lines: 68

## Module docstring

> HWBM near-tie bound of the fraction statistics (ruling 5 of jobs/0296/review.md, job 0299).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 12, via same directory)

### External (third-party)

- `numpy` (lines 15)

### Standard library

- `__future__` (lines 10)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 251, import)
- [tools/hwbm/hwbm_numbound.py](hwbm_numbound.py.md) (line 23, import)
- [tools/hwbm/hwbm_support.py](hwbm_support.py.md) (line 70, import)

## Top-level constants

- `U`

## Classes and functions

- **function `_gamma`** [L20-21]: `def _gamma(n: int) -> float`
- **function `entropy_and_err`** [L24-31]: `def entropy_and_err(p) -> tuple` - H = -sum p log p (hws_oracle.entropy_rows; p taken as exact operands) and its bound
- **function `entropy_order_ties`** [L34-37]: `def entropy_order_ties(p_plus, p_nat, p_minus) -> np.ndarray` - Rows where H+ < H0 < H- can flip: a margin <= the sum of the two entropies' bounds.
- **function `mode_ties`** [L40-48]: `def mode_ties(*ps, dp=0.0) -> np.ndarray` - Rows where an argmax can flip: top1 - top2 <= 2 dp (dp the entries' error; with exact
- **function `eligibility_ties`** [L51-56]: `def eligibility_ties(q_plus, q_nat, q_minus, kappa, feasible) -> np.ndarray` - Rows where hwbm_intervention.eligibility (hence coverage, kappa_E) can flip: entropy
- **function `fraction_row_errs`** [L59-68]: `def fraction_row_errs(iv: dict, safety: float) -> dict` - Per-row errors of the fraction rows of hwbm_estimands.row_arrays: 1 on a tie row, divided

