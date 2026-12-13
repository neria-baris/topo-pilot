# `tools/hwbm/hwbm_intervention.py`

- Source: [tools/hwbm/hwbm_intervention.py](../../../../../tools/hwbm/hwbm_intervention.py)
- Kind: python
- Lines: 124

## Module docstring

> HWBM intervention: doses, oracle reference, eligibility, A_rad, entropy agreement, mode
> retention, placebo effects, phase arm and the patch wrapper (API_CONTRACT.md section 9; D 6.4).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 9, via same directory)
- `import c2_model` -> [tools/c2_readout/c2_model.py](../c2_readout/c2_model.py.md) (line 12, via unique basename)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 13, via same directory)
- `import hws_oracle` -> [tools/hws/hws_oracle.py](../hws/hws_oracle.py.md) (line 14, via unique basename)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 16, via unique basename)
- `import hwbm_numties` -> [tools/hwbm/hwbm_numties.py](hwbm_numties.py.md) (line 57, via same directory) (inside a function)
- `import hwbm_numties` -> [tools/hwbm/hwbm_numties.py](hwbm_numties.py.md) (line 81, via same directory) (inside a function)
- `import hwbm_numties` -> [tools/hwbm/hwbm_numties.py](hwbm_numties.py.md) (line 89, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 15)

### Standard library

- `__future__` (lines 7)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_b_patching.py](../../tests/hwbm/test_b_patching.py.md) (line 16, import)
- [tests/hwbm/test_numcert_b.py](../../tests/hwbm/test_numcert_b.py.md) (line 10, import)
- [tests/hwbm/test_numcert_b_ties.py](../../tests/hwbm/test_numcert_b_ties.py.md) (line 12, import)
- [tools/hwbm/hwbm_estage.py](hwbm_estage.py.md) (line 16, import)
- [tools/hwbm/hwbm_gates.py](hwbm_gates.py.md) (line 259, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 24, import)
- [tools/hwbm/hwbm_kcr.py](hwbm_kcr.py.md) (line 14, import)
- [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 20, import)
- [tools/hwbm/hwbm_numcert.py](hwbm_numcert.py.md) (line 22, import)
- [tools/hwbm/hwbm_stage_o.py](hwbm_stage_o.py.md) (line 16, import)
- [tools/hwbm/hwbm_support.py](hwbm_support.py.md) (line 72, import)
- [tools/hwbm/hwbm_support.py](hwbm_support.py.md) (line 112, import)

## Top-level constants

- `NUM`

## Classes and functions

- **function `dose_states`** [L21-34]: `def dose_states(a, a0, B1, c, dose: float) -> tuple[np.ndarray, np.ndarray]` - a_pm = a +- dose * (c B1^T); asserts B1^+ (a_pm - a0) = (1 +- dose) c and a_perp fixed.
- **function `oracle_reference`** [L37-46]: `def oracle_reference(b: np.ndarray, T, E, s_plus: float, s_minus: float) -> dict`
- **function `_unique_mode`** [L49-51]: `def _unique_mode(q: np.ndarray) -> tuple[np.ndarray, np.ndarray]`
- **function `eligibility`** [L54-60]: `def eligibility(q_plus, q_nat, q_minus, kappa, feasible) -> np.ndarray` - Entropy order, unique common mode, kappa > TAU0, decided in the certified tie band
- **function `coverage`** [L63-64]: `def coverage(mask: np.ndarray) -> float`
- **function `a_rad`** [L67-73]: `def a_rad(p_plus, p_minus, q_plus, q_minus, mask) -> float`
- **function `_ent`** [L76-77]: `def _ent(*ps)`
- **function `entropy_agreement`** [L80-85]: `def entropy_agreement(p_plus, p_nat, p_minus, mask, dlogit=None) -> float`
- **function `mode_retention`** [L88-93]: `def mode_retention(p_plus, p_nat, p_minus, mask, dlogit=None) -> float`
- **function `placebo_effects`** [L96-102]: `def placebo_effects(p_pl_plus, p_pl_minus, d, mask) -> np.ndarray` - A_p for p = 1..32 on the primary E; d = q_plus - q_minus [n, 36].
- **function `phase_arm`** [L105-114]: `def phase_arm(a, a0, B1, c, dose: float) -> tuple[np.ndarray, np.ndarray]` - Report-only: rotate c by t = 2 arcsin(dose/2) (chord = dose * |c|); returns the states
- **function `patched_logits_at`** [L117-124]: `def patched_logits_at(model64, inputs, site, rep, policy, kind) -> np.ndarray`

