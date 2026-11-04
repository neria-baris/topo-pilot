# `tests/hwbm/test_h_freeze.py`

- Source: [tests/hwbm/test_h_freeze.py](../../../../../tests/hwbm/test_h_freeze.py)
- Kind: python
- Lines: 137

## Module docstring

> Job 0283 tests: the execution-freeze writer on a temp store and a temp git repo (no real
> store, no payload).

## Imports

### Internal (repo files)

- `from test_a_common import hb, raises_gate` -> [tests/hwbm/test_a_common.py](test_a_common.py.md) (line 15, via same directory)
- `from test_e_gates import _g0_release` -> [tests/hwbm/test_e_gates.py](test_e_gates.py.md) (line 16, via same directory)

### External (third-party)

- `pytest` (lines 12)

### Standard library

- `__future__` (lines 4)
- `hashlib` (lines 6)
- `json` (lines 7)
- `pathlib` (lines 10)
- `subprocess` (lines 8)
- `sys` (lines 9)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 14: `str(Path(__file__).resolve().parent)` -> `tests/hwbm`

## Imported by

- none

## Top-level constants

- none

## Classes and functions

- **function `_sha`** [L19-20]: `def _sha(b: bytes) -> str`
- **function `_git`** [L23-24]: `def _git(repo, *a)`
- **function `world`** [L28-49]: `def world(tmp_path)` decorators: @pytest.fixture
- **test `test_freeze_record_fields_and_hashes`** [L52-68]: `def test_freeze_record_fields_and_hashes(world)`
- **test `test_freeze_uses_committed_bytes_not_the_working_tree`** [L71-76]: `def test_freeze_uses_committed_bytes_not_the_working_tree(world)`
- **test `test_freeze_never_overwrites`** [L79-86]: `def test_freeze_never_overwrites(world)`
- **test `test_freeze_refuses_a_design_that_differs_from_its_sidecar`** [L89-95]: `def test_freeze_refuses_a_design_that_differs_from_its_sidecar(world)`
- **test `test_freeze_refuses_a_dry_report_for_other_code`** [L98-103]: `def test_freeze_refuses_a_dry_report_for_other_code(world)`
- **test `test_freeze_reuse_and_measure_bound`** [L106-112]: `def test_freeze_reuse_and_measure_bound(world)`
- **test `test_g0_accepts_the_written_freeze_as_a_release_freeze`** [L115-122]: `def test_g0_accepts_the_written_freeze_as_a_release_freeze(world, tmp_path)`
- **test `test_run_stage_record_states_the_enforced_memory_cap`** [L125-127]: `def test_run_stage_record_states_the_enforced_memory_cap()`
- **test `test_inventory_accepts_d3l_store_and_its_scratch_prefixes`** [L130-137]: `def test_inventory_accepts_d3l_store_and_its_scratch_prefixes(tmp_path)`

