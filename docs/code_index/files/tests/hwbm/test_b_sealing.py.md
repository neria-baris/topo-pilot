# `tests/hwbm/test_b_sealing.py`

- Source: [tests/hwbm/test_b_sealing.py](../../../../../tests/hwbm/test_b_sealing.py)
- Kind: python
- Lines: 119

## Module docstring

> Author B: sealing and release ordering (contract sections 12, 19, 21).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](../../tools/hwbm/hwbm_config.py.md) (line 15, via sys.path edit)
- `import hwbm_inference` -> [tools/hwbm/hwbm_inference.py](../../tools/hwbm/hwbm_inference.py.md) (line 16, via sys.path edit)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../../tools/c1prime/c1_records.py.md) (line 18, via unique basename)
- `import k4b_stats` -> [tools/k4b/k4b_stats.py](../../tools/k4b/k4b_stats.py.md) (line 88, via unique basename) (inside a function)
- `import k4b_stats` -> [tools/k4b/k4b_stats.py](../../tools/k4b/k4b_stats.py.md) (line 98, via unique basename) (inside a function)

### External (third-party)

- `numpy` (lines 10)
- `pytest` (lines 11)

### Standard library

- `__future__` (lines 3)
- `hashlib` (lines 5)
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

- line 13: `str(Path(__file__).resolve().parents[2] / 'tools' / 'hwbm')` -> `tools/hwbm`

## Imported by

- none

## Top-level constants

- `PAYLOAD`

## Classes and functions

- **test `test_write_sealed_creates_once_and_returns_sha`** [L28-33]: `def test_write_sealed_creates_once_and_returns_sha(tmp_path)`
- **test `test_write_sealed_second_call_refused_and_file_unchanged`** [L36-42]: `def test_write_sealed_second_call_refused_and_file_unchanged(tmp_path)`
- **test `test_write_sealed_format_sorted_keys_no_bom_lf`** [L45-52]: `def test_write_sealed_format_sorted_keys_no_bom_lf(tmp_path)`
- **test `test_write_sealed_does_not_mutate_payload`** [L55-58]: `def test_write_sealed_does_not_mutate_payload(tmp_path)`
- **test `test_open_sealed_refused_before_endpoint`** [L61-66]: `def test_open_sealed_refused_before_endpoint(tmp_path)`
- **test `test_open_sealed_after_endpoint_creates_marker_once`** [L69-77]: `def test_open_sealed_after_endpoint_creates_marker_once(tmp_path)`
- **test `test_open_sealed_ordering_write_before_open`** [L80-84]: `def test_open_sealed_ordering_write_before_open(tmp_path)` - Opening cannot precede the sealed write: nothing sealed means nothing to open.
- **test `test_check_unsealed_refuses_sealed_keys_and_passes_clean_report`** [L87-94]: `def test_check_unsealed_refuses_sealed_keys_and_passes_clean_report()`
- **test `test_p1_record_unsealed_has_no_estimate`** [L97-107]: `def test_p1_record_unsealed_has_no_estimate()`
- **test `test_centred_report_invariant_to_estimate`** [L110-117]: `def test_centred_report_invariant_to_estimate()` - The report depends on the bootstrap dispersion only, so it cannot leak theta_hat.

