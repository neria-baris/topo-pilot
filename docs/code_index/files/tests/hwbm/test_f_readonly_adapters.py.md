# `tests/hwbm/test_f_readonly_adapters.py`

- Source: [tests/hwbm/test_f_readonly_adapters.py](../../../../../tests/hwbm/test_f_readonly_adapters.py)
- Kind: python
- Lines: 144

## Module docstring

> Job 0280 tests (part 2): the read-only content-address check, the real-gate adapters and the
> hwbm_known split. Stubbed or synthetic only: no payload.npz or state.pt is opened or hashed.

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 14, via same directory)
- `from topo_pilot.world import WorldConfig` -> [src/topo_pilot/world/__init__.py](../../src/topo_pilot/world/__init__.py.md) (line 21, via package root) (inside a function)
- `from topo_pilot.contracts import ArtifactStore, MemoryBackend` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 35, via package root) (inside a function)
- `from topo_pilot.world import WorldStage` -> [src/topo_pilot/world/__init__.py](../../src/topo_pilot/world/__init__.py.md) (line 36, via package root) (inside a function)
- `from topo_pilot.contracts import ArtifactStore, MemoryBackend` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 47, via package root) (inside a function)
- `from topo_pilot.world import WorldStage` -> [src/topo_pilot/world/__init__.py](../../src/topo_pilot/world/__init__.py.md) (line 48, via package root) (inside a function)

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

- none

## Top-level constants

- `TOOLS`

## Classes and functions

- **function `_world_cfg`** [L20-23]: `def _world_cfg()`
- **function `_counting`** [L26-31]: `def _counting(inner)`
- **test `test_read_only_check_accepts_identical_content_and_never_writes`** [L34-43]: `def test_read_only_check_accepts_identical_content_and_never_writes()`
- **test `test_read_only_check_refuses_a_missing_or_altered_spec_as_identity`** [L46-62]: `def test_read_only_check_refuses_a_missing_or_altered_spec_as_identity()`
- **test `test_real_env_builds_parent_processes_through_a_read_only_store`** [L65-77]: `def test_real_env_builds_parent_processes_through_a_read_only_store(tmp_path, monkeypatch)`
- **function `_real_gates`** [L81-86]: `def _real_gates(tmp_path, monkeypatch)`
- **test `test_cf_adapter_adds_the_extension_certificate_to_chart_fidelity`** [L89-104]: `def test_cf_adapter_adds_the_extension_certificate_to_chart_fidelity(tmp_path, monkeypatch)`
- **test `test_kc_r_adapter_is_known_case_failure_when_a_case_fails`** [L108-119]: `def test_kc_r_adapter_is_known_case_failure_when_a_case_fails(tmp_path, monkeypatch, ok)` decorators: @pytest.mark.parametrize('ok', [True, False])
- **test `test_orc_adapter_reads_the_maps_from_the_o_record`** [L122-135]: `def test_orc_adapter_reads_the_maps_from_the_o_record(tmp_path, monkeypatch)`
- **test `test_kc_r_and_kr3_moved_to_hwbm_kcr_with_no_behaviour_change_and_files_within_limit`** [L138-144]: `def test_kc_r_and_kr3_moved_to_hwbm_kcr_with_no_behaviour_change_and_files_within_limit()`

