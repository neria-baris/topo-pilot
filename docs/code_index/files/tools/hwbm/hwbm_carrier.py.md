# `tools/hwbm/hwbm_carrier.py`

- Source: [tools/hwbm/hwbm_carrier.py](../../../../../tools/hwbm/hwbm_carrier.py)
- Kind: python
- Lines: 189

## Module docstring

> HWBM carrier: the two-dimensional chart-phase carrier, its coordinates, the moment maps D and
> D_eta, the secondary C2 code and the chart agreement (API_CONTRACT.md section 5;
> design D section 4).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 13, via same directory)
- `import c1_fit` -> [tools/c1prime/c1_fit.py](../c1prime/c1_fit.py.md) (line 16, via unique basename)
- `import c2_code` -> [tools/c2_readout/c2_code.py](../c2_readout/c2_code.py.md) (line 17, via unique basename)
- `import c2_model` -> [tools/c2_readout/c2_model.py](../c2_readout/c2_model.py.md) (line 18, via unique basename)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 20, via unique basename)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 176, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 19)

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

- [tools/hwbm/hwbm_estage.py](hwbm_estage.py.md) (line 12, import)
- [tools/hwbm/hwbm_gates.py](hwbm_gates.py.md) (line 246, import)
- [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 267, import)
- [tools/hwbm/hwbm_kcr.py](hwbm_kcr.py.md) (line 11, import)
- [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 16, import)

## Top-level constants

- `UNAV`
- `UNID`

## Classes and functions

- **class `Carrier`** [L27-35] decorators: @dataclasses.dataclass(frozen=True)
- **function `_design`** [L38-43]: `def _design(phi: np.ndarray) -> np.ndarray`
- **function `fit_carrier`** [L46-63]: `def fit_carrier(a: np.ndarray, phi: np.ndarray, supported: np.ndarray) -> Carrier`
- **function `carrier_coords`** [L66-77]: `def carrier_coords(carrier: Carrier, a: np.ndarray) -> dict`
- **function `_map`** [L80-86]: `def _map(c_cal: np.ndarray, y: np.ndarray) -> np.ndarray`
- **function `fit_D`** [L89-91]: `def fit_D(c_cal: np.ndarray, mu1_cal: np.ndarray) -> np.ndarray`
- **function `fit_D_eta`** [L94-95]: `def fit_D_eta(c_cal: np.ndarray, eta_cal: np.ndarray) -> np.ndarray`
- **function `moment_estimate`** [L98-103]: `def moment_estimate(D: np.ndarray, c: np.ndarray, zmed_cal: float)`
- **class `SecondaryCode`** [L108-114] decorators: @dataclasses.dataclass(frozen=True)
- **function `fit_secondary_code`** [L117-132]: `def fit_secondary_code(u_cal, w32_cal, nuis_cal, phi_cal, basis: dict) -> SecondaryCode` - The C2 recipe (FWL of the readout coordinates on [w32, nuisance, harmonics 1-3 of phi],
- **function `secondary_coords`** [L135-139]: `def secondary_coords(code: SecondaryCode, u, w32, nuis=None) -> dict`
- **function `_wrap`** [L143-144]: `def _wrap(x: np.ndarray) -> np.ndarray`
- **function `fit_gauge`** [L147-157]: `def fit_gauge(c_cal: np.ndarray, phi_cal: np.ndarray, supported: np.ndarray) -> dict` - Orthogonal gauge g(psi) = sign * psi + offset maximising the CFID statistic on CAL.
- **function `chart_agreement`** [L160-168]: `def chart_agreement(c: np.ndarray, phi_val: np.ndarray, supported: np.ndarray, gauge: dict) -> float` - CFID statistic (ruling OQ-3, job 0265): A = mean over supported VAL rows of
- **function `model_rowset`** [L172-189]: `def model_rowset(orc_rows: dict, tier2: dict, canon32, md: dict, carrier: Carrier, sigma_a: np.ndarray) -> dict` - The arrays one (model, role) contributes to the estimands: carrier coordinates, Tier-1

