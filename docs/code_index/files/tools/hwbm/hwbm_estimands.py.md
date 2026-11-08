# `tools/hwbm/hwbm_estimands.py`

- Source: [tools/hwbm/hwbm_estimands.py](../../../../../tools/hwbm/hwbm_estimands.py)
- Kind: python
- Lines: 205

## Module docstring

> HWBM estimands: per-row losses and the 28-statistic vector Theta (API_CONTRACT.md section 11;
> design D section 6).

## Imports

### Internal (repo files)

- `import hwbm_probes` -> [tools/hwbm/hwbm_probes.py](hwbm_probes.py.md) (line 19, via same directory)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 21, via unique basename)
- `import hwbm_numties` -> [tools/hwbm/hwbm_numties.py](hwbm_numties.py.md) (line 153, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 20)

### Standard library

- `__future__` (lines 13)
- `dataclasses` (lines 15)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_numcert_b.py](../../tests/hwbm/test_numcert_b.py.md) (line 9, import)
- [tests/hwbm/test_numcert_b_oracle.py](../../tests/hwbm/test_numcert_b_oracle.py.md) (line 11, import)
- [tests/hwbm/test_numcert_b_ties.py](../../tests/hwbm/test_numcert_b_ties.py.md) (line 11, import)
- [tools/hwbm/hwbm_decide.py](hwbm_decide.py.md) (line 14, import)
- [tools/hwbm/hwbm_estage.py](hwbm_estage.py.md) (line 13, import)
- [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 20, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 21, import)
- [tools/hwbm/hwbm_kcr.py](hwbm_kcr.py.md) (line 12, import)
- [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 18, import)
- [tools/hwbm/hwbm_numbound.py](hwbm_numbound.py.md) (line 22, import)
- [tools/hwbm/hwbm_numcert.py](hwbm_numcert.py.md) (line 21, import)
- [tools/hwbm/hwbm_reportonly.py](hwbm_reportonly.py.md) (line 15, import)

## Top-level constants

- `ESTIMANDS`
- `FAMILIES`
- `STAT_ORDER`
- `V_MIN`
- `_PROJ`

## Classes and functions

- **class `EstimandSpec`** [L27-34] decorators: @dataclasses.dataclass(frozen=True)
- **function `_inc`** [L37-38]: `def _inc(name, family, target, base, full, bound='lower')`
- **function `_build`** [L41-62]: `def _build() -> dict`
- **function `row_loss`** [L74-78]: `def row_loss(Y: np.ndarray, F: np.ndarray) -> np.ndarray`
- **function `variance_norm`** [L81-85]: `def variance_norm(Y_cal: np.ndarray) -> float`
- **function `increment`** [L88-89]: `def increment(l_base: np.ndarray, l_full: np.ndarray, V: float) -> np.ndarray`
- **function `unidentifiable`** [L92-94]: `def unidentifiable(V: dict) -> set` - Statistic names whose normaliser V[target] < 1e-10 (not computed).
- **function `_complex_to_real`** [L97-99]: `def _complex_to_real(z)`
- **function `_predict`** [L102-112]: `def _predict(frozen: dict, rows: dict, target: str, setname: str) -> np.ndarray`
- **function `row_arrays`** [L115-164]: `def row_arrays(model_frozen: dict, test_rows: dict) -> dict` - Per-row arrays from which every statistic is a function of means. model_frozen:
- **function `_sel`** [L167-169]: `def _sel(x, idx)`
- **function `_ratio`** [L172-174]: `def _ratio(num, den, idx) -> float`
- **function `_stat`** [L177-189]: `def _stat(s: EstimandSpec, rows: dict, V: dict, idx) -> float`
- **function `theta_from_rows`** [L192-205]: `def theta_from_rows(rows: dict, V: dict, idx) -> np.ndarray` - The 28 statistics, in the fixed order of ESTIMANDS, on all rows (idx None) or the rows

