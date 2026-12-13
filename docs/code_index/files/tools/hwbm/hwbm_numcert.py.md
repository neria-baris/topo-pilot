# `tools/hwbm/hwbm_numcert.py`

- Source: [tools/hwbm/hwbm_numcert.py](../../../../../tools/hwbm/hwbm_numcert.py)
- Kind: python
- Lines: 115

## Module docstring

> HWBM NUM-CERT (design D section 8 gate table, section 14): the numerical error bound epsilon_j of
> every statistic, computed by J-B1 on deterministic synthetic references and written to the store.

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 18, via same directory)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](hwbm_estimands.py.md) (line 21, via same directory)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 22, via same directory)
- `import hwbm_known` -> [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 23, via same directory)
- `import hwbm_placebo` -> [tools/hwbm/hwbm_placebo.py](hwbm_placebo.py.md) (line 24, via same directory)
- `import hwbm_stage_o` -> [tools/hwbm/hwbm_stage_o.py](hwbm_stage_o.py.md) (line 25, via same directory)
- `import hwbm_support` -> [tools/hwbm/hwbm_support.py](hwbm_support.py.md) (line 26, via same directory)
- `import hwbm_dry` -> [tools/hwbm/hwbm_dry.py](hwbm_dry.py.md) (line 90, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 27)

### Standard library

- `__future__` (lines 16)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 85, import)

## Top-level constants

- `EPS_FLOOR`
- `N_ROWS`
- `RHO`
- `SAFETY`
- `SCENARIOS`
- `SCHEMA`
- `SEEDS`

## Classes and functions

- **class `_NullLog`** [L38-40]
- **method `_NullLog.add`** [L39-40]: `def add(self, *a, **k)`
- **function `_renorm`** [L43-45]: `def _renorm(m, rho, rng)`
- **function `_perturbed`** [L48-60]: `def _perturbed(env, seed)` - env with the oracle kernel (T, E) and the model activations perturbed by RHO.
- **function `_theta_model`** [L63-76]: `def _theta_model(env, model_sets, k)` - The E2 statistic computation of one model on the env (test = n_test fresh rows).
- **function `_theta_oracle`** [L79-85]: `def _theta_oracle(env)`
- **function `compute`** [L88-115]: `def compute(model_sets) -> dict` - The NUM-CERT table (JSON-able). `model_sets` is hwbm_jobs._model_sets.

