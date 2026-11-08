# `tools/hwbm/hwbm_config.py`

- Source: [tools/hwbm/hwbm_config.py](../../../../../tools/hwbm/hwbm_config.py)
- Kind: python
- Lines: 145

## Module docstring

> HWBM configuration: constants, margins, seeds, world/model tables, error constructors
> (API_CONTRACT.md section 3; design D sections 3, 7.2, 14).

## Imports

### Internal (repo files)

- `import hwsg_config` -> [tools/hwsg/hwsg_config.py](../hwsg/hwsg_config.py.md) (line 28, via unique basename)
- `import k4b_decoder` -> [tools/k4b/k4b_decoder.py](../k4b/k4b_decoder.py.md) (line 29, via unique basename)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 30, via unique basename)

### External (third-party)

- none

### Standard library

- `__future__` (lines 8)
- `dataclasses` (lines 10)
- `fractions` (lines 12)
- `pathlib` (lines 13)
- `sys` (lines 11)
- `typing` (lines 14)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 23: `_p` -> not statically determinable
- line 26: `_src` -> `src`

## Imported by

- [tests/hwbm/numcert_common_b.py](../../tests/hwbm/numcert_common_b.py.md) (line 16, import)
- [tests/hwbm/test_b_endtoend.py](../../tests/hwbm/test_b_endtoend.py.md) (line 15, import)
- [tests/hwbm/test_b_lineage.py](../../tests/hwbm/test_b_lineage.py.md) (line 15, import)
- [tests/hwbm/test_b_meter.py](../../tests/hwbm/test_b_meter.py.md) (line 21, import)
- [tests/hwbm/test_b_patching.py](../../tests/hwbm/test_b_patching.py.md) (line 14, import)
- [tests/hwbm/test_b_sealing.py](../../tests/hwbm/test_b_sealing.py.md) (line 15, import)
- [tests/hwbm/test_numcert_b_oracle.py](../../tests/hwbm/test_numcert_b_oracle.py.md) (line 10, import)
- [tests/hwbm/test_numcert_b_ridge_ln.py](../../tests/hwbm/test_numcert_b_ridge_ln.py.md) (line 7, import)
- [tests/hwbm/test_numcert_b_ties.py](../../tests/hwbm/test_numcert_b_ties.py.md) (line 10, import)
- [tools/hwbm/hwbm_carrier.py](hwbm_carrier.py.md) (line 13, import)
- [tools/hwbm/hwbm_decide.py](hwbm_decide.py.md) (line 11, import)
- [tools/hwbm/hwbm_dry.py](hwbm_dry.py.md) (line 15, import)
- [tools/hwbm/hwbm_dry_mem.py](hwbm_dry_mem.py.md) (line 15, import)
- [tools/hwbm/hwbm_estage.py](hwbm_estage.py.md) (line 9, import)
- [tools/hwbm/hwbm_freeze.py](hwbm_freeze.py.md) (line 14, import)
- [tools/hwbm/hwbm_gates.py](hwbm_gates.py.md) (line 18, import)
- [tools/hwbm/hwbm_hwsg_source.py](hwbm_hwsg_source.py.md) (line 14, import)
- [tools/hwbm/hwbm_inference.py](hwbm_inference.py.md) (line 17, import)
- [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 9, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 17, import)
- [tools/hwbm/hwbm_kcr.py](hwbm_kcr.py.md) (line 8, import)
- [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 13, import)
- [tools/hwbm/hwbm_ln.py](hwbm_ln.py.md) (line 9, import)
- [tools/hwbm/hwbm_meter.py](hwbm_meter.py.md) (line 20, import)
- [tools/hwbm/hwbm_numblocks.py](hwbm_numblocks.py.md) (line 8, import)
- [tools/hwbm/hwbm_numbound.py](hwbm_numbound.py.md) (line 19, import)
- [tools/hwbm/hwbm_numcert.py](hwbm_numcert.py.md) (line 18, import)
- [tools/hwbm/hwbm_numties.py](hwbm_numties.py.md) (line 15, import)
- [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 21, import)
- [tools/hwbm/hwbm_placebo.py](hwbm_placebo.py.md) (line 7, import)
- [tools/hwbm/hwbm_probes.py](hwbm_probes.py.md) (line 13, import)
- [tools/hwbm/hwbm_readonly.py](hwbm_readonly.py.md) (line 14, import)
- [tools/hwbm/hwbm_real.py](hwbm_real.py.md) (line 23, import)
- [tools/hwbm/hwbm_real_gates.py](hwbm_real_gates.py.md) (line 9, import)
- [tools/hwbm/hwbm_registry.py](hwbm_registry.py.md) (line 18, import)
- [tools/hwbm/hwbm_release.py](hwbm_release.py.md) (line 13, import)
- [tools/hwbm/hwbm_reportonly.py](hwbm_reportonly.py.md) (line 12, import)
- [tools/hwbm/hwbm_s0.py](hwbm_s0.py.md) (line 21, import)
- [tools/hwbm/hwbm_stage_o.py](hwbm_stage_o.py.md) (line 10, import)
- [tools/hwbm/hwbm_support.py](hwbm_support.py.md) (line 12, import)

## Top-level constants

- `ADEQ`
- `A_RAD_MIN`
- `A_SPEC_MIN`
- `B_END`
- `B_ORC`
- `B_VAL`
- `CFID_MIN`
- `COND_MAX`
- `COV_HIGH`
- `COV_LOW`
- `DELTA`
- `DOSE`
- `DRY_SCOPE`
- `D_MODEL`
- `ENT_MIN`
- `HERE`
- `IDENT_TOL`
- `MASTERS`
- `MEMORY_JOB_CAP`
- `MODE_MIN`
- `M_MARGIN`
- `N_CELLS`
- `N_FOLDS`
- `N_PLACEBO`
- `N_STATES`
- `OUTPUT_CAP`
- `POWER`
- `PRECEDENCE`
- `REF_ROWS`
- `REPO`
- `RESERVATIONS`
- `RIDGE_GRID`
- `ROWS`
- `SCOPE`
- `SIGMA_RATIO_MIN`
- `STATUSES`
- `SUP_FLOOR`
- `SUP_SLACK`
- `TAU0`
- `TEST_RUNGS`
- `_EXTRA_STATUSES`
- `_ORDER`
- `_REGISTERED`
- `_WSTAR_SEEDS`

## Classes and functions

- **function `world_key`** [L93-99]: `def world_key(tag: str) -> str` - The WorldDef.key of a registered world (w* is hwsg_config.W_STAR); hi and w0 are out.
- **class `ModelId`** [L103-107] decorators: @dataclasses.dataclass(frozen=True)
- **function `model_table`** [L113-120]: `def model_table() -> tuple[ModelId, ...]` - The nine step-5000 models: w* 620301-3, lo 620611-3, mid 620621-3 (D section 2).
- **function `seed_for`** [L123-126]: `def seed_for(role: str) -> int`
- **function `hwsus_forbidden`** [L129-139]: `def hwsus_forbidden(token: str) -> bool` - True for names or integers belonging to HWSUS (hwsus-, RES-HWSUS-, 640201-640220,
- **function `fail`** [L142-145]: `def fail(status: str, reason: str) -> NoReturn`

