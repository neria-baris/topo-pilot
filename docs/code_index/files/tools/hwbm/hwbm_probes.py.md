# `tools/hwbm/hwbm_probes.py`

- Source: [tools/hwbm/hwbm_probes.py](../../../../../tools/hwbm/hwbm_probes.py)
- Kind: python
- Lines: 173

## Module docstring

> HWBM probes: contiguous CAL folds, ridge with CV over the registered grid, projections of the
> predictions and the predictor-set assembly (API_CONTRACT.md section 6; design D section 4).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 13, via same directory)
- `from hwbm_oracle import harmonic_basis` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 17, via same directory)
- `from topo_pilot.analysis import x4f_scores` -> [src/topo_pilot/analysis/x4f_scores.py](../../src/topo_pilot/analysis/x4f_scores.py.md) (line 19, via package root)

### External (third-party)

- `numpy` (lines 16)

### Standard library

- `__future__` (lines 9)
- `dataclasses` (lines 11)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_numcert_b_oracle.py](../../tests/hwbm/test_numcert_b_oracle.py.md) (line 14, import)
- [tests/hwbm/test_numcert_b_ridge_ln.py](../../tests/hwbm/test_numcert_b_ridge_ln.py.md) (line 10, import)
- [tools/hwbm/hwbm_estimands.py](hwbm_estimands.py.md) (line 19, import)
- [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 255, import)
- [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 270, import)
- [tools/hwbm/hwbm_kcr.py](hwbm_kcr.py.md) (line 17, import)
- [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 25, import)
- [tools/hwbm/hwbm_reportonly.py](hwbm_reportonly.py.md) (line 17, import)

## Top-level constants

- none

## Classes and functions

- **function `contiguous_folds`** [L22-27]: `def contiguous_folds(n: int, k: int = cfg.N_FOLDS) -> list[tuple[np.ndarray, np.ndarray]]`
- **class `FoldPlan`** [L31-33] decorators: @dataclasses.dataclass(frozen=True)
- **function `make_plan`** [L36-37]: `def make_plan(n: int, *, grid: tuple = cfg.RIDGE_GRID, k: int = cfg.N_FOLDS) -> FoldPlan`
- **class `RidgeMap`** [L41-46] decorators: @dataclasses.dataclass(frozen=True)
- **function `_std`** [L49-50]: `def _std(X: np.ndarray, std: tuple) -> np.ndarray`
- **function `fit_ridge`** [L53-61]: `def fit_ridge(X: np.ndarray, Y: np.ndarray, lam: float, std: tuple) -> RidgeMap`
- **function `predict`** [L64-65]: `def predict(m: RidgeMap, X: np.ndarray) -> np.ndarray`
- **function `select_and_fit`** [L68-87]: `def select_and_fit(X_cal: np.ndarray, Y_cal: np.ndarray, plan: FoldPlan) -> RidgeMap` - lam by the mean held-fold squared error (sum over outputs, mean over rows); ties go to
- **function `project_disk`** [L90-93]: `def project_disk(m: np.ndarray) -> np.ndarray`
- **function `project_simplex`** [L96-103]: `def project_simplex(p: np.ndarray) -> np.ndarray`
- **function `clip_unit`** [L106-107]: `def clip_unit(x: np.ndarray) -> np.ndarray`
- **function `_poly3`** [L110-113]: `def _poly3(mu1: np.ndarray) -> np.ndarray`
- **function `predictor_sets`** [L116-169]: `def predictor_sets(cx: dict) -> tuple[dict, dict]` - Pure column assembly. cx keys: c [n,2], r [n], a_perp, n_coord, tier1 {1..8}, tier2
- **function `rff_features`** [L172-173]: `def rff_features(X_std: np.ndarray, omega: np.ndarray, b: np.ndarray) -> np.ndarray`

