# `tools/hwbm/hwbm_placebo.py`

- Source: [tools/hwbm/hwbm_placebo.py](../../../../../tools/hwbm/hwbm_placebo.py)
- Kind: python
- Lines: 58

## Module docstring

> HWBM placebo planes: rank-two frames orthogonal to the carrier and the matched-length arms
> (API_CONTRACT.md section 7; design D section 6.4, RC-3). The inherited haar_frames is not used.

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 7, via same directory)
- `import c1_fit` -> [tools/c1prime/c1_fit.py](../c1prime/c1_fit.py.md) (line 10, via unique basename)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 12, via unique basename)
- `from topo_pilot.contracts import SeedTree` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 14, via package root)

### External (third-party)

- `numpy` (lines 11)

### Standard library

- `__future__` (lines 5)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_b_patching.py](../../tests/hwbm/test_b_patching.py.md) (line 17, import)
- [tools/hwbm/hwbm_estage.py](hwbm_estage.py.md) (line 21, import)
- [tools/hwbm/hwbm_gates.py](hwbm_gates.py.md) (line 260, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 26, import)
- [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 24, import)
- [tools/hwbm/hwbm_numcert.py](hwbm_numcert.py.md) (line 24, import)
- [tools/hwbm/hwbm_support.py](hwbm_support.py.md) (line 75, import)
- [tools/hwbm/hwbm_support.py](hwbm_support.py.md) (line 113, import)

## Top-level constants

- none

## Classes and functions

- **function `placebo_frames`** [L17-34]: `def placebo_frames(B1: np.ndarray, master: int, world_key: str, model_id: str, count: int = cfg.N_PLACEBO) -> np.ndarray` - Q_p = qr_pos(Pi_perp G_p), G_p standard normal 128 x 2 from
- **function `placebo_arms`** [L37-50]: `def placebo_arms(a: np.ndarray, a0: np.ndarray, B1: np.ndarray, c: np.ndarray, Q: np.ndarray, dose: float) -> dict` - a_pm = a +- dose * ||B1 c|| * v / ||v||, v = Q Q^T (a - a0); fallback v := Q[:, 0] when
- **function `fallback_rate`** [L53-54]: `def fallback_rate(fallback_by_p: np.ndarray) -> float`
- **function `placebo_degenerate`** [L57-58]: `def placebo_degenerate(rate: float) -> bool`

