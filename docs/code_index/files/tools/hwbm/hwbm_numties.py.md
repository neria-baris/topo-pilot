# `tools/hwbm/hwbm_numties.py`

- Source: [tools/hwbm/hwbm_numties.py](../../../../../tools/hwbm/hwbm_numties.py)
- Kind: python
- Lines: 132

## Module docstring

> HWBM certified tie band of the discrete comparisons (ruling R-0299-1, job 0300).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 15, via same directory)
- `from hwbm_numblocks import gamma, softmax_bound` -> [tools/hwbm/hwbm_numblocks.py](hwbm_numblocks.py.md) (line 19, via same directory)

### External (third-party)

- `numpy` (lines 18)

### Standard library

- `__future__` (lines 13)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_estimands.py](hwbm_estimands.py.md) (line 153, import)
- [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 251, import)
- [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 57, import)
- [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 81, import)
- [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 89, import)
- [tools/hwbm/hwbm_numbound.py](hwbm_numbound.py.md) (line 23, import)
- [tools/hwbm/hwbm_support.py](hwbm_support.py.md) (line 70, import)

## Top-level constants

- `FRACTIONS`
- `Q_TABLE_FLOOR`

## Classes and functions

- **function `p_err`** [L25-30]: `def p_err(p) -> np.ndarray` - Softmax rounding bound of p from p itself (z - z_max = log(p / p_max)).
- **function `q_err`** [L33-36]: `def q_err(q) -> np.ndarray` - q = b T E (non-negative sums: gamma_{2*144+2} q) plus the I-projection table floor.
- **function `entropy_and_err`** [L39-48]: `def entropy_and_err(p, dp=0.0) -> tuple` - H = -sum p log p and its bound: gamma_{K+3} sum|p log p| + sum dp |log p + 1|.
- **function `gt_band`** [L51-54]: `def gt_band(mhat, b) -> tuple` - (decision of m > 0, ambiguous) under the band.
- **function `argmax_band`** [L57-65]: `def argmax_band(p, dp=0.0) -> tuple` - (index: lowest within 2b of the max, unique: tied set of size 1, ambiguous) per row;
- **function `entropy_order`** [L68-73]: `def entropy_order(p_plus, p_nat, p_minus, dps=(0.0, 0.0, 0.0)) -> tuple` - (H+ < H0 < H-, ambiguous) under the band.
- **function `mode_agree`** [L76-82]: `def mode_agree(p_plus, p_nat, p_minus, dps=(0.0, 0.0, 0.0), unique=False) -> tuple` - (common banded argmax on the three arms [and unique on each], ambiguous).
- **function `eligibility_band`** [L85-93]: `def eligibility_band(q_plus, q_nat, q_minus, kappa, feasible) -> tuple` - (eligible mask, ambiguous rows) of hwbm_intervention.eligibility; kappa is an exact
- **function `p_decisions`** [L96-101]: `def p_decisions(p_plus, p_nat, p_minus) -> tuple` - (entropy order, its ambiguity, mode retention, its ambiguity) of the model p arrays with
- **function `fraction_row_errs`** [L104-114]: `def fraction_row_errs(iv: dict, safety: float) -> dict` - Per-row errors of the fraction rows of hwbm_estimands.row_arrays: 1 on an ambiguous row,
- **function `a_rad_elig_terms`** [L117-125]: `def a_rad_elig_terms(rows: dict, sel, theta_a: float, theta_pl: float) -> tuple` - Max |row term| of A_rad and of A_rad - mean A_p over the rows (for one flipped
- **function `limit_for`** [L128-131]: `def limit_for(name: str) -> float` - Fraction statistics: M (up to 1 % ambiguous rows); every other statistic: M/100.

