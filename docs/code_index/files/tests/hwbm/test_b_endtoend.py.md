# `tests/hwbm/test_b_endtoend.py`

- Source: [tests/hwbm/test_b_endtoend.py](../../../../../tests/hwbm/test_b_endtoend.py)
- Kind: python
- Lines: 327

## Module docstring

> Author B: known cases, stage drivers and the synthetic dry run (contract sections 14, 17, 18).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](../../tools/hwbm/hwbm_config.py.md) (line 15, via sys.path edit)
- `import hwbm_dry` -> [tools/hwbm/hwbm_dry.py](../../tools/hwbm/hwbm_dry.py.md) (line 16, via sys.path edit)
- `import hwbm_jobs` -> [tools/hwbm/hwbm_jobs.py](../../tools/hwbm/hwbm_jobs.py.md) (line 17, via sys.path edit)
- `import hwbm_known` -> [tools/hwbm/hwbm_known.py](../../tools/hwbm/hwbm_known.py.md) (line 18, via sys.path edit)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../../tools/c1prime/c1_records.py.md) (line 20, via unique basename)
- `import hwbm_ln` -> [tools/hwbm/hwbm_ln.py](../../tools/hwbm/hwbm_ln.py.md) (line 84, via sys.path edit) (inside a function)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](../../tools/hwbm/hwbm_oracle.py.md) (line 229, via sys.path edit) (inside a function)
- `import c2_model` -> [tools/c2_readout/c2_model.py](../../tools/c2_readout/c2_model.py.md) (line 308, via unique basename) (inside a function)

### External (third-party)

- `numpy` (lines 10)
- `pytest` (lines 11)
- `torch` (lines 285)

### Standard library

- `__future__` (lines 3)
- `dataclasses` (lines 92)
- `inspect` (lines 5)
- `json` (lines 6)
- `pathlib` (lines 8)
- `sys` (lines 7)
- `types` (lines 283)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 13: `str(Path(__file__).resolve().parents[2] / 'tools' / 'hwbm')` -> `tools/hwbm`

## Imported by

- none

## Top-level constants

- `EXPECTED_KS`
- `KI`
- `KS`

## Classes and functions

- **function `rng`** [L32-33]: `def rng(seed)`
- **test `test_known_ks_cases_pass_and_are_computed`** [L38-47]: `def test_known_ks_cases_pass_and_are_computed(case)` decorators: @pytest.mark.parametrize('case', KS)
- **test `test_known_ki_cases_pass`** [L51-54]: `def test_known_ki_cases_pass(case)` decorators: @pytest.mark.parametrize('case', KI)
- **test `test_known_kp1_placebo_fallback_and_rank`** [L57-59]: `def test_known_kp1_placebo_fallback_and_rank()`
- **test `test_known_cases_are_deterministic_given_rng`** [L62-65]: `def test_known_cases_are_deterministic_given_rng()`
- **test `test_known_case_failure_raises_known_case_status`** [L68-73]: `def test_known_case_failure_raises_known_case_status()`
- **test `test_known_builders_take_explicit_rng`** [L76-79]: `def test_known_builders_take_explicit_rng()`
- **test `test_planted_model_ln_patching_matches_closed_form`** [L82-87]: `def test_planted_model_ln_patching_matches_closed_form()` - KC-R twin: the annihilating head on a planted model gives the LN-mediated response.
- **test `test_stage_context_fields_and_no_defaults_for_release_and_job`** [L91-98]: `def test_stage_context_fields_and_no_defaults_for_release_and_job()`
- **test `test_cli_has_no_default_release_or_job`** [L101-104]: `def test_cli_has_no_default_release_or_job(capsys)`
- **function `_ctx`** [L107-111]: `def _ctx(tmp_path, stage='O', suffix='', label='lbl-b-1')`
- **test `test_run_dry_refuses_wrong_master`** [L116-118]: `def test_run_dry_refuses_wrong_master(tmp_path, bad)` decorators: @pytest.mark.parametrize('bad', [0, 1, 621101, 621192])
- **test `test_run_dry_master_has_no_default`** [L121-123]: `def test_run_dry_master_has_no_default()`
- **function `run`** [L126-127]: `def run(tmp_path, scen)`
- **test `test_dry_scenario_5_oracle_infeasible_stops_at_O`** [L130-135]: `def test_dry_scenario_5_oracle_infeasible_stops_at_O(tmp_path)`
- **function `_gate_names`** [L138-144]: `def _gate_names(root)`
- **test `test_dry_scenarios_computed_outcomes`** [L152-159]: `def test_dry_scenarios_computed_outcomes(tmp_path, scen, needle)` decorators: @pytest.mark.parametrize('scen,needle', [(1, 'MOMENT_COMPATIBLE'), (2, 'ANGLE_ONLY_WITHIN_MARGIN'), (3, 'CONFOUND_ASSOCIATED_RADIUS'), (4, 'FEW_HARMONICS'), (6, 'UNDERPOWERED'), (9, 'PARAMETERIZATION_UNRESOLVED'), (10, 'INCONCLUSIVE/SUPPORT')])
- **test `test_dry_scenario_endpoint_is_computed_not_planted`** [L162-173]: `def test_dry_scenario_endpoint_is_computed_not_planted(tmp_path)` - Changing the planted generative strength changes the computed endpoint; same seed repeats.
- **test `test_dry_scenario_7_registry_incomplete_then_suffix_rerun`** [L176-180]: `def test_dry_scenario_7_registry_incomplete_then_suffix_rerun(tmp_path)`
- **test `test_dry_scenario_8_contained`** [L183-185]: `def test_dry_scenario_8_contained(tmp_path)`
- **test `test_dry_scenario_11_watchdog_void_and_no_stage_complete`** [L188-193]: `def test_dry_scenario_11_watchdog_void_and_no_stage_complete(tmp_path)`
- **test `test_dry_failed_scenario_gets_no_release_token`** [L196-198]: `def test_dry_failed_scenario_gets_no_release_token(tmp_path)`
- **test `test_dry_never_touches_real_store`** [L201-207]: `def test_dry_never_touches_real_store(tmp_path)`
- **test `test_dry_ledger_labels_unique_across_reruns`** [L210-218]: `def test_dry_ledger_labels_unique_across_reruns(tmp_path)`
- **test `test_run_all_returns_eleven_scenarios`** [L221-224]: `def test_run_all_returns_eleven_scenarios(tmp_path)`
- **function `_tier1_toy`** [L228-235]: `def _tier1_toy(n=3, seed=5)`
- **test `test_confound_tier1_constant_history_toy`** [L238-248]: `def test_confound_tier1_constant_history_toy()`
- **test `test_confound_tier1_seam_recency_toy`** [L251-257]: `def test_confound_tier1_seam_recency_toy()`
- **test `test_confound_tier1_norms_and_phase_basis_toy`** [L260-270]: `def test_confound_tier1_norms_and_phase_basis_toy()`
- **test `test_confound_tier1_shape_mismatch_raises`** [L273-278]: `def test_confound_tier1_shape_mismatch_raises()`
- **test `test_kc_r_on_planted_twin_passes`** [L281-316]: `def test_kc_r_on_planted_twin_passes(monkeypatch)` - KC-R through the production kc_r with c2_model replaced by the planted final stage.
- **test `test_beliefs_eta_nonconvergence_is_technical_failure`** [L319-327]: `def test_beliefs_eta_nonconvergence_is_technical_failure(monkeypatch)`

