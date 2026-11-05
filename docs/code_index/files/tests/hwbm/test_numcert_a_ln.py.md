# `tests/hwbm/test_numcert_a_ln.py`

- Source: [tests/hwbm/test_numcert_a_ln.py](../../../../../tests/hwbm/test_numcert_a_ln.py)
- Kind: python
- Lines: 121

## Module docstring

> Job 0297 (verifier A): NUM-CERT against 60-digit references, eps_used = max(table, run)
> (LayerNorm closed form). Reference helpers: numcert_ref_a.py; bounds: hwbm_numbound.

## Imports

### Internal (repo files)

- `from numcert_common_a import LOG, bounded, check, xf` -> [tests/hwbm/numcert_common_a.py](numcert_common_a.py.md) (line 15, via same directory)
- `from numcert_ref_a import *` -> [tests/hwbm/numcert_ref_a.py](numcert_ref_a.py.md) (line 16, via same directory)
- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 17, via same directory)

### External (third-party)

- `mpmath` (lines 10)
- `numpy` (lines 11)
- `pytest` (lines 12)

### Standard library

- `__future__` (lines 5)
- `pathlib` (lines 8)
- `sys` (lines 7)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 14: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- none

## Classes and functions

- **function `eps_min`** [L21-22]: `def eps_min(numcert_table)` decorators: @pytest.fixture(scope='module')
- **function `table`** [L26-27]: `def table(numcert_table)` decorators: @pytest.fixture(scope='module')
- **function `_ln_case`** [L31-39]: `def _ln_case(kind, rng, d=128)`
- **test `test_ln_out_and_logits`** [L44-66]: `def test_ln_out_and_logits(kind, eps)` decorators: @pytest.mark.parametrize('kind', ['plain', 'offset', 'near_const', 'huge_offset', 'offset_1e6']) @pytest.mark.parametrize('eps', [1e-05, 1e-12]) - ln_out, sigma and closed_form_logits against ln_bound / logits_bound (a-posteriori).
- **test `test_softmax_extreme`** [L69-74]: `def test_softmax_extreme(eps_min)`
- **test `test_ln_mediated_and_head_and_direct`** [L77-120]: `def test_ln_mediated_and_head_and_direct(eps_min)`

