# `tests/hwbm/test_numcert_b_ridge_ln.py`

- Source: [tests/hwbm/test_numcert_b_ridge_ln.py](../../../../../tests/hwbm/test_numcert_b_ridge_ln.py)
- Kind: python
- Lines: 142

## Module docstring

> Jobs 0295/0298, verifier B (3/3): ridge and the LayerNorm closed form against 60-digit refs,
> each compared with its own a-posteriori bound (hwbm_numbound; ruling R-0294-1 point 4). Every
> former xfail of job 0295 is one of these cases.

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](../../tools/hwbm/hwbm_config.py.md) (line 7, via paired directory)
- `import hwbm_ln` -> [tools/hwbm/hwbm_ln.py](../../tools/hwbm/hwbm_ln.py.md) (line 8, via paired directory)
- `import hwbm_numbound` -> [tools/hwbm/hwbm_numbound.py](../../tools/hwbm/hwbm_numbound.py.md) (line 9, via paired directory)
- `import hwbm_probes` -> [tools/hwbm/hwbm_probes.py](../../tools/hwbm/hwbm_probes.py.md) (line 10, via paired directory)
- `from numcert_common_b import mpf, own, tmin` -> [tests/hwbm/numcert_common_b.py](numcert_common_b.py.md) (line 14, via same directory)

### External (third-party)

- `mpmath` (lines 11)
- `numpy` (lines 12)
- `pytest` (lines 13)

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

- none

## Top-level constants

- `INTERV`

## Classes and functions

- **function `_mp_ridge`** [L20-41]: `def _mp_ridge(X, Y, lam, mean, scale)`
- **test `test_ridge_fit_and_predict`** [L45-65]: `def test_ridge_fit_and_predict(case, numcert_table)` decorators: @pytest.mark.parametrize('case', ['well', 'collinear', 'scaled'])
- **function `_mp_ln`** [L69-74]: `def _mp_ln(a, gamma, beta, e)`
- **test `test_ln_out_sigma_and_logits`** [L79-96]: `def test_ln_out_sigma_and_logits(spread, offset)` decorators: @pytest.mark.parametrize('spread,offset', [(1.0, 5.0), (0.0001, 5.0), (1e-07, 5.0), (1.0, 1000.0), (1e-07, 1000000.0)])
- **test `test_ln_mediated_logits_ratio_and_softmax`** [L99-123]: `def test_ln_mediated_logits_ratio_and_softmax()`
- **test `test_direct_ln_patch_delta`** [L126-142]: `def test_direct_ln_patch_delta(numcert_table)`

