# `tests/hwbm/test_b_lineage.py`

- Source: [tests/hwbm/test_b_lineage.py](../../../../../tests/hwbm/test_b_lineage.py)
- Kind: python
- Lines: 283

## Module docstring

> Author B: seeds, lineage, registry adapter, defaults audit (sections 0, 3, 15, 21).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](../../tools/hwbm/hwbm_config.py.md) (line 15, via sys.path edit)
- `import hwbm_registry` -> [tools/hwbm/hwbm_registry.py](../../tools/hwbm/hwbm_registry.py.md) (line 16, via sys.path edit)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../../tools/c1prime/c1_records.py.md) (line 83, via unique basename) (inside a function)
- `from topo_pilot.contracts.ids import SeedTree` -> [src/topo_pilot/contracts/ids.py](../../src/topo_pilot/contracts/ids.py.md) (line 93, via package root) (inside a function)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../../tools/c1prime/c1_records.py.md) (line 147, via unique basename) (inside a function)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../../tools/c1prime/c1_records.py.md) (line 156, via unique basename) (inside a function)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../../tools/c1prime/c1_records.py.md) (line 165, via unique basename) (inside a function)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../../tools/c1prime/c1_records.py.md) (line 238, via unique basename) (inside a function)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../../tools/c1prime/c1_records.py.md) (line 260, via unique basename) (inside a function)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../../tools/c1prime/c1_records.py.md) (line 274, via unique basename) (inside a function)

### External (third-party)

- `numpy` (lines 10)
- `pytest` (lines 11)

### Standard library

- `__future__` (lines 3)
- `importlib` (lines 5)
- `inspect` (lines 6)
- `pathlib` (lines 8)
- `sys` (lines 7)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- `import_module` line 28: `dynamic: name`
- `import_module` line 117: `dynamic: name`

### sys.path additions

- line 13: `str(Path(__file__).resolve().parents[2] / 'tools' / 'hwbm')` -> `tools/hwbm`

## Imported by

- none

## Top-level constants

- `MODULES`
- `SEEDISH`

## Classes and functions

- **function `public_functions`** [L26-31]: `def public_functions()`
- **test `test_masters_registered_values`** [L35-39]: `def test_masters_registered_values()`
- **test `test_seed_for_lookup_and_no_default`** [L42-46]: `def test_seed_for_lookup_and_no_default()`
- **test `test_hwsus_namespace_is_forbidden_and_disjoint`** [L49-55]: `def test_hwsus_namespace_is_forbidden_and_disjoint()`
- **test `test_reservations_and_scopes`** [L58-60]: `def test_reservations_and_scopes()`
- **test `test_world_key_and_out_of_scope_worlds`** [L63-69]: `def test_world_key_and_out_of_scope_worlds()`
- **test `test_model_table_nine_models`** [L72-79]: `def test_model_table_nine_models()`
- **test `test_fail_validates_status_vocabulary`** [L82-89]: `def test_fail_validates_status_vocabulary()`
- **test `test_endpoint_and_placebo_streams_are_distinct_and_reproducible`** [L92-98]: `def test_endpoint_and_placebo_streams_are_distinct_and_reproducible()`
- **test `test_no_default_seed_rng_path_or_mutable_default`** [L102-112]: `def test_no_default_seed_rng_path_or_mutable_default()`
- **test `test_no_module_global_generators_or_seed_constants_in_signatures`** [L115-119]: `def test_no_module_global_generators_or_seed_constants_in_signatures()`
- **test `test_own_draw_paths`** [L123-129]: `def test_own_draw_paths()`
- **test `test_certificate_inv_drops_only_own_draws`** [L132-143]: `def test_certificate_inv_drops_only_own_draws()`
- **test `test_inventory_table_fails_closed_on_unknown_store`** [L146-152]: `def test_inventory_table_fails_closed_on_unknown_store(tmp_path)`
- **test `test_inventory_table_refuses_present_hwsus_paths`** [L155-161]: `def test_inventory_table_refuses_present_hwsus_paths(tmp_path)`
- **test `test_hwbm_sources_unresolved_store_is_registry_incomplete`** [L164-184]: `def test_hwbm_sources_unresolved_store_is_registry_incomplete(tmp_path)`
- **test `test_build_registry_version_vocabulary`** [L187-189]: `def test_build_registry_version_vocabulary(tmp_path)`
- **test `test_registry_never_touches_hwsg_store_by_default`** [L192-198]: `def test_registry_never_touches_hwsg_store_by_default()`
- **test `test_namespace_search_whole_tokens`** [L201-210]: `def test_namespace_search_whole_tokens(tmp_path)`
- **test `test_namespace_search_never_opens_excluded`** [L213-219]: `def test_namespace_search_never_opens_excluded(tmp_path)`
- **test `test_namespace_search_scope_is_tools_src_tests`** [L222-225]: `def test_namespace_search_scope_is_tools_src_tests(tmp_path)`
- **function `make_table`** [L228-230]: `def make_table(ids, seed)`
- **function `flat_status`** [L233-234]: `def flat_status(res)`
- **test `test_separation_collision_is_lineage_failure`** [L237-247]: `def test_separation_collision_is_lineage_failure()`
- **function `_has_nonzero_collision`** [L250-256]: `def _has_nonzero_collision(res)`
- **test `test_separation_disjoint_not_lineage`** [L259-269]: `def test_separation_disjoint_not_lineage()`
- **test `test_separation_no_redraw_on_collision`** [L272-283]: `def test_separation_no_redraw_on_collision()` - A collision is reported, never repaired: tables passed in are unchanged.

