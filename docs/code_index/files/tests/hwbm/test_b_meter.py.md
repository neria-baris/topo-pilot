# `tests/hwbm/test_b_meter.py`

- Source: [tests/hwbm/test_b_meter.py](../../../../../tests/hwbm/test_b_meter.py)
- Kind: python
- Lines: 345

## Module docstring

> Author B: versioned meter adapter and the seven launcher-level tests (contract section 16).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](../../tools/hwbm/hwbm_config.py.md) (line 21, via sys.path edit)
- `import hwbm_meter` -> [tools/hwbm/hwbm_meter.py](../../tools/hwbm/hwbm_meter.py.md) (line 22, via sys.path edit)
- `import controls` -> [tools/x4_oracle_profile/controls.py](../../tools/x4_oracle_profile/controls.py.md) (line 24, via unique basename)
- `import k4b_meter_bind` -> [tools/k4b/k4b_meter_bind.py](../../tools/k4b/k4b_meter_bind.py.md) (line 25, via unique basename)
- `import meter` -> [tools/x4_oracle_profile/meter.py](../../tools/x4_oracle_profile/meter.py.md) (line 26, via unique basename)
- `import winjob` -> [tools/x4_oracle_profile/winjob.py](../../tools/x4_oracle_profile/winjob.py.md) (line 27, via unique basename)
- `import op_guard` -> [tools/x4_circle_history/op_guard.py](../../tools/x4_circle_history/op_guard.py.md) (line 267, via unique basename) (inside a function)

### External (third-party)

- `pytest` (lines 16)

### Standard library

- `__future__` (lines 3)
- `argparse` (lines 5)
- `collections` (lines 6)
- `json` (lines 7)
- `math` (lines 8)
- `os` (lines 9)
- `pathlib` (lines 14)
- `subprocess` (lines 10)
- `sys` (lines 11)
- `textwrap` (lines 12)
- `time` (lines 13)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- `__import__` line 112: `dynamic: name`

### sys.path additions

- line 19: `str(ROOT / 'tools' / 'hwbm')` -> `tools/hwbm`

## Imported by

- none

## Top-level constants

- `CHILD`
- `GIB`
- `ROOT`
- `RUNAWAY`
- `SESSION`
- `TASK`
- `WRAPPER`

## Classes and functions

- **test `test_rewrite_argv_finite_replaces_both_forms`** [L35-44]: `def test_rewrite_argv_finite_replaces_both_forms()`
- **test `test_rewrite_argv_appends_without_separator_and_does_not_mutate`** [L47-51]: `def test_rewrite_argv_appends_without_separator_and_does_not_mutate()`
- **test `test_rewrite_argv_refuses_nonfinite_or_nonpositive`** [L55-57]: `def test_rewrite_argv_refuses_nonfinite_or_nonpositive(bad)` decorators: @pytest.mark.parametrize('bad', [math.inf, math.nan, 0.0, -5.0, -math.inf])
- **test `test_effective_args_namespace`** [L60-63]: `def test_effective_args_namespace()`
- **test `test_watchdog_for_table`** [L66-77]: `def test_watchdog_for_table()`
- **test `test_classify_stop_mapping`** [L80-84]: `def test_classify_stop_mapping()`
- **test `test_adapter_constants`** [L87-89]: `def test_adapter_constants()`
- **function `launcher`** [L94-122]: `def launcher(tmp_path, monkeypatch)` decorators: @pytest.fixture - Fake release in a scratch store; every global the binding touches is restored.
- **function `run_main`** [L125-141]: `def run_main(monkeypatch, L, extra, record=None)`
- **test `test_launcher_effective_arguments`** [L148-153]: `def test_launcher_effective_arguments(launcher, monkeypatch)`
- **test `test_inherited_rewrite_gives_inf_but_launcher_finite`** [L157-161]: `def test_inherited_rewrite_gives_inf_but_launcher_finite(launcher, monkeypatch)`
- **function `_continue`** [L165-168]: `def _continue(monkeypatch)` - The inherited limit_reason classifies the real control mailboxes (an empty list is not a
- **function `_limit`** [L171-173]: `def _limit(args_cpu=math.inf)`
- **test `test_bind_sets_output_cap_16gib_and_memory_cap`** [L176-181]: `def test_bind_sets_output_cap_16gib_and_memory_cap(launcher)`
- **test `test_output_cap_boundary_at_evaluation_time`** [L184-197]: `def test_output_cap_boundary_at_evaluation_time(launcher, monkeypatch)`
- **test `test_launcher_main_leaves_16gib_cap_in_force`** [L200-205]: `def test_launcher_main_leaves_16gib_cap_in_force(launcher, monkeypatch)`
- **test `test_launcher_refuses_missing_or_infinite_bound`** [L211-216]: `def test_launcher_refuses_missing_or_infinite_bound(launcher, monkeypatch, extra)` decorators: @pytest.mark.parametrize('extra', [[], ['--max-cpu', 'inf'], ['--max-cpu', '0'], ['--max-cpu', 'nan'], ['--max-cpu', '-3']])
- **test `test_launcher_missing_bound_is_exit_2`** [L219-221]: `def test_launcher_missing_bound_is_exit_2(launcher, monkeypatch)`
- **function `_usage`** [L225-231]: `def _usage(c_free, x_free)`
- **test `test_disk_reason_thresholds`** [L234-239]: `def test_disk_reason_thresholds()`
- **test `test_limiter_stops_on_disk_at_poll_multiples`** [L242-248]: `def test_limiter_stops_on_disk_at_poll_multiples(launcher)`
- **test `test_run_lock_with_other_session_returns_3`** [L252-255]: `def test_run_lock_with_other_session_returns_3(launcher, monkeypatch)`
- **test `test_run_lock_with_same_session_proceeds`** [L258-261]: `def test_run_lock_with_same_session_proceeds(launcher, monkeypatch)`
- **test `test_stale_lock_is_archived_not_trusted`** [L264-271]: `def test_stale_lock_is_archived_not_trusted(launcher, monkeypatch)` - No METER_ACTIVE.lock present: stale op state is archived (inherited behaviour), not reused.
- **function `_alive`** [L305-307]: `def _alive(pid)`
- **test `test_runaway_process_tree_is_killed_with_void_watchdog`** [L311-345]: `def test_runaway_process_tree_is_killed_with_void_watchdog(tmp_path)` decorators: @pytest.mark.skipif(os.name != 'nt', reason='job-object metering is Windows-only')

