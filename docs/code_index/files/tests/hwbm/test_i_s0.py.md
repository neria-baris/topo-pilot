# `tests/hwbm/test_i_s0.py`

- Source: [tests/hwbm/test_i_s0.py](../../../../../tests/hwbm/test_i_s0.py)
- Kind: python
- Lines: 282

## Module docstring

> Job 0286 tests: gate S0 (every failure branch), its wiring as the first gate of a real stage,
> and the reuse table derived from the imports. Temp repo and temp store only.

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 15, via same directory)
- `from test_h_freeze import REUSE, _git, _sha, world` -> [tests/hwbm/test_h_freeze.py](test_h_freeze.py.md) (line 16, via same directory)
- `from test_e_gates import _g0_release` -> [tests/hwbm/test_e_gates.py](test_e_gates.py.md) (line 203, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 22)
- `pytest` (lines 12)
- `torch` (lines 23)

### Standard library

- `__future__` (lines 4)
- `ast` (lines 6)
- `hashlib` (lines 7)
- `json` (lines 8)
- `pathlib` (lines 10)
- `sys` (lines 9, 20)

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

- `STUB_CERT`

## Classes and functions

- **function `_live`** [L19-28]: `def _live(**over)`
- **function `_registered_globals`** [L32-34]: `def _registered_globals(monkeypatch)` decorators: @pytest.fixture(autouse=True) - The pytest process has no thread env; S0(d) is tested with explicit live globals.
- **function `frozen`** [L38-45]: `def frozen(world, tmp_path)` decorators: @pytest.fixture
- **test `test_s0_passes_on_a_consistent_freeze`** [L48-51]: `def test_s0_passes_on_a_consistent_freeze(frozen)`
- **test `test_s0_a_protocol_or_request_file_changed`** [L54-63]: `def test_s0_a_protocol_or_request_file_changed(frozen)`
- **test `test_s0_release_protocol_or_freeze_hash_differs`** [L66-71]: `def test_s0_release_protocol_or_freeze_hash_differs(frozen)`
- **test `test_s0_protected_path_changed_or_dirty_tree`** [L74-87]: `def test_s0_protected_path_changed_or_dirty_tree(frozen)`
- **test `test_s0_untracked_file_is_a_dirty_tree`** [L90-94]: `def test_s0_untracked_file_is_a_dirty_tree(frozen)`
- **test `test_s0_reuse_file_changed_or_table_differs_from_imports`** [L97-104]: `def test_s0_reuse_file_changed_or_table_differs_from_imports(frozen)`
- **test `test_s0_missing_freeze_is_invalid`** [L107-111]: `def test_s0_missing_freeze_is_invalid(tmp_path)`
- **test `test_stub_git_skips_only_the_diff_check`** [L114-118]: `def test_stub_git_skips_only_the_diff_check(frozen)`
- **function `_ctx`** [L124-128]: `def _ctx(tmp_path, dry, release)`
- **test `test_run_stage_real_without_a_freeze_fails_first_with_invalid`** [L131-137]: `def test_run_stage_real_without_a_freeze_fails_first_with_invalid(tmp_path)`
- **test `test_run_stage_dry_without_a_freeze_skips_s0`** [L140-144]: `def test_run_stage_dry_without_a_freeze_skips_s0(tmp_path)`
- **test `test_stage_record_names_only_the_enforced_job_cap`** [L147-151]: `def test_stage_record_names_only_the_enforced_job_cap(tmp_path)`
- **test `test_reuse_files_cover_every_direct_outside_import`** [L155-171]: `def test_reuse_files_cover_every_direct_outside_import()`
- **test `test_reuse_files_are_stable_and_hashable`** [L174-181]: `def test_reuse_files_are_stable_and_hashable()`
- **test `test_watchdog_accepts_the_driver_stage_names`** [L185-190]: `def test_watchdog_accepts_the_driver_stage_names()`
- **test `test_stage_keys_early_stages_need_no_registry_and_later_ones_do`** [L193-199]: `def test_stage_keys_early_stages_need_no_registry_and_later_ones_do()`
- **function `_keys`** [L202-205]: `def _keys(tmp_path)`
- **test `test_build_release_is_exclusive_and_checks_the_stage_keys`** [L208-222]: `def test_build_release_is_exclusive_and_checks_the_stage_keys(tmp_path)`
- **test `test_freeze_file_name_is_selectable_for_the_oracle_freeze`** [L225-230]: `def test_freeze_file_name_is_selectable_for_the_oracle_freeze(world)`
- **test `test_s0_d_each_global_mismatch_is_invalid`** [L241-246]: `def test_s0_d_each_global_mismatch_is_invalid(frozen, over)` decorators: @pytest.mark.parametrize('over', [{'torch_num_threads': 4}, {'torch_default_dtype': 'torch.float64'}, {'thread_env': {'OMP_NUM_THREADS': '1', 'MKL_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '8'}}, {'thread_env': {'OMP_NUM_THREADS': None, 'MKL_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'}}, {'python': '3.0.0'}, {'numpy': '0.0.1'}, {'torch': '0.0.1'}])
- **test `test_s0_d_uses_the_real_process_globals_by_default`** [L249-261]: `def test_s0_d_uses_the_real_process_globals_by_default(frozen, monkeypatch)`
- **test `test_freeze_records_registered_globals_and_environment`** [L264-269]: `def test_freeze_records_registered_globals_and_environment(frozen)`
- **test `test_watchdog_scales_e1_e2_by_the_world_count_only`** [L273-282]: `def test_watchdog_scales_e1_e2_by_the_world_count_only()`

