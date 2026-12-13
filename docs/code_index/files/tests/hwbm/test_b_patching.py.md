# `tests/hwbm/test_b_patching.py`

- Source: [tests/hwbm/test_b_patching.py](../../../../../tests/hwbm/test_b_patching.py)
- Kind: python
- Lines: 262

## Module docstring

> Author B: dose states, radial intervention statistics, eligibility, placebo, support (sections 7, 9, 10).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](../../tools/hwbm/hwbm_config.py.md) (line 14, via sys.path edit)
- `import hwbm_decide` -> [tools/hwbm/hwbm_decide.py](../../tools/hwbm/hwbm_decide.py.md) (line 15, via sys.path edit)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](../../tools/hwbm/hwbm_intervention.py.md) (line 16, via sys.path edit)
- `import hwbm_placebo` -> [tools/hwbm/hwbm_placebo.py](../../tools/hwbm/hwbm_placebo.py.md) (line 17, via sys.path edit)
- `import hwbm_support` -> [tools/hwbm/hwbm_support.py](../../tools/hwbm/hwbm_support.py.md) (line 18, via sys.path edit)
- `import c2_code` -> [tools/c2_readout/c2_code.py](../../tools/c2_readout/c2_code.py.md) (line 211, via unique basename) (inside a function)

### External (third-party)

- `numpy` (lines 9)
- `pytest` (lines 10)

### Standard library

- `__future__` (lines 3)
- `inspect` (lines 5)
- `pathlib` (lines 7)
- `sys` (lines 6)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 12: `str(Path(__file__).resolve().parents[2] / 'tools' / 'hwbm')` -> `tools/hwbm`

## Imported by

- none

## Top-level constants

- `B1_4`
- `K1`
- `M100`
- `QM`
- `QN`
- `QP`
- `T1`

## Classes and functions

- **test `test_dose_states_hand_case`** [L24-28]: `def test_dose_states_hand_case()`
- **test `test_dose_zero_is_bitwise_natural`** [L31-35]: `def test_dose_zero_is_bitwise_natural()`
- **test `test_dose_is_required_positional`** [L38-40]: `def test_dose_is_required_positional()`
- **test `test_dose_scales_radius_keeps_perp_and_phase`** [L43-55]: `def test_dose_scales_radius_keeps_perp_and_phase()`
- **test `test_eligibility_hand_case`** [L66-68]: `def test_eligibility_hand_case()`
- **test `test_eligibility_each_condition_alone_fails`** [L71-77]: `def test_eligibility_each_condition_alone_fails()`
- **test `test_eligibility_rowwise`** [L80-85]: `def test_eligibility_rowwise()`
- **test `test_coverage_mean`** [L88-89]: `def test_coverage_mean()`
- **test `test_coverage_tiers_and_floor`** [L92-100]: `def test_coverage_tiers_and_floor()`
- **test `test_a_rad_hand_cases`** [L104-109]: `def test_a_rad_hand_cases()`
- **test `test_a_rad_ratio_of_sums_and_mask`** [L112-117]: `def test_a_rad_ratio_of_sums_and_mask()`
- **test `test_a_rad_zero_denominator_nan`** [L120-122]: `def test_a_rad_zero_denominator_nan()`
- **test `test_entropy_agreement_and_mode_retention`** [L125-132]: `def test_entropy_agreement_and_mode_retention()`
- **test `test_placebo_effects_equal_dose_when_same`** [L135-140]: `def test_placebo_effects_equal_dose_when_same()`
- **test `test_phase_arm_chord`** [L143-147]: `def test_phase_arm_chord()`
- **function `frames`** [L151-153]: `def frames(master=621103, world='W12-q1-s1.75-p0.2', model='m1', count=32)`
- **test `test_placebo_frames_orthonormal_and_orthogonal_to_carrier`** [L156-161]: `def test_placebo_frames_orthonormal_and_orthogonal_to_carrier()`
- **test `test_placebo_frames_bitwise_deterministic_and_distinct`** [L164-169]: `def test_placebo_frames_bitwise_deterministic_and_distinct()`
- **test `test_placebo_frame_p_stream_independent_of_count`** [L172-173]: `def test_placebo_frame_p_stream_independent_of_count()`
- **test `test_placebo_master_has_no_default`** [L176-177]: `def test_placebo_master_has_no_default()`
- **test `test_placebo_arms_hand_case`** [L180-187]: `def test_placebo_arms_hand_case()`
- **test `test_placebo_arms_zero_projection_fallback`** [L190-196]: `def test_placebo_arms_zero_projection_fallback()`
- **test `test_fallback_rate_and_degenerate`** [L199-205]: `def test_fallback_rate_and_degenerate()`
- **function `n2`** [L210-218]: `def n2()` decorators: @pytest.fixture(scope='module')
- **function `mk`** [L221-225]: `def mk(fit, n_far, n=100)`
- **test `test_arm_fraction_zero_at_class_means`** [L231-233]: `def test_arm_fraction_zero_at_class_means(n2)`
- **test `test_support_cap_arithmetic`** [L236-243]: `def test_support_cap_arithmetic(n2)`
- **test `test_support_cap_follows_natural_fraction`** [L246-253]: `def test_support_cap_follows_natural_fraction(n2)`
- **test `test_support_placebo_failures_only_listed`** [L256-262]: `def test_support_placebo_failures_only_listed(n2)`

