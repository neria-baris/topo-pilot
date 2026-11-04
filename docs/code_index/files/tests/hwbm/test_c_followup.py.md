# `tests/hwbm/test_c_followup.py`

- Source: [tests/hwbm/test_c_followup.py](../../../../../tests/hwbm/test_c_followup.py)
- Kind: python
- Lines: 234

## Module docstring

> Job 0274 follow-up tests: CFID (ruling OQ-3), the seam functionals against the verified seam map
> (ruling OQ-1), eta non-convergence mapped by its caller (ruling OQ-6) and the G0 stale-lock
> attestation. All registered constants come from hwbm_config.

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 15, via same directory)

### External (third-party)

- `numpy` (lines 11)
- `pytest` (lines 12)

### Standard library

- `__future__` (lines 5)
- `hashlib` (lines 7)
- `pathlib` (lines 9)
- `sys` (lines 8)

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

- **function `_chart`** [L19-21]: `def _chart(phi, ang, noise=0.0, seed=0)`
- **function `_phi`** [L24-25]: `def _phi(n=2000, seed=1)`
- **test `test_cfid_threshold_is_the_registered_080`** [L28-29]: `def test_cfid_threshold_is_the_registered_080()`
- **test `test_cfid_gauge_recovers_rotation_and_reflection`** [L33-45]: `def test_cfid_gauge_recovers_rotation_and_reflection(sign, offset)` decorators: @pytest.mark.parametrize('sign,offset', [(1, 0.0), (1, 0.9), (-1, 0.0), (-1, -2.2)])
- **test `test_cfid_gauge_fitted_on_cal_applied_to_val`** [L48-56]: `def test_cfid_gauge_fitted_on_cal_applied_to_val()`
- **test `test_cfid_fails_below_threshold_and_for_unrelated_chart`** [L59-69]: `def test_cfid_fails_below_threshold_and_for_unrelated_chart()`
- **test `test_cfid_uses_supported_rows_only_and_does_not_mutate`** [L72-82]: `def test_cfid_uses_supported_rows_only_and_does_not_mutate()`
- **test `test_seam_map_label_and_hidden_cell_relation`** [L86-90]: `def test_seam_map_label_and_hidden_cell_relation()`
- **function `_canon_from_labels`** [L93-94]: `def _canon_from_labels(labels)`
- **test `test_tier1_group7_seam_recency_matches_brute_force`** [L97-110]: `def test_tier1_group7_seam_recency_matches_brute_force()`
- **function `_shift_kernel`** [L113-118]: `def _shift_kernel(dx, dy=0)`
- **test `test_tier2_seam_crossings_brute_force_on_deterministic_cylinder`** [L127-146]: `def test_tier2_seam_crossings_brute_force_on_deterministic_cylinder(dx, x0, crossings, age)` decorators: @pytest.mark.parametrize('dx,x0,crossings,age', [(1, 8, 3, 3), (1, 0, 2, 7), (1, 2, 2, 9), (-1, 3, 3, 3)])
- **test `test_tier2_axial_moves_never_cross_the_seam`** [L149-155]: `def test_tier2_axial_moves_never_cross_the_seam()`
- **function `_rowset_inputs`** [L159-172]: `def _rowset_inputs(n=40, seed=3)`
- **test `test_model_rowset_maps_eta_nonconvergence_to_numerical_failure`** [L175-189]: `def test_model_rowset_maps_eta_nonconvergence_to_numerical_failure(monkeypatch)`
- **test `test_oracle_rowset_caller_maps_eta_nonconvergence`** [L192-200]: `def test_oracle_rowset_caller_maps_eta_nonconvergence(monkeypatch)`
- **test `test_stale_lock_attestation_archives_to_logs_and_never_deletes`** [L204-215]: `def test_stale_lock_attestation_archives_to_logs_and_never_deletes(tmp_path)`
- **test `test_stale_lock_attestation_never_overwrites_an_earlier_archive`** [L218-227]: `def test_stale_lock_attestation_never_overwrites_an_earlier_archive(tmp_path)`
- **test `test_stale_lock_attestation_without_a_lock_fails_closed`** [L230-234]: `def test_stale_lock_attestation_without_a_lock_fails_closed(tmp_path)`

