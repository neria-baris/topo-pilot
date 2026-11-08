# `tests/hwbm/test_j_prelaunch.py`

- Source: [tests/hwbm/test_j_prelaunch.py](../../../../../tests/hwbm/test_j_prelaunch.py)
- Kind: python
- Lines: 372

## Module docstring

> Job 0292 tests: the pre-launch findings F-1, F-3 to F-8, F-10, F-11 (job 0291 review).
> Temp repo, temp stores only; no real stage.

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 15, via same directory)

### External (third-party)

- `numpy` (lines 11)
- `pytest` (lines 12)

### Standard library

- `__future__` (lines 4)
- `hashlib` (lines 6)
- `json` (lines 7)
- `pathlib` (lines 9)
- `shutil` (lines 148)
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

- [tests/hwbm/test_w_endpoint_record.py](test_w_endpoint_record.py.md) (line 18, import)

## Top-level constants

- none

## Classes and functions

- **function `_ctx`** [L20-24]: `def _ctx(store, stage, suffix='', n=None, release=None)`
- **test `test_rewrite_argv_leaves_the_child_command_untouched`** [L28-39]: `def test_rewrite_argv_leaves_the_child_command_untouched()`
- **test `test_rewrite_argv_without_separator_still_drops_and_appends`** [L42-45]: `def test_rewrite_argv_without_separator_still_drops_and_appends()`
- **test `test_prepare_store_creates_ledger_and_lock_idempotently`** [L48-62]: `def test_prepare_store_creates_ledger_and_lock_idempotently(tmp_path)`
- **test `test_prepare_store_never_overwrites_another_sessions_lock`** [L65-76]: `def test_prepare_store_never_overwrites_another_sessions_lock(tmp_path)`
- **test `test_prepared_store_passes_the_inherited_ledger_and_lock_checks`** [L79-86]: `def test_prepared_store_passes_the_inherited_ledger_and_lock_checks(tmp_path)`
- **test `test_child_env_creates_the_temp_folder`** [L89-95]: `def test_child_env_creates_the_temp_folder(tmp_path)`
- **test `test_suite_basetemp_is_outside_the_root_with_a_test_hwbm_component`** [L99-112]: `def test_suite_basetemp_is_outside_the_root_with_a_test_hwbm_component(tmp_path, monkeypatch)`
- **function `jb1_store`** [L117-122]: `def jb1_store(tmp_path_factory)` decorators: @pytest.fixture(scope='module')
- **test `test_jb1_writes_the_certified_table_into_the_store_only`** [L125-137]: `def test_jb1_writes_the_certified_table_into_the_store_only(jb1_store)`
- **test `test_load_certified_checks_the_sha_against_the_jb1_record`** [L140-157]: `def test_load_certified_checks_the_sha_against_the_jb1_record(jb1_store, tmp_path)`
- **test `test_stage_o_asks_for_bare_statistic_names`** [L160-168]: `def test_stage_o_asks_for_bare_statistic_names(tmp_path)`
- **function `_fake_inventory`** [L172-181]: `def _fake_inventory(monkeypatch, root, extra_violation=True)`
- **function `_own_store`** [L184-194]: `def _own_store(root)`
- **test `test_hwbm_store_is_the_own_store_in_the_registry_inventory`** [L197-207]: `def test_hwbm_store_is_the_own_store_in_the_registry_inventory(tmp_path, monkeypatch)`
- **test `test_hwbm_store_unclassified_array_fails_closed`** [L210-225]: `def test_hwbm_store_unclassified_array_fails_closed(tmp_path, monkeypatch)`
- **test `test_other_stores_violations_are_kept`** [L228-242]: `def test_other_stores_violations_are_kept(tmp_path, monkeypatch)`
- **test `test_registry_status_other_than_pass_fails_the_stage`** [L249-260]: `def test_registry_status_other_than_pass_fails_the_stage(tmp_path, stage, version, status)` decorators: @pytest.mark.parametrize('stage,version', [('ID_REG1', 'K-REG1'), ('REL', 'K-REG2')]) @pytest.mark.parametrize('status', ['INCONCLUSIVE/REGISTRY_INCOMPLETE', 'FAIL_TECHNICAL/LINEAGE', None])
- **test `test_registry_pass_completes_the_stage`** [L264-270]: `def test_registry_pass_completes_the_stage(tmp_path, stage)` decorators: @pytest.mark.parametrize('stage', ['ID_REG1', 'REL'])
- **function `_two_world_env`** [L274-278]: `def _two_world_env(gates)`
- **function `_fail_for`** [L281-289]: `def _fail_for(tag_bad, status)`
- **test `test_id_reg1_h1_failure_drops_only_that_world`** [L292-304]: `def test_id_reg1_h1_failure_drops_only_that_world(tmp_path)`
- **test `test_e1_world_scope_failure_continues_with_the_other_worlds`** [L307-323]: `def test_e1_world_scope_failure_continues_with_the_other_worlds(tmp_path)`
- **test `test_e1_fails_only_when_no_world_is_left`** [L326-339]: `def test_e1_fails_only_when_no_world_is_left(tmp_path)`
- **test `test_e1_all_scope_gate_failure_still_stops_the_stage`** [L342-349]: `def test_e1_all_scope_gate_failure_still_stops_the_stage(tmp_path)`
- **test `test_e2_world_scope_failure_continues_with_the_other_worlds`** [L352-372]: `def test_e2_world_scope_failure_continues_with_the_other_worlds(tmp_path)`

