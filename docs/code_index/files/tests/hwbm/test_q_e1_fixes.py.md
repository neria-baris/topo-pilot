# `tests/hwbm/test_q_e1_fixes.py`

- Source: [tests/hwbm/test_q_e1_fixes.py](../../../../../tests/hwbm/test_q_e1_fixes.py)
- Kind: python
- Lines: 209

## Module docstring

> Job 0309 tests: F-6 (LRN record), F-7 (VAL intervention rows in E1), F-8 (O-gate exclusions in
> P1), F-9 (E2 enforces E1's ladder). Dry environment, real stage drivers, temp stores only.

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

- [tests/hwbm/test_v_amendment1.py](test_v_amendment1.py.md) (line 15, import)

## Top-level constants

- `ALL_OK`

## Classes and functions

- **function `_lines`** [L20-22]: `def _lines(store, stage='E1')`
- **function `_p1`** [L25-26]: `def _p1(store)`
- **function `e1_natural`** [L30-37]: `def e1_natural(tmp_path_factory)` decorators: @pytest.fixture(scope='module')
- **test `test_lrn_pass_writes_a_gate_line_with_the_captured_value`** [L41-46]: `def test_lrn_pass_writes_a_gate_line_with_the_captured_value(e1_natural)`
- **test `test_e1_forms_the_val_intervention_rows_and_p1_is_free_of_estimates`** [L49-55]: `def test_e1_forms_the_val_intervention_rows_and_p1_is_free_of_estimates(e1_natural)`
- **test `test_policy_allows_the_intervention_logits_in_e1_and_e2_only`** [L58-63]: `def test_policy_allows_the_intervention_logits_in_e1_and_e2_only()`
- **test `test_e1_skips_the_intervention_rows_on_an_empty_mask`** [L66-74]: `def test_e1_skips_the_intervention_rows_on_an_empty_mask(tmp_path, monkeypatch)`
- **test `test_o_gates_exclude_statistics_per_world_and_the_empty_family_is_not_applicable`** [L78-91]: `def test_o_gates_exclude_statistics_per_world_and_the_empty_family_is_not_applicable(tmp_path)`
- **test `test_o_excluded_rules`** [L94-103]: `def test_o_excluded_rules()`
- **test `test_rung_rule_leaves_excluded_names_out_and_marks_empty_families`** [L106-116]: `def test_rung_rule_leaves_excluded_names_out_and_marks_empty_families()`
- **test `test_p1_disabled_maps_failed_families_only`** [L120-126]: `def test_p1_disabled_maps_failed_families_only()`
- **test `test_classify_model_honours_a_disabled_nontriviality_family`** [L129-141]: `def test_classify_model_honours_a_disabled_nontriviality_family()`
- **function `_chain`** [L144-158]: `def _chain(job, store, p1=None)`
- **test `test_e2_reads_e1s_p1_through_the_record_and_passes_the_failed_families`** [L161-166]: `def test_e2_reads_e1s_p1_through_the_record_and_passes_the_failed_families(tmp_path)`
- **test `test_e2_endpoint_enforces_an_underpowered_family_with_its_cause`** [L169-179]: `def test_e2_endpoint_enforces_an_underpowered_family_with_its_cause(tmp_path)`
- **test `test_load_p1_checks_the_e1_record`** [L182-195]: `def test_load_p1_checks_the_e1_record(tmp_path)`
- **test `test_val_interv_returns_none_when_the_recomputation_fails`** [L198-209]: `def test_val_interv_returns_none_when_the_recomputation_fails(monkeypatch)`

