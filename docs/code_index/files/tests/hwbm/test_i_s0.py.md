# `tests/hwbm/test_i_s0.py`

- Source: [tests/hwbm/test_i_s0.py](../../../../../tests/hwbm/test_i_s0.py)
- Kind: python
- Lines: 209

## Module docstring

> Job 0286 tests: gate S0 (every failure branch), its wiring as the first gate of a real stage,
> and the reuse table derived from the imports. Temp repo and temp store only.

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 15, via same directory)
- `from test_h_freeze import REUSE, _git, _sha, world` -> [tests/hwbm/test_h_freeze.py](test_h_freeze.py.md) (line 16, via same directory)
- `from test_e_gates import _g0_release` -> [tests/hwbm/test_e_gates.py](test_e_gates.py.md) (line 182, via same directory) (inside a function)

### External (third-party)

- `pytest` (lines 12)

### Standard library

- `__future__` (lines 4)
- `ast` (lines 6)
- `hashlib` (lines 7)
- `json` (lines 8)
- `pathlib` (lines 10)
- `sys` (lines 9)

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

- **function `frozen`** [L20-27]: `def frozen(world, tmp_path)` decorators: @pytest.fixture
- **test `test_s0_passes_on_a_consistent_freeze`** [L30-33]: `def test_s0_passes_on_a_consistent_freeze(frozen)`
- **test `test_s0_a_protocol_or_request_file_changed`** [L36-45]: `def test_s0_a_protocol_or_request_file_changed(frozen)`
- **test `test_s0_release_protocol_or_freeze_hash_differs`** [L48-53]: `def test_s0_release_protocol_or_freeze_hash_differs(frozen)`
- **test `test_s0_protected_path_changed_or_dirty_tree`** [L56-69]: `def test_s0_protected_path_changed_or_dirty_tree(frozen)`
- **test `test_s0_untracked_file_is_a_dirty_tree`** [L72-76]: `def test_s0_untracked_file_is_a_dirty_tree(frozen)`
- **test `test_s0_reuse_file_changed_or_table_differs_from_imports`** [L79-86]: `def test_s0_reuse_file_changed_or_table_differs_from_imports(frozen)`
- **test `test_s0_missing_freeze_is_invalid`** [L89-93]: `def test_s0_missing_freeze_is_invalid(tmp_path)`
- **test `test_stub_git_skips_only_the_diff_check`** [L96-100]: `def test_stub_git_skips_only_the_diff_check(frozen)`
- **function `_ctx`** [L103-107]: `def _ctx(tmp_path, dry, release)`
- **test `test_run_stage_real_without_a_freeze_fails_first_with_invalid`** [L110-116]: `def test_run_stage_real_without_a_freeze_fails_first_with_invalid(tmp_path)`
- **test `test_run_stage_dry_without_a_freeze_skips_s0`** [L119-123]: `def test_run_stage_dry_without_a_freeze_skips_s0(tmp_path)`
- **test `test_stage_record_names_only_the_enforced_job_cap`** [L126-130]: `def test_stage_record_names_only_the_enforced_job_cap(tmp_path)`
- **test `test_reuse_files_cover_every_direct_outside_import`** [L134-150]: `def test_reuse_files_cover_every_direct_outside_import()`
- **test `test_reuse_files_are_stable_and_hashable`** [L153-160]: `def test_reuse_files_are_stable_and_hashable()`
- **test `test_watchdog_accepts_the_driver_stage_names`** [L164-169]: `def test_watchdog_accepts_the_driver_stage_names()`
- **test `test_stage_keys_early_stages_need_no_registry_and_later_ones_do`** [L172-178]: `def test_stage_keys_early_stages_need_no_registry_and_later_ones_do()`
- **function `_keys`** [L181-184]: `def _keys(tmp_path)`
- **test `test_build_release_is_exclusive_and_checks_the_stage_keys`** [L187-201]: `def test_build_release_is_exclusive_and_checks_the_stage_keys(tmp_path)`
- **test `test_freeze_file_name_is_selectable_for_the_oracle_freeze`** [L204-209]: `def test_freeze_file_name_is_selectable_for_the_oracle_freeze(world)`

