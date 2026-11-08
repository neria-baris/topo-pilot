# `tools/hwbm/hwbm_decide.py`

- Source: [tools/hwbm/hwbm_decide.py](../../../../../tools/hwbm/hwbm_decide.py)
- Kind: python
- Lines: 315

## Module docstring

> HWBM decisions: form preference, the per-model outcome vector, precedence, failure scope, world
> and cross-world claims, the causal sentence and the oracle gates (API_CONTRACT.md section 13;
> design D sections 8.1, 9, 13). Pure classifiers over interval records; no I/O.

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 11, via same directory)
- `import hwbm_estimands` -> [tools/hwbm/hwbm_estimands.py](hwbm_estimands.py.md) (line 14, via same directory)

### External (third-party)

- `numpy` (lines 15)

### Standard library

- `__future__` (lines 9)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_b_patching.py](../../tests/hwbm/test_b_patching.py.md) (line 15, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 20, import)
- [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 17, import)
- [tools/hwbm/hwbm_stage_o.py](hwbm_stage_o.py.md) (line 13, import)

## Top-level constants

- `FLAG_NAMES`
- `P1_FAILED`
- `TIER_HIGH`
- `TIER_LOW`
- `_ALL`
- `_HARD`
- `_WORLD`

## Classes and functions

- **function `_bd`** [L24-26]: `def _bd(stats: dict, name: str, which: str) -> float`
- **function `_lo`** [L29-30]: `def _lo(stats, name, thr) -> bool`
- **function `_up`** [L33-34]: `def _up(stats, name, thr) -> bool`
- **function `form_preference`** [L37-44]: `def form_preference(stats: dict, o4_ok: bool, M: float) -> str`
- **function `apply_precedence`** [L47-53]: `def apply_precedence(gate_outcomes: list) -> str | None` - The first outcome of the D 13 precedence list present in `gate_outcomes` (None if none).
- **function `failure_scope`** [L60-81]: `def failure_scope(failure: str, model, world) -> set` - Affected scope per the D 8.1 table: "all", "world:<tag>", "model:<id>", "family:<name>".
- **function `_positive_below`** [L84-91]: `def _positive_below(stats: dict, M: float) -> list`
- **function `positive_below_margin_sentence`** [L94-101]: `def positive_below_margin_sentence(name: str, upper_below: bool) -> str`
- **function `_response`** [L104-129]: `def _response(stats: dict, g: dict) -> tuple`
- **function `failed_record`** [L139-142]: `def failed_record(world, model, cause) -> dict` - Outcome record of a model E1 never reached (job 0315 H-2): FAILED in world claims.
- **function `p1_disabled`** [L148-159]: `def p1_disabled(n_f: dict) -> tuple` - (families, {family: cause}) a P1 ladder leaves report-only (design 7.3): UNDERPOWERED or
- **function `_dis_cause`** [L162-164]: `def _dis_cause(g: dict) -> str`
- **function `classify_model`** [L167-241]: `def classify_model(stats: dict, gates: dict, o_gates: dict, margins: dict) -> dict` - D 13 per-model vector. gates: {"outcomes": [..], "CFID", "SUP", "max_placebo",
- **function `_entry`** [L245-250]: `def _entry(rec, key)`
- **function `world_claim`** [L253-272]: `def world_claim(per_model: list, key: str) -> dict` - 3/3 equal entries give CLAIM, 2/3 MAJORITY_IN_WORLD, otherwise NONE; a failed model
- **function `cross_world`** [L275-286]: `def cross_world(world_claims: dict, key: str) -> dict` - ALL_THREE_WORLDS needs a CLAIM with one value in all three worlds; w* plus one other is
- **function `causal_sentence`** [L289-298]: `def causal_sentence(coverage_lower: float, coverage_point: float) -> str | None`
- **function `oracle_gates`** [L301-315]: `def oracle_gates(o_stats: dict, margins: dict) -> dict` - O-2..O-6 from stage-O statistics: lower Omega_2, Omega_3 > 2M; S_1..S_3 > 2M; H_k > 2M and

