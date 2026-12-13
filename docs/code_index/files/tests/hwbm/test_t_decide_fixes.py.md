# `tests/hwbm/test_t_decide_fixes.py`

- Source: [tests/hwbm/test_t_decide_fixes.py](../../../../../tests/hwbm/test_t_decide_fixes.py)
- Kind: python
- Lines: 51

## Module docstring

> Job 0311 G-2, G-3, G-8: known cases of the classifier under disabled families.

## Imports

### Internal (repo files)

- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 9, via same directory)

### External (third-party)

- none

### Standard library

- `__future__` (lines 3)
- `pathlib` (lines 6)
- `sys` (lines 5)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 8: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- `M`
- `OK`

## Classes and functions

- **function `_stats`** [L15-21]: `def _stats(**over)`
- **function `_cls`** [L24-26]: `def _cls(stats, dis=(), o=OK)`
- **test `test_first_moment_only_needs_both_harmonic_families_live`** [L29-34]: `def test_first_moment_only_needs_both_harmonic_families_live()`
- **test `test_confound_associated_radius_does_not_rest_on_a_disabled_representation_family`** [L37-42]: `def test_confound_associated_radius_does_not_rest_on_a_disabled_representation_family()`
- **test `test_form_after_a_p1_failure_is_form_unresolved_and_o4_failure_keeps_its_label`** [L45-51]: `def test_form_after_a_p1_failure_is_form_unresolved_and_o4_failure_keeps_its_label()`

