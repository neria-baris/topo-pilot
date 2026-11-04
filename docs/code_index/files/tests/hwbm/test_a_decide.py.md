# `tests/hwbm/test_a_decide.py`

- Source: [tests/hwbm/test_a_decide.py](../../../../../tests/hwbm/test_a_decide.py)
- Kind: python
- Lines: 177

## Module docstring

> Author A (job 0271): decisions and outcome classifications (D13), per the contract section 13.

## Imports

### Internal (repo files)

- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 10, via same directory)

### External (third-party)

- `pytest` (lines 5)

### Standard library

- `__future__` (lines 3)
- `copy` (lines 117)
- `pathlib` (lines 7)
- `sys` (lines 6)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 9: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- `GATES`
- `M`
- `OG`

## Classes and functions

- **function `iv`** [L15-16]: `def iv(est, lo, up)`
- **function `flag`** [L19-23]: `def flag(res, name)` - Flag may sit at top level or under res['flags'].
- **test `test_form_preference`** [L26-34]: `def test_form_preference()`
- **test `test_apply_precedence`** [L37-45]: `def test_apply_precedence()`
- **test `test_failure_scope`** [L48-53]: `def test_failure_scope()`
- **function `_stats`** [L56-63]: `def _stats(**kw)`
- **test `test_classify_moment_compatible`** [L72-76]: `def test_classify_moment_compatible()`
- **test `test_classify_angle_only_within_margin`** [L79-84]: `def test_classify_angle_only_within_margin()`
- **test `test_classify_confound_group`** [L87-92]: `def test_classify_confound_group()`
- **test `test_classify_positive_below_margin_is_not_positive_class`** [L95-100]: `def test_classify_positive_below_margin_is_not_positive_class()`
- **test `test_classify_precedence_suppresses_scientific_vector`** [L103-112]: `def test_classify_precedence_suppresses_scientific_vector()`
- **test `test_classify_deterministic_no_mutation`** [L115-123]: `def test_classify_deterministic_no_mutation()`
- **test `test_world_claim`** [L126-135]: `def test_world_claim()`
- **test `test_cross_world`** [L138-149]: `def test_cross_world()`
- **test `test_causal_sentence`** [L152-164]: `def test_causal_sentence()`
- **test `test_oracle_gates`** [L167-177]: `def test_oracle_gates()`

