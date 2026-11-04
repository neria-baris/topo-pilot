# `tests/hwbm/test_e_gates.py`

- Source: [tests/hwbm/test_e_gates.py](../../../../../tests/hwbm/test_e_gates.py)
- Kind: python
- Lines: 355

## Module docstring

> Job 0280 tests: the real gate chain, the CF extension certificate, the read-only content-address
> check and the registry digest equivalence. Everything is stubbed or synthetic: no payload.npz or
> state.pt is opened, loaded or hashed, and no parent store is touched.

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 19, via same directory)

### External (third-party)

- `numpy` (lines 15)
- `pytest` (lines 16)

### Standard library

- `__future__` (lines 5)
- `dataclasses` (lines 7)
- `fractions` (lines 12)
- `hashlib` (lines 8)
- `inspect` (lines 334)
- `json` (lines 9)
- `pathlib` (lines 13)
- `sys` (lines 10)
- `tempfile` (lines 11)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 18: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- [tests/hwbm/test_g_release.py](test_g_release.py.md) (line 17, import)
- [tests/hwbm/test_h_freeze.py](test_h_freeze.py.md) (line 16, import)
- [tests/hwbm/test_i_s0.py](test_i_s0.py.md) (line 203, import)

## Top-level constants

- `ALL`
- `TOOLS`

## Classes and functions

- **class `FakeLog`** [L25-31]
- **method `FakeLog.__init__`** [L26-27]: `def __init__(self)`
- **method `FakeLog.add`** [L29-31]: `def add(self, gate, status='PASS', outcome=None, world=None, model=None, scope='all', values=None, inputs=None)`
- **function `_stubs`** [L34-42]: `def _stubs(calls, fail=None)`
- **function `chain`** [L47-56]: `def chain(tmp_path_factory)` decorators: @pytest.fixture(scope='module')
- **test `test_e1_runs_every_gate_in_the_registered_order`** [L59-64]: `def test_e1_runs_every_gate_in_the_registered_order(chain)`
- **test `test_rel_and_e2_run_rel_h2f_and_t_pre_before_the_intervention_support`** [L67-71]: `def test_rel_and_e2_run_rel_h2f_and_t_pre_before_the_intervention_support(chain)`
- **test `test_o_record_binds_the_oracle_maps`** [L74-76]: `def test_o_record_binds_the_oracle_maps(chain)`
- **test `test_real_env_without_the_gates_is_fail_technical`** [L80-87]: `def test_real_env_without_the_gates_is_fail_technical(tmp_path, stage, monkeypatch)` decorators: @pytest.mark.parametrize('stage', ['E1', 'E2', 'REL'])
- **test `test_gate_failure_is_logged_and_stops_the_stage`** [L90-95]: `def test_gate_failure_is_logged_and_stops_the_stage(tmp_path)`
- **test `test_run_skips_a_missing_gate_in_dry_and_fails_in_real`** [L98-104]: `def test_run_skips_a_missing_gate_in_dry_and_fails_in_real()`
- **test `test_run_logs_a_declared_non_stopping_outcome_as_fail_and_continues`** [L107-112]: `def test_run_logs_a_declared_non_stopping_outcome_as_fail_and_continues()`
- **function `_g0_release`** [L116-129]: `def _g0_release(tmp_path)`
- **test `test_g0_passes_and_refuses_each_authority_defect`** [L132-150]: `def test_g0_passes_and_refuses_each_authority_defect(tmp_path)`
- **class `Reg`** [L154-160]
- **method `Reg.__init__`** [L155-157]: `def __init__(self, digests=(), seqs=())`
- **method `Reg.contains`** [L159-160]: `def contains(self, d)`
- **function `_tab`** [L163-165]: `def _tab(seed, n, lo, hi=36)`
- **test `test_lineage_passes_disjoint_tables_and_refuses_collision_and_risk`** [L168-182]: `def test_lineage_passes_disjoint_tables_and_refuses_collision_and_risk()`
- **test `test_canon_ids_tables_and_hist_form_give_the_same_registry_digests`** [L185-198]: `def test_canon_ids_tables_and_hist_form_give_the_same_registry_digests()`
- **test `test_orc_gate_binds_maps_and_checks_sums_and_reference_rows`** [L202-215]: `def test_orc_gate_binds_maps_and_checks_sums_and_reference_rows()`
- **test `test_t_pre_gate_needs_bitwise_determinism_on_the_512_val_rows`** [L218-235]: `def test_t_pre_gate_needs_bitwise_determinism_on_the_512_val_rows()`
- **class `_Scores`** [L239-246]
- **method `_Scores.oracle_moments`** [L241-242]: `def oracle_moments(*a)` decorators: @staticmethod
- **method `_Scores.endpoint_arrays`** [L245-246]: `def endpoint_arrays(phase, sup, m32, m4)` decorators: @staticmethod
- **function `_cert`** [L249-262]: `def _cert(bmax)`
- **test `test_extension_certificate_passes_at_the_cap_and_is_chart_unavailable_above_it`** [L265-272]: `def test_extension_certificate_passes_at_the_cap_and_is_chart_unavailable_above_it()`
- **test `test_cr_gate_rechecks_rank_ratio_and_identities`** [L275-283]: `def test_cr_gate_rechecks_rank_ratio_and_identities()`
- **test `test_sup_e1_reports_a_failing_dose_arm_as_support_outcome_without_stopping`** [L287-303]: `def test_sup_e1_reports_a_failing_dose_arm_as_support_outcome_without_stopping(monkeypatch)`
- **test `test_rel_gate_validates_release_a_and_checks_the_built_manifest_against_its_record`** [L306-330]: `def test_rel_gate_validates_release_a_and_checks_the_built_manifest_against_its_record()`
- **test `test_ref_rows_is_a_registered_config_constant_used_by_the_decimal_reference`** [L333-337]: `def test_ref_rows_is_a_registered_config_constant_used_by_the_decimal_reference()`
- **test `test_extension_certificate_covers_all_rows_and_shares_references_across_models`** [L340-355]: `def test_extension_certificate_covers_all_rows_and_shares_references_across_models()`

