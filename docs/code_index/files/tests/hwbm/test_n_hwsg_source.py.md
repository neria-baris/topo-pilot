# `tests/hwbm/test_n_hwsg_source.py`

- Source: [tests/hwbm/test_n_hwsg_source.py](../../../../../tests/hwbm/test_n_hwsg_source.py)
- Kind: python
- Lines: 135

## Module docstring

> Job 0309 F-1: the hwsg-store registry source on a planted store (no real data).

## Imports

### Internal (repo files)

- `from test_a_common import hb` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 11, via same directory)

### External (third-party)

- `numpy` (lines 8)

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

- line 10: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- `W`

## Classes and functions

- **function `_put`** [L16-23]: `def _put(store, rel, **arrs)`
- **function `_hist`** [L26-28]: `def _hist(n=3, off=0)`
- **function `_store`** [L31-60]: `def _store(tmp_path, monkeypatch)`
- **test `test_digests_covered_and_families_classified`** [L63-75]: `def test_digests_covered_and_families_classified(tmp_path, monkeypatch)`
- **test `test_unassigned_array_fails_closed`** [L78-85]: `def test_unassigned_array_fails_closed(tmp_path, monkeypatch)`
- **test `test_unreadable_or_missing_files_fail_closed`** [L88-100]: `def test_unreadable_or_missing_files_fail_closed(tmp_path, monkeypatch)`
- **test `test_hwbm_sources_uses_the_new_source_and_certificate_helpers_hold`** [L103-119]: `def test_hwbm_sources_uses_the_new_source_and_certificate_helpers_hold(tmp_path, monkeypatch)`
- **test `test_kg4_arrays_and_foreign_world_observation_sets_fail_closed`** [L122-128]: `def test_kg4_arrays_and_foreign_world_observation_sets_fail_closed(tmp_path, monkeypatch)`
- **test `test_a_hist_file_without_seq_ids_goes_to_other`** [L131-135]: `def test_a_hist_file_without_seq_ids_goes_to_other(tmp_path, monkeypatch)`

