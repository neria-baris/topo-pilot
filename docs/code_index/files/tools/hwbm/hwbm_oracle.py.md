# `tools/hwbm/hwbm_oracle.py`

- Source: [tools/hwbm/hwbm_oracle.py](../../../../../tools/hwbm/hwbm_oracle.py)
- Kind: python
- Lines: 321

## Module docstring

> HWBM oracle quantities: cell marginal, Fourier moments, max-ent eta, I-projection, polygon cap,
> confounds, Tier 2 functionals (API_CONTRACT.md section 4; design D sections 1.2, 5, 6.4).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 21, via same directory)
- `import c1_oracle` -> [tools/c1prime/c1_oracle.py](../c1prime/c1_oracle.py.md) (line 24, via unique basename)
- `import hws_oracle` -> [tools/hws/hws_oracle.py](../hws/hws_oracle.py.md) (line 25, via unique basename)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 27, via unique basename)

### External (third-party)

- `numpy` (lines 26)

### Standard library

- `__future__` (lines 17)
- `fractions` (lines 19)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_b_endtoend.py](../../tests/hwbm/test_b_endtoend.py.md) (line 229, import)
- [tests/hwbm/test_numcert_b_oracle.py](../../tests/hwbm/test_numcert_b_oracle.py.md) (line 13, import)
- [tools/hwbm/hwbm_carrier.py](hwbm_carrier.py.md) (line 176, import)
- [tools/hwbm/hwbm_dry.py](hwbm_dry.py.md) (line 22, import)
- [tools/hwbm/hwbm_estage.py](hwbm_estage.py.md) (line 20, import)
- [tools/hwbm/hwbm_gates.py](hwbm_gates.py.md) (line 21, import)
- [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 235, import)
- [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 254, import)
- [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 13, import)
- [tools/hwbm/hwbm_kcr.py](hwbm_kcr.py.md) (line 16, import)
- [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 23, import)
- [tools/hwbm/hwbm_numblocks.py](hwbm_numblocks.py.md) (line 84, import)
- [tools/hwbm/hwbm_probes.py](hwbm_probes.py.md) (line 17, import)
- [tools/hwbm/hwbm_stage_o.py](hwbm_stage_o.py.md) (line 18, import)

## Top-level constants

- `NX`
- `STATE_X`
- `STATE_Y`
- `THETA`
- `U`
- `_COS_EXACT`
- `_UNIT12`

## Classes and functions

- **function `cell_marginal`** [L38-42]: `def cell_marginal(b: np.ndarray) -> np.ndarray`
- **function `fourier_moments`** [L45-50]: `def fourier_moments(pi_b: np.ndarray, k_max: int = 6) -> np.ndarray`
- **function `kappa_psibar`** [L53-57]: `def kappa_psibar(mu1: np.ndarray) -> tuple[np.ndarray, np.ndarray]`
- **function `transition_multiplier`** [L60-62]: `def transition_multiplier(p: float, k: int) -> float`
- **function `transition_multiplier_exact`** [L69-73]: `def transition_multiplier_exact(p: Fraction, k: int) -> Fraction`
- **function `check_multiplier_against_T`** [L76-84]: `def check_multiplier_against_T(T: np.ndarray, p: float, tol: float = 1e-12) -> dict` - O-1: max |T f_k - lambda_k f_k| per k (right action on states).
- **function `polygon_radial`** [L87-89]: `def polygon_radial(psi: np.ndarray) -> np.ndarray`
- **function `cap_moment`** [L92-97]: `def cap_moment(mu1: np.ndarray) -> np.ndarray`
- **function `_damped_newton`** [L100-140]: `def _damped_newton(fun, target, x0, tol, max_iter, bound=1000.0)` - Per-row damped Newton on fun(x, idx) = target[idx]; fun returns (value[k,2], jac[k,2,2])
- **function `_eta_fun`** [L143-150]: `def _eta_fun(eta, idx=None)`
- **function `max_ent_eta`** [L153-156]: `def max_ent_eta(mu1c: np.ndarray, tol: float = 1e-13, max_iter: int = 200)`
- **function `maxent_moments`** [L159-163]: `def maxent_moments(eta: np.ndarray, k_max: int) -> np.ndarray`
- **function `_iproj_batch`** [L166-193]: `def _iproj_batch(B: np.ndarray, s: float, tol: float, max_iter: int)` - b_s = b exp(lam.u(theta_x)) / Z_y(lam) * m_y per axial column y (axial marginal m kept).
- **function `i_projection`** [L196-201]: `def i_projection(b: np.ndarray, s: float, tol: float = 1e-12, max_iter: int = 200) -> dict`
- **function `i_projection_rows`** [L204-207]: `def i_projection_rows(B: np.ndarray, s: float, tol: float = 1e-12, max_iter: int = 200)` - Batched i_projection over rows of B [n,144]: (b_s [n,144], feasible [n], residual [n]).
- **function `predictive_rows`** [L210-211]: `def predictive_rows(b: np.ndarray, T: np.ndarray, E: np.ndarray) -> np.ndarray`
- **function `oracle_rows`** [L214-220]: `def oracle_rows(T, E, pi, canon32: np.ndarray) -> dict`
- **function `check_stochastic`** [L223-232]: `def check_stochastic(q: np.ndarray, ref: np.ndarray | None = None) -> dict` - ORC gate: row sums within 1e-12 of 1; reference rows within 2e-12 relative.
- **function `harmonic_basis`** [L235-240]: `def harmonic_basis(angle: np.ndarray, k_max: int) -> np.ndarray`
- **function `_since_last`** [L244-248]: `def _since_last(mask: np.ndarray, cap: int = 32) -> np.ndarray` - Steps from the last True along axis 1 (0 at the final position); cap if none.
- **function `_onehot`** [L251-254]: `def _onehot(x: np.ndarray, v: int = 36) -> np.ndarray`
- **function `_seam_recency`** [L257-263]: `def _seam_recency(canon32: np.ndarray) -> np.ndarray`
- **function `tier1_phase_free`** [L266-274]: `def tier1_phase_free(canon32: np.ndarray) -> dict`
- **function `confound_tier1`** [L277-288]: `def confound_tier1(canon32, a, a0, a_perp, sigma_a, mu_hat) -> dict`
- **function `_seam_matrix`** [L292-293]: `def _seam_matrix(T: np.ndarray) -> np.ndarray`
- **function `tier2_functionals`** [L296-321]: `def tier2_functionals(T, E, pi, canon32) -> dict` - Augmented forward filter: joint expectations of the seam-crossing count and of the age

