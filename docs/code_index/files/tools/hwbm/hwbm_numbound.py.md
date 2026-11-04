# `tools/hwbm/hwbm_numbound.py`

- Source: [tools/hwbm/hwbm_numbound.py](../../../../../tools/hwbm/hwbm_numbound.py)
- Kind: python
- Lines: 392

## Module docstring

> HWBM run-time a-posteriori rounding-error bounds (ruling R-0294-1; design D 7.1 l.119, 8, 8.1).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 19, via same directory)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](hwbm_estimands.py.md) (line 22, via same directory)
- `import hwbm_numties` -> [tools/hwbm/hwbm_numties.py](hwbm_numties.py.md) (line 23, via same directory)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 203, via same directory) (inside a function)
- `import hwbm_stage_o` -> [tools/hwbm/hwbm_stage_o.py](hwbm_stage_o.py.md) (line 348, via same directory) (inside a function)
- `import hwbm_inference` -> [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 371, via same directory) (inside a function)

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

- [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 250, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 28, import)
- [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 22, import)
- [tools/hwbm/hwbm_stage_o.py](hwbm_stage_o.py.md) (line 17, import)

## Top-level constants

- `SAFETY`
- `U`

## Classes and functions

- **function `gamma`** [L30-32]: `def gamma(n: int) -> float`
- **function `limit`** [L35-37]: `def limit() -> float` - The executability limit M/100 (M read from the config).
- **function `_2d`** [L40-42]: `def _2d(x)`
- **function `predict_err`** [L46-50]: `def predict_err(m, X) -> np.ndarray` - Ridge prediction F = ((X - mean)/scale) @ W + b (hwbm_probes.predict), map as given.
- **function `ridge_fit_err`** [L53-72]: `def ridge_fit_err(X, Y, m, X_new) -> np.ndarray` - |predict(m, X_new) - exact ridge prediction| for the map m = fit_ridge(X, Y, m.lam, std):
- **function `linear_err`** [L75-78]: `def linear_err(c, D) -> np.ndarray` - F = c @ D^T.
- **function `project_err`** [L81-92]: `def project_err(target: str, F, dF) -> np.ndarray` - Error after the projection of the prediction (disk for mu_k, simplex for pi, clip for
- **function `row_loss_err`** [L95-100]: `def row_loss_err(Y, F, dF) -> np.ndarray` - l = sum_k (Y_k - F_k)^2 with F carrying the absolute error dF.
- **function `variance_norm_err`** [L103-113]: `def variance_norm_err(Y) -> float` - hwbm_estimands.variance_norm: sum_j var(Y_j) (mean, centring, squares, sums).
- **function `norm_loss_err`** [L116-119]: `def norm_loss_err(loss, dl, v: float, dv: float = 0.0) -> np.ndarray` - Per-row error of loss / V.
- **function `increment_err`** [L122-126]: `def increment_err(lb, dlb, lf, dlf, v: float, dv: float = 0.0) -> np.ndarray` - Per-row error of (l_base - l_full) / V: from sum|operands|, not from the result.
- **function `diff_err`** [L129-130]: `def diff_err(x, dx, y, dy) -> np.ndarray`
- **function `prob_diff_err`** [L133-136]: `def prob_diff_err(q_plus, q_minus, dq_plus=0.0, dq_minus=0.0) -> np.ndarray` - d = q+ - q- (proportional to u max|q| when the operands carry errors).
- **function `dot_rows_err`** [L139-143]: `def dot_rows_err(x, dx, y, dy) -> np.ndarray` - Per-row error of sum_k x_k y_k.
- **function `ln_bound`** [L146-162]: `def ln_bound(a, g, beta, eps) -> dict` - hwbm_ln.sigma and ln_out: centring (proportional to u |mean| / sigma), sigma, output.
- **function `logits_bound`** [L165-169]: `def logits_bound(a, WU, g, beta, eps) -> np.ndarray` - hwbm_ln.closed_form_logits: ln_out(a) @ WU^T.
- **function `ln_mediated_bound`** [L172-186]: `def ln_mediated_bound(Wp, a, a_pm, g, beta, eps) -> np.ndarray` - hwbm_ln.ln_mediated_logits: Wp beta + (sigma(a)/sigma(a_pm)) Wp (u - beta).
- **function `softmax_bound`** [L189-197]: `def softmax_bound(z, dz=0.0) -> np.ndarray` - hwbm_ln.softmax with logits carrying the absolute error dz.
- **function `eta_bound`** [L200-214]: `def eta_bound(eta, target) -> np.ndarray` - eta Newton (hwbm_oracle.max_ent_eta): |eta - eta*| <= ||C^-1|| (|m(eta) - t| + err(m)),
- **function `a_rad_bound`** [L217-225]: `def a_rad_bound(p_plus, p_minus, q_plus, q_minus, mask) -> float` - hwbm_intervention.a_rad (sum dp.d / sum d.d over the eligible rows).
- **function `rows_err`** [L229-274]: `def rows_err(frozen: dict, test_rows: dict, V_err: dict | None = None) -> dict` - Per-row absolute errors of hwbm_estimands.row_arrays (same keys), from the frozen maps,
- **function `_sel`** [L278-280]: `def _sel(x, idx)`
- **function `_err`** [L283-285]: `def _err(row_err, key, x, idx)`
- **function `_ratio`** [L288-298]: `def _ratio(rows, row_err, name, idx) -> tuple`
- **function `_mean_bound`** [L301-302]: `def _mean_bound(x, ex) -> float`
- **function `theta_bound`** [L305-342]: `def theta_bound(rows: dict, V: dict, idx=None, row_err: dict | None = None, V_err: dict | None = None) -> np.ndarray` - eps_run of the 28 statistics of hwbm_estimands.theta_from_rows (same rows, V, idx), in
- **function `theta_o_bound`** [L345-361]: `def theta_o_bound(per: dict, tag, idx=None) -> np.ndarray` - eps_run of the stage-O statistics (hwbm_stage_o.theta_o, O_NAMES order), SAFETY included;
- **function `scoped_eps`** [L365-387]: `def scoped_eps(env, names, run: dict | None = None) -> tuple` - ({name: eps_used}, numerical families). eps_used =
- **function `over_limit`** [L390-392]: `def over_limit(run: dict) -> dict` - {name: eps_run} of the statistics that are not executable (eps_run > M/100, or nan).

