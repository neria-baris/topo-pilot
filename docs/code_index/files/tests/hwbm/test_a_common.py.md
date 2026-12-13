# `tests/hwbm/test_a_common.py`

- Source: [tests/hwbm/test_a_common.py](../../../../../tests/hwbm/test_a_common.py)
- Kind: python
- Lines: 48

## Module docstring

> Author A shared helpers (job 0271): path setup and lazy module import.

## Imports

### Internal (repo files)

- none

### External (third-party)

- `pytest` (lines 9)

### Standard library

- `__future__` (lines 3)
- `hashlib` (lines 44)
- `importlib` (lines 5)
- `json` (lines 45)
- `pathlib` (lines 7)
- `sys` (lines 6)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- `import_module` line 20: `dynamic: name`
- `import_module` line 35: `c1_records` -> [tools/c1prime/c1_records.py](../../tools/c1prime/c1_records.py.md)

### sys.path additions

- line 15: `_p` -> `tools/c1prime`, `tools/c2_readout`, `tools/hwbm`, `tools/hws`, `tools/hwsb`, `tools/hwsc`, `tools/hwsg`, `tools/k4b`

## Imported by

- [tests/hwbm/conftest.py](conftest.py.md) (line 18, import)
- [tests/hwbm/numcert_common_a.py](numcert_common_a.py.md) (line 9, import)
- [tests/hwbm/test_a_carrier_probes.py](test_a_carrier_probes.py.md) (line 11, import)
- [tests/hwbm/test_a_decide.py](test_a_decide.py.md) (line 10, import)
- [tests/hwbm/test_a_estimands.py](test_a_estimands.py.md) (line 13, import)
- [tests/hwbm/test_a_inference.py](test_a_inference.py.md) (line 14, import)
- [tests/hwbm/test_a_oracle_math.py](test_a_oracle_math.py.md) (line 17, import)
- [tests/hwbm/test_a_oracle_tier2.py](test_a_oracle_tier2.py.md) (line 12, import)
- [tests/hwbm/test_c_followup.py](test_c_followup.py.md) (line 15, import)
- [tests/hwbm/test_d_real_env.py](test_d_real_env.py.md) (line 16, import)
- [tests/hwbm/test_e_gates.py](test_e_gates.py.md) (line 19, import)
- [tests/hwbm/test_f_readonly_adapters.py](test_f_readonly_adapters.py.md) (line 14, import)
- [tests/hwbm/test_g_release.py](test_g_release.py.md) (line 16, import)
- [tests/hwbm/test_h_freeze.py](test_h_freeze.py.md) (line 15, import)
- [tests/hwbm/test_i_s0.py](test_i_s0.py.md) (line 15, import)
- [tests/hwbm/test_j_prelaunch.py](test_j_prelaunch.py.md) (line 15, import)
- [tests/hwbm/test_k_scoped_numerical.py](test_k_scoped_numerical.py.md) (line 13, import)
- [tests/hwbm/test_l_runtime_bound.py](test_l_runtime_bound.py.md) (line 17, import)
- [tests/hwbm/test_m_near_ties.py](test_m_near_ties.py.md) (line 16, import)
- [tests/hwbm/test_n_hwsg_source.py](test_n_hwsg_source.py.md) (line 11, import)
- [tests/hwbm/test_numcert_a_blocks.py](test_numcert_a_blocks.py.md) (line 18, import)
- [tests/hwbm/test_numcert_a_ln.py](test_numcert_a_ln.py.md) (line 17, import)
- [tests/hwbm/test_numcert_a_theta.py](test_numcert_a_theta.py.md) (line 18, import)
- [tests/hwbm/test_o_empty_mask.py](test_o_empty_mask.py.md) (line 11, import)
- [tests/hwbm/test_p_registry_extra.py](test_p_registry_extra.py.md) (line 11, import)
- [tests/hwbm/test_q_e1_fixes.py](test_q_e1_fixes.py.md) (line 15, import)
- [tests/hwbm/test_r_real_gates.py](test_r_real_gates.py.md) (line 13, import)
- [tests/hwbm/test_s_kr3.py](test_s_kr3.py.md) (line 12, import)
- [tests/hwbm/test_t_decide_fixes.py](test_t_decide_fixes.py.md) (line 9, import)
- [tests/hwbm/test_u_stale_ladder.py](test_u_stale_ladder.py.md) (line 10, import)
- [tests/hwbm/test_v_amendment1.py](test_v_amendment1.py.md) (line 14, import)
- [tests/hwbm/test_w_endpoint_record.py](test_w_endpoint_record.py.md) (line 17, import)
- [tests/hwbm/test_x_export_scope.py](test_x_export_scope.py.md) (line 16, import)

## Top-level constants

- `REPO`

## Classes and functions

- **function `hb`** [L18-20]: `def hb(name: str)` - Import tools/hwbm/<name>; a missing module is a test failure (not a skip).
- **class `raises_gate`** [L23-39] - Context manager: expects C1GateFailure whose status starts with the prefix.
- **method `raises_gate.__init__`** [L26-27]: `def __init__(self, prefix: str)`
- **method `raises_gate.__enter__`** [L29-30]: `def __enter__(self)`
- **method `raises_gate.__exit__`** [L32-39]: `def __exit__(self, et, ev, tb)`
- **function `seal_e2`** [L42-48]: `def seal_e2(d: Path, *, extra: dict | None = None) -> None` - Write the STAGE_COMPLETE.json an EXPORT test needs for a hand-made E2 directory (J-1).

