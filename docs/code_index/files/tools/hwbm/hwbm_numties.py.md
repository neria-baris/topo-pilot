# `tools/hwbm/hwbm_numties.py`

- Source: [tools/hwbm/hwbm_numties.py](../../../../../tools/hwbm/hwbm_numties.py)
- Kind: python
- Lines: 157

## Module docstring

> HWBM certified tie band of the discrete comparisons (ruling R-0299-1, job 0300).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 15, via same directory)
- `from hwbm_numblocks import SAFETY, gamma, softmax_bound` -> [tools/hwbm/hwbm_numblocks.py](hwbm_numblocks.py.md) (line 19, via same directory)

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

- [tests/hwbm/test_numcert_b_ties.py](../../tests/hwbm/test_numcert_b_ties.py.md) (line 14, import)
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

- **function `p_err`** [L25-34]: `def p_err(p, dlogit=0.0) -> np.ndarray` - Softmax bound of p from p itself (z - z_max = log(p / p_max)) with the logit operand error
- **function `q_err`** [L37-40]: `def q_err(q) -> np.ndarray` - q = b T E (non-negative sums: gamma_{2*144+2} q) plus the I-projection table floor.
- **function `entropy_and_err`** [L43-52]: `def entropy_and_err(p, dp=0.0) -> tuple` - H = -sum p log p and its bound: gamma_{K+3} sum|p log p| + sum dp |log p + 1|.
- **function `gt_band`** [L55-58]: `def gt_band(mhat, b) -> tuple` - (decision of m > 0, ambiguous) under the band.
- **function `argmax_band`** [L61-69]: `def argmax_band(p, dp=0.0) -> tuple` - (index: lowest within 2b of the max, unique: tied set of size 1, ambiguous) per row;
- **function `entropy_order`** [L72-77]: `def entropy_order(p_plus, p_nat, p_minus, dps=(0.0, 0.0, 0.0)) -> tuple` - (H+ < H0 < H-, ambiguous) under the band.
- **function `mode_agree`** [L80-86]: `def mode_agree(p_plus, p_nat, p_minus, dps=(0.0, 0.0, 0.0), unique=False) -> tuple` - (common banded argmax on the three arms [and unique on each], ambiguous).
- **function `eligibility_band`** [L89-97]: `def eligibility_band(q_plus, q_nat, q_minus, kappa, feasible) -> tuple` - (eligible mask, ambiguous rows) of hwbm_intervention.eligibility; kappa is an exact
- **function `p_decisions`** [L100-106]: `def p_decisions(p_plus, p_nat, p_minus, dlogit=None) -> tuple` - (entropy order, its ambiguity, mode retention, its ambiguity) of the model p arrays with
- **function `fraction_row_errs`** [L109-119]: `def fraction_row_errs(iv: dict, safety: float) -> dict` - Per-row errors of the fraction rows of hwbm_estimands.row_arrays: 1 on an ambiguous row,
- **function `_unmasked_terms`** [L122-131]: `def _unmasked_terms(iv: dict) -> dict` - Per-row A_rad terms computed WITHOUT the eligibility mask (job 0302 fix of the 0301
- **function `a_rad_elig_terms`** [L134-142]: `def a_rad_elig_terms(row_err: dict, sel) -> dict` - Over the ambiguous eligibility rows, whatever their current mask (unmasked terms of
- **function `toggle_bound`** [L145-150]: `def toggle_bound(k: float, D: float, maxnum: float, maxden: float, theta: float) -> float` - Exact bound of |N'/D' - N/D| when k rows toggle (each |num| <= maxnum, den <= maxden):
- **function `limit_for`** [L153-156]: `def limit_for(name: str) -> float` - Fraction statistics: M (up to 1 % ambiguous rows); every other statistic: M/100.

