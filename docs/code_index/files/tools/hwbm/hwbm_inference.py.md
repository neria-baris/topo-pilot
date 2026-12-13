# `tools/hwbm/hwbm_inference.py`

- Source: [tools/hwbm/hwbm_inference.py](../../../../../tools/hwbm/hwbm_inference.py)
- Kind: python
- Lines: 313

## Module docstring

> HWBM inference: paired bootstrap, simultaneous bounds, the P1 ladder and sealing
> (API_CONTRACT.md section 12; design D section 7).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 17, via same directory)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](hwbm_estimands.py.md) (line 20, via same directory)
- `import k4b_stats` -> [tools/k4b/k4b_stats.py](../k4b/k4b_stats.py.md) (line 21, via unique basename)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 23, via unique basename)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 235, via same directory) (inside a function)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 254, via same directory) (inside a function)
- `import hwbm_probes` -> [tools/hwbm/hwbm_probes.py](hwbm_probes.py.md) (line 255, via same directory) (inside a function)
- `import hwbm_carrier` -> [tools/hwbm/hwbm_carrier.py](hwbm_carrier.py.md) (line 267, via same directory) (inside a function)
- `import hwbm_numbound` -> [tools/hwbm/hwbm_numbound.py](hwbm_numbound.py.md) (line 268, via same directory) (inside a function)
- `import hwbm_numties` -> [tools/hwbm/hwbm_numties.py](hwbm_numties.py.md) (line 269, via same directory) (inside a function)
- `import hwbm_probes` -> [tools/hwbm/hwbm_probes.py](hwbm_probes.py.md) (line 270, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 22)

### Standard library

- `__future__` (lines 8)
- `collections` (lines 14)
- `hashlib` (lines 10)
- `json` (lines 11)
- `math` (lines 12)
- `pathlib` (lines 15)
- `warnings` (lines 13)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_b_sealing.py](../../tests/hwbm/test_b_sealing.py.md) (line 16, import)
- [tools/hwbm/hwbm_estage.py](hwbm_estage.py.md) (line 15, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 23, import)
- [tools/hwbm/hwbm_kcr.py](hwbm_kcr.py.md) (line 13, import)
- [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 19, import)
- [tools/hwbm/hwbm_numbound.py](hwbm_numbound.py.md) (line 310, import)
- [tools/hwbm/hwbm_real.py](hwbm_real.py.md) (line 26, import)
- [tools/hwbm/hwbm_reportonly.py](hwbm_reportonly.py.md) (line 16, import)
- [tools/hwbm/hwbm_stage_o.py](hwbm_stage_o.py.md) (line 15, import)

## Top-level constants

- `HWBM_SEALED_KEYS`
- `NUM_CERT_FILE`
- `OPENED_FILE`
- `SEALED_FILE`
- `Z80`

## Classes and functions

- **function `index_stream`** [L32-34]: `def index_stream(n: int, draws: int, rng: np.random.Generator) -> Iterator[np.ndarray]`
- **function `bootstrap_theta`** [L37-40]: `def bootstrap_theta(stat_fn: Callable[[np.ndarray], np.ndarray], n: int, draws: int, rng: np.random.Generator) -> np.ndarray`
- **function `_q`** [L43-44]: `def _q(x: np.ndarray, level: float) -> float`
- **function `simultaneous_bounds`** [L47-61]: `def simultaneous_bounds(theta_hat: np.ndarray, boot: np.ndarray, eps: np.ndarray, *, alpha: float) -> dict` - theta_hat_j +- (c_alpha se_j + eps_j); c_alpha = (1-alpha) quantile (inverted_cdf) of
- **function `centred_val_report`** [L64-75]: `def centred_val_report(boot_val: np.ndarray, theta_hat_val: np.ndarray) -> dict` - Sealed-aware (D 7.3): se_V and the centred 95% max-statistic quantile only; the estimate
- **function `_se_n`** [L78-79]: `def _se_n(se_V, N)`
- **function `projected_halfwidth`** [L82-83]: `def projected_halfwidth(se_V, c_alpha_V, eps, N) -> np.ndarray`
- **function `projected_power`** [L86-92]: `def projected_power(delta, eps, se_V, c_alpha_V, N) -> np.ndarray` - Phi((delta - eps)/se(N) - c_alpha_V); 0 if delta <= eps; 1 for se_V < 1e-12.
- **function `delta_for`** [L95-99]: `def delta_for(name: str) -> float` - The D 7.3 delta of a statistic (increments 2M, dE M, others by name).
- **function `rung_rule`** [L102-125]: `def rung_rule(families: dict, se_V: dict, c_alpha_V: float, eps: dict, delta: dict, M_margin: float, excluded=()) -> dict` - N_f = smallest rung at which every statistic of the family has power >= 0.80 and
- **function `check_unsealed_hwbm`** [L129-139]: `def check_unsealed_hwbm(report) -> None` - Refuse any sealed key (k4b's and HWBM's) anywhere in an unsealed report.
- **function `_num`** [L142-145]: `def _num(x)`
- **function `write_sealed_hwbm`** [L148-158]: `def write_sealed_hwbm(out: Path, payload: dict) -> str` - Exclusive create of SEALED_VALIDATION.json (a second call raises FileExistsError).
- **function `open_sealed`** [L161-170]: `def open_sealed(out: Path, endpoint_done: bool) -> dict` - Write SEALED_OPENED.json (exclusive) only after the endpoint result exists.
- **function `load_num_cert`** [L174-179]: `def load_num_cert(path: Path) -> dict` - The NUM-CERT table {"eps": {stat: bound}} written by J-B1; values are never invented.
- **class `NoBound(C1GateFailure)`** [L182-184] - One statistic has no certified (finite) bound: its family only is INCONCLUSIVE/NUMERICAL
- **function `load_p1`** [L187-199]: `def load_p1(store: Path, suffix: str = '') -> dict` - E1's p1.json of the attempt <store>/stages/E1[_<suffix>]/, its sha256 checked against that
- **function `load_certified`** [L202-217]: `def load_certified(store: Path, suffix: str = '') -> dict` - The J-B1 table <store>/stages/JB1[_<suffix>]/num_cert.json (the stage directory of the JB1
- **function `eps_for`** [L220-229]: `def eps_for(stat_name: str, ctx: dict) -> float` - Certified bound of a statistic; ctx = {"table": the loaded table} (see load_certified).
- **function `oracle_rowset`** [L233-244]: `def oracle_rowset(p: dict, canon: np.ndarray) -> dict` - Oracle rows of one stage-O role plus the model-free Tier-1 groups (C*) and eta.
- **function `_o_targets`** [L247-250]: `def _o_targets(r: dict) -> dict`
- **function `_o_sets`** [L253-260]: `def _o_sets(r: dict) -> dict`
- **function `oracle_stage_rows`** [L263-313]: `def oracle_stage_rows(fit: dict, feas: dict, ref: dict, mask: np.ndarray) -> tuple` - Per-row arrays of the stage-O statistics (maps fitted on oracle-fit, scored on oracle-feas):

