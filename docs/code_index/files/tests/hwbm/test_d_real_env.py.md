# `tests/hwbm/test_d_real_env.py`

- Source: [tests/hwbm/test_d_real_env.py](../../../../../tests/hwbm/test_d_real_env.py)
- Kind: python
- Lines: 356

## Module docstring

> Job 0278 tests: the real-root env wiring and the frozen inventory. No protected payload
> (payload.npz, state.pt) is opened, loaded or hashed: parent-store files are replaced by tmp-path
> fixtures or stubs, and every model, chart and checkpoint load is monkeypatched.

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 16, via same directory)
- `from topo_pilot.contracts import SeedTree` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 124, via package root) (inside a function)

### External (third-party)

- `numpy` (lines 12)
- `pytest` (lines 13)

### Standard library

- `__future__` (lines 5)
- `builtins` (lines 82)
- `hashlib` (lines 7, 323)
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

- line 15: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- `TABLE`

## Classes and functions

- **class `FakeCtx`** [L21-23]
- **method `FakeCtx.__init__`** [L22-23]: `def __init__(self, store, stage='E1', suffix='')`
- **class `FakeLog`** [L26-32]
- **method `FakeLog.__init__`** [L27-28]: `def __init__(self)`
- **method `FakeLog.add`** [L30-32]: `def add(self, gate, status='PASS', outcome=None, world=None, model=None, scope='all', values=None, inputs=None)`
- **function `make`** [L35-37]: `def make(tmp_path, stage='E1')`
- **test `test_inventory_table_shape_and_expected_names`** [L41-51]: `def test_inventory_table_shape_and_expected_names()`
- **test `test_inventory_table_is_accepted_for_its_own_listing_and_rejects_an_unknown_folder`** [L54-70]: `def test_inventory_table_is_accepted_for_its_own_listing_and_rejects_an_unknown_folder(tmp_path)`
- **test `test_inventory_table_names_no_payload_or_summary_path`** [L73-76]: `def test_inventory_table_names_no_payload_or_summary_path()`
- **test `test_real_env_has_every_key_the_dry_env_has_and_reads_nothing`** [L80-96]: `def test_real_env_has_every_key_the_dry_env_has_and_reads_nothing(tmp_path, monkeypatch)`
- **test `test_dry_real_env_entry_point_returns_the_real_env`** [L99-101]: `def test_dry_real_env_entry_point_returns_the_real_env(tmp_path)`
- **test `test_world_models_are_the_nine_registered_seeds`** [L104-108]: `def test_world_models_are_the_nine_registered_seeds(tmp_path)`
- **test `test_policy_gates_logit_kinds_by_stage`** [L112-118]: `def test_policy_gates_logit_kinds_by_stage()`
- **test `test_checkpoint_expectation_uses_hwsg_scope_world_key_and_parent_checksum`** [L122-133]: `def test_checkpoint_expectation_uses_hwsg_scope_world_key_and_parent_checksum()`
- **function `_parent_world`** [L136-150]: `def _parent_world(tmp_path, tag='lo', bound=True)`
- **test `test_check_checkpoints_binds_train_records_then_meta`** [L153-161]: `def test_check_checkpoints_binds_train_records_then_meta(tmp_path, monkeypatch)`
- **test `test_w_star_is_the_hwsc_store_with_its_own_scope_key_and_masters`** [L164-176]: `def test_w_star_is_the_hwsc_store_with_its_own_scope_key_and_masters(tmp_path, monkeypatch)`
- **test `test_check_checkpoints_refuses_unbound_record_and_meta_mismatch`** [L179-189]: `def test_check_checkpoints_refuses_unbound_record_and_meta_mismatch(tmp_path, monkeypatch)`
- **function `_planted`** [L193-201]: `def _planted(env, monkeypatch)`
- **test `test_proc_sample_and_ids_use_the_registered_role_stream`** [L204-216]: `def test_proc_sample_and_ids_use_the_registered_role_stream(tmp_path, monkeypatch)`
- **test `test_model_rows_uses_resid_post_3_and_the_production_chart_extension`** [L219-246]: `def test_model_rows_uses_resid_post_3_and_the_production_chart_extension(tmp_path, monkeypatch)`
- **test `test_logits_patch_at_resid_post_3_on_the_stage_role_rows`** [L249-267]: `def test_logits_patch_at_resid_post_3_on_the_stage_role_rows(tmp_path, monkeypatch)`
- **test `test_head_carries_the_readout_basis_and_ln_epsilon`** [L270-276]: `def test_head_carries_the_readout_basis_and_ln_epsilon(tmp_path, monkeypatch)`
- **function `_cf_setup`** [L280-292]: `def _cf_setup(env, monkeypatch, status)`
- **test `test_chart_fidelity_runs_c0_val_gate_on_landmark_rows_one_model`** [L295-301]: `def test_chart_fidelity_runs_c0_val_gate_on_landmark_rows_one_model(tmp_path, monkeypatch)`
- **test `test_chart_fidelity_failure_is_chart_unavailable`** [L304-308]: `def test_chart_fidelity_failure_is_chart_unavailable(tmp_path, monkeypatch)`
- **test `test_o_gates_read_the_stage_o_record_with_integer_harmonic_keys`** [L312-319]: `def test_o_gates_read_the_stage_o_record_with_integer_harmonic_keys(tmp_path)`
- **test `test_eps_for_needs_the_certified_table_and_never_invents_a_bound`** [L322-338]: `def test_eps_for_needs_the_certified_table_and_never_invents_a_bound(tmp_path, monkeypatch)`
- **test `test_registry_passes_root_scratch_all_hwsg_worlds_and_reg2_role_tables`** [L341-356]: `def test_registry_passes_root_scratch_all_hwsg_worlds_and_reg2_role_tables(tmp_path, monkeypatch)`

