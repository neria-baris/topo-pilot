# `tools/hwbm/hwbm_reportonly.py`

- Source: [tools/hwbm/hwbm_reportonly.py](../../../../../tools/hwbm/hwbm_reportonly.py)
- Kind: python
- Lines: 109

## Module docstring

> HWBM report-only statistics per model at the endpoint (design amendment 1 A1; design D 6).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 12, via same directory)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](hwbm_estimands.py.md) (line 15, via same directory)
- `import hwbm_inference` -> [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 16, via same directory)
- `import hwbm_probes` -> [tools/hwbm/hwbm_probes.py](hwbm_probes.py.md) (line 17, via same directory)

### External (third-party)

- `numpy` (lines 18)

### Standard library

- `__future__` (lines 10)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 26, import)

## Top-level constants

- `COMPLEMENT_COL`
- `LABEL`
- `NAMES`

## Classes and functions

- **function `_group6`** [L25-29]: `def _group6(cx: dict, how: str) -> dict` - cx with group 6 removed ("none") or reduced to the complement-norm column ("comp").
- **function `_increment`** [L32-42]: `def _increment(cx_cal, cx_tst, kap_cal, kap_tst, plan, V, how) -> np.ndarray` - Per-row G_{R|C} increment (same plan, select_and_fit, row_loss, increment, clip as G_RC)
- **function `build`** [L45-59]: `def build(cx_cal: dict, cx_tst: dict, tc: dict, tt: dict, plan, V: dict) -> dict` - Per-row arrays of the three statistics (NaN rows when V[kappa] is below V_MIN).
- **function `theta`** [L62-68]: `def theta(rows: dict, idx) -> np.ndarray` - The three statistics on all rows (idx None) or a bootstrap draw.
- **function `finish`** [L71-81]: `def finish(rows: dict, boot: np.ndarray) -> dict` - {name: {"value", "lower", "upper", "interval"}}; the interval is the marginal analogue of
- **class `Guarded`** [L84-109] - Build/theta/finish that never raise (job 0315 H-3): on any failure the record is
- **method `Guarded.__init__`** [L88-93]: `def __init__(self, *args)`
- **method `Guarded.theta`** [L95-101]: `def theta(self, idx) -> np.ndarray`
- **method `Guarded.finish`** [L103-109]: `def finish(self, boot) -> dict`

