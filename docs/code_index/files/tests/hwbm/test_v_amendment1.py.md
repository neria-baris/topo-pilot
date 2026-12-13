# `tests/hwbm/test_v_amendment1.py`

- Source: [tests/hwbm/test_v_amendment1.py](../../../../../tests/hwbm/test_v_amendment1.py)
- Kind: python
- Lines: 215

## Module docstring

> Job 0314: amendment 1 (A1 report-only statistics at the endpoint, A2 RADIUS_SIZE_NOT_SEPARABLE).
> Real functions on planted rows and the dry environment; no stub of the pipeline.

## Imports

### Internal (repo files)

- `from test_a_common import hb, seal_e2` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 14, via same directory)
- `from test_q_e1_fixes import _chain` -> [tests/hwbm/test_q_e1_fixes.py](test_q_e1_fixes.py.md) (line 15, via same directory)

### External (third-party)

- `numpy` (lines 10)
- `pytest` (lines 11)

### Standard library

- `__future__` (lines 4)
- `json` (lines 6)
- `pathlib` (lines 8)
- `sys` (lines 7)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 13: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- [tests/hwbm/test_w_endpoint_record.py](test_w_endpoint_record.py.md) (line 19, import)

## Top-level constants

- `BIG`
- `LOW`
- `M`
- `OK`

## Classes and functions

- **function `_stats`** [L23-29]: `def _stats(**over)`
- **function `_cls`** [L32-34]: `def _cls(stats, dis=(), o=OK, cfid=True)`
- **test `test_flag_and_summary_for_lower_gr_above_m_with_lower_grc_at_or_below_m`** [L38-43]: `def test_flag_and_summary_for_lower_gr_above_m_with_lower_grc_at_or_below_m()`
- **test `test_not_set_when_lower_grc_exceeds_m_or_gr_is_small_or_cfid_fails`** [L46-53]: `def test_not_set_when_lower_grc_exceeds_m_or_gr_is_small_or_cfid_fails()`
- **test `test_not_set_when_g_rc_is_unavailable`** [L56-58]: `def test_not_set_when_g_rc_is_unavailable()`
- **test `test_disabled_representation_family_does_not_set_it`** [L61-64]: `def test_disabled_representation_family_does_not_set_it()`
- **test `test_group_6_alone_is_not_confounding_when_the_flag_holds`** [L67-71]: `def test_group_6_alone_is_not_confounding_when_the_flag_holds()`
- **test `test_group_6_with_another_group_keeps_the_confound_flag_with_the_other_group_only`** [L74-78]: `def test_group_6_with_another_group_keeps_the_confound_flag_with_the_other_group_only()`
- **test `test_group_6_alone_is_still_named_when_the_flag_does_not_hold`** [L81-85]: `def test_group_6_alone_is_still_named_when_the_flag_does_not_hold()`
- **test `test_summary_precedence_few_harmonics_first_then_the_new_class`** [L88-91]: `def test_summary_precedence_few_harmonics_first_then_the_new_class()`
- **test `test_export_claim_keys_carry_the_new_flag`** [L94-109]: `def test_export_claim_keys_carry_the_new_flag(tmp_path)`
- **function `_rows`** [L113-120]: `def _rows(seed, n=400)`
- **function `_run`** [L123-124]: `def _run(cal, tst, **kw)`
- **function `_with_g6`** [L127-128]: `def _with_g6(rows, f)`
- **function `planted`** [L132-134]: `def planted()` decorators: @pytest.fixture(scope='module')
- **test `test_report_only_leaves_theta_bootstrap_and_decisions_unchanged`** [L137-145]: `def test_report_only_leaves_theta_bootstrap_and_decisions_unchanged(planted)`
- **test `test_report_only_records_have_three_marginal_intervals`** [L148-155]: `def test_report_only_records_have_three_marginal_intervals(planted)`
- **test `test_the_two_increments_equal_the_primary_with_group_6_changed_by_hand`** [L158-165]: `def test_the_two_increments_equal_the_primary_with_group_6_changed_by_hand(planted)`
- **test `test_r2_norms_is_ols_on_cal_scored_on_test`** [L168-184]: `def test_r2_norms_is_ols_on_cal_scored_on_test()`
- **test `test_known_cases_unchanged_by_the_new_class`** [L187-190]: `def test_known_cases_unchanged_by_the_new_class()`
- **function `chain`** [L195-198]: `def chain(tmp_path_factory)` decorators: @pytest.fixture(scope='module')
- **test `test_e2_outcomes_carry_report_only_and_e1_never_does`** [L201-214]: `def test_e2_outcomes_carry_report_only_and_e1_never_does(chain)`

