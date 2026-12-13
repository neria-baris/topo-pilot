# `research/order-study/standalone/inference.py`

- Source: [research/order-study/standalone/inference.py](../../../../../../research/order-study/standalone/inference.py)
- Kind: python
- Lines: 265

## Module docstring

> Paired base-history inference for the slow-walk permutation experiment.

## Imports

### Internal (repo files)

- none

### External (third-party)

- `numpy` (lines 6)

### Standard library

- `math` (lines 3)
- `statistics` (lines 4)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/order-study/standalone/experiment.py](experiment.py.md) (line 11, import)
- [research/order-study/standalone/prepare.py](prepare.py.md) (line 11, import)
- [research/order-study/standalone/test_inference.py](test_inference.py.md) (line 9, import)

## Top-level constants

- `BOOTSTRAP_REPS`
- `BOOTSTRAP_SEED`
- `PRIMARY_TAIL`
- `ROWS`
- `_BATCH`
- `_FIELDS`
- `_SECONDARY`
- `_TEMPERATURES`

## Classes and functions

- **function `_validate`** [L24-52]: `def _validate(data)`
- **function `_ratio`** [L55-57]: `def _ratio(numerator, denominator)`
- **function `_number`** [L60-61]: `def _number(value)`
- **function `_ci95`** [L64-67]: `def _ci95(samples)`
- **function `_effect`** [L70-76]: `def _effect(d, e, draws_d, draws_e)`
- **function `_residual`** [L79-97]: `def _residual(e, model_energy, cross, draws_e, draws_model_energy, draws_cross)`
- **function `_bootstrap`** [L100-129]: `def _bootstrap(rows, e, information, retained, reps, seed)`
- **function `analyze`** [L132-159]: `def analyze(data, reps=BOOTSTRAP_REPS, seed=BOOTSTRAP_SEED)` - Estimate test outcomes and percentile intervals from paired history vectors.
- **function `_analyze`** [L162-238]: `def _analyze(data, e, information, reps, seed)`
- **function `pilot`** [L241-265]: `def pilot(data)` - Project precision at fixed N using the separate pilot's base rows.

