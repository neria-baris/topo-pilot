# `tools/hwbm/hwbm_numbound.py`

- Source: [tools/hwbm/hwbm_numbound.py](../../../../../tools/hwbm/hwbm_numbound.py)
- Kind: python
- Lines: 332

## Module docstring

> HWBM run-time a-posteriori rounding-error bounds (ruling R-0294-1; design D 7.1 l.119, 8, 8.1).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 19, via same directory)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](hwbm_estimands.py.md) (line 22, via same directory)
- `import hwbm_numties` -> [tools/hwbm/hwbm_numties.py](hwbm_numties.py.md) (line 23, via same directory)
- `from hwbm_numblocks import SAFETY, U, eta_bound, gamma, ln_bound, ln_mediated_bound, logits_bound, softmax_bound` -> [tools/hwbm/hwbm_numblocks.py](hwbm_numblocks.py.md) (line 25, via same directory)
- `import hwbm_stage_o` -> [tools/hwbm/hwbm_stage_o.py](hwbm_stage_o.py.md) (line 287, via same directory) (inside a function)
- `import hwbm_inference` -> [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 310, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 24)

### Standard library

- `__future__` (lines 17)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/numcert_common_b.py](../../tests/hwbm/numcert_common_b.py.md) (line 17, import)
- [tests/hwbm/test_numcert_b.py](../../tests/hwbm/test_numcert_b.py.md) (line 11, import)
- [tests/hwbm/test_numcert_b_oracle.py](../../tests/hwbm/test_numcert_b_oracle.py.md) (line 12, import)
- [tests/hwbm/test_numcert_b_ridge_ln.py](../../tests/hwbm/test_numcert_b_ridge_ln.py.md) (line 9, import)
- [tests/hwbm/test_numcert_b_ties.py](../../tests/hwbm/test_numcert_b_ties.py.md) (line 13, import)
- [tools/hwbm/hwbm_estage.py](hwbm_estage.py.md) (line 19, import)
- [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 268, import)
- [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 22, import)
- [tools/hwbm/hwbm_stage_o.py](hwbm_stage_o.py.md) (line 17, import)

## Top-level constants

- none

## Classes and functions

- **function `limit`** [L37-39]: `def limit() -> float` - The executability limit M/100 (M read from the config).
- **function `_2d`** [L42-44]: `def _2d(x)`
- **function `predict_err`** [L48-52]: `def predict_err(m, X) -> np.ndarray` - Ridge prediction F = ((X - mean)/scale) @ W + b (hwbm_probes.predict), map as given.
- **function `ridge_fit_err`** [L55-74]: `def ridge_fit_err(X, Y, m, X_new) -> np.ndarray` - |predict(m, X_new) - exact ridge prediction| for the map m = fit_ridge(X, Y, m.lam, std):
- **function `linear_err`** [L77-80]: `def linear_err(c, D) -> np.ndarray` - F = c @ D^T.
- **function `project_err`** [L83-94]: `def project_err(target: str, F, dF) -> np.ndarray` - Error after the projection of the prediction (disk for mu_k, simplex for pi, clip for
- **function `row_loss_err`** [L97-102]: `def row_loss_err(Y, F, dF) -> np.ndarray` - l = sum_k (Y_k - F_k)^2 with F carrying the absolute error dF.
- **function `variance_norm_err`** [L105-115]: `def variance_norm_err(Y) -> float` - hwbm_estimands.variance_norm: sum_j var(Y_j) (mean, centring, squares, sums).
- **function `norm_loss_err`** [L118-121]: `def norm_loss_err(loss, dl, v: float, dv: float = 0.0) -> np.ndarray` - Per-row error of loss / V.
- **function `increment_err`** [L124-128]: `def increment_err(lb, dlb, lf, dlf, v: float, dv: float = 0.0) -> np.ndarray` - Per-row error of (l_base - l_full) / V: from sum|operands|, not from the result.
- **function `diff_err`** [L131-132]: `def diff_err(x, dx, y, dy) -> np.ndarray`
- **function `prob_diff_err`** [L135-138]: `def prob_diff_err(q_plus, q_minus, dq_plus=0.0, dq_minus=0.0) -> np.ndarray` - d = q+ - q- (proportional to u max|q| when the operands carry errors).
- **function `dot_rows_err`** [L141-145]: `def dot_rows_err(x, dx, y, dy) -> np.ndarray` - Per-row error of sum_k x_k y_k.
- **function `a_rad_bound`** [L148-156]: `def a_rad_bound(p_plus, p_minus, q_plus, q_minus, mask) -> float` - hwbm_intervention.a_rad (sum dp.d / sum d.d over the eligible rows).
- **function `rows_err`** [L160-205]: `def rows_err(frozen: dict, test_rows: dict, V_err: dict | None = None) -> dict` - Per-row absolute errors of hwbm_estimands.row_arrays (same keys), from the frozen maps,
- **function `_sel`** [L209-211]: `def _sel(x, idx)`
- **function `_err`** [L214-216]: `def _err(row_err, key, x, idx)`
- **function `_ratio`** [L219-229]: `def _ratio(rows, row_err, name, idx) -> tuple`
- **function `_mean_bound`** [L232-233]: `def _mean_bound(x, ex) -> float`
- **function `theta_bound`** [L236-281]: `def theta_bound(rows: dict, V: dict, idx=None, row_err: dict | None = None, V_err: dict | None = None) -> np.ndarray` - eps_run of the 28 statistics of hwbm_estimands.theta_from_rows (same rows, V, idx), in
- **function `theta_o_bound`** [L284-300]: `def theta_o_bound(per: dict, tag, idx=None) -> np.ndarray` - eps_run of the stage-O statistics (hwbm_stage_o.theta_o, O_NAMES order), SAFETY included;
- **function `scoped_eps`** [L304-326]: `def scoped_eps(env, names, run: dict | None = None) -> tuple` - ({name: eps_used}, numerical families). eps_used =
- **function `over_limit`** [L329-332]: `def over_limit(run: dict) -> dict` - {name: eps_run} of the statistics that are not executable: eps_run (or nan) above M/100,

