# `tools/hwbm/hwbm_gates.py`

- Source: [tools/hwbm/hwbm_gates.py](../../../../../tools/hwbm/hwbm_gates.py)
- Kind: python
- Lines: 257

## Module docstring

> HWBM gate chain (job 0280; design D section 14, gate table lines 141-163, job order line 255).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 17, via same directory)
- `import hwbm_oracle` -> [tools/hwbm/hwbm_oracle.py](hwbm_oracle.py.md) (line 20, via same directory)
- `import hwbm_registry` -> [tools/hwbm/hwbm_registry.py](hwbm_registry.py.md) (line 21, via same directory)
- `import hwbm_release` -> [tools/hwbm/hwbm_release.py](hwbm_release.py.md) (line 22, via same directory)
- `import hwbm_support` -> [tools/hwbm/hwbm_support.py](hwbm_support.py.md) (line 23, via same directory)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 25, via unique basename)
- `import c1_oracle` -> [tools/c1prime/c1_oracle.py](../c1prime/c1_oracle.py.md) (line 149, via unique basename) (inside a function)
- `import k4b_cert` -> [tools/k4b/k4b_cert.py](../k4b/k4b_cert.py.md) (line 192, via unique basename) (inside a function)
- `import k4b_scores` -> [tools/k4b/k4b_scores.py](../k4b/k4b_scores.py.md) (line 193, via unique basename) (inside a function)
- `import hwbm_carrier` -> [tools/hwbm/hwbm_carrier.py](hwbm_carrier.py.md) (line 214, via same directory) (inside a function)
- `import hwbm_intervention` -> [tools/hwbm/hwbm_intervention.py](hwbm_intervention.py.md) (line 226, via same directory) (inside a function)
- `import hwbm_placebo` -> [tools/hwbm/hwbm_placebo.py](hwbm_placebo.py.md) (line 227, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 24)

### Standard library

- `__future__` (lines 9)
- `fractions` (lines 14)
- `hashlib` (lines 11)
- `json` (lines 12)
- `pathlib` (lines 15)
- `time` (lines 13)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 23, import)
- [tools/hwbm/hwbm_real_gates.py](hwbm_real_gates.py.md) (line 12, import)

## Top-level constants

- `E1_ORDER`
- `E2_ORDER`
- `EXT_CAP`
- `MISSING`
- `REAL_E1`
- `REAL_E2`
- `REF_ROWS`
- `RISK_CAP`
- `SCOPE`

## Classes and functions

- **function `require`** [L41-49]: `def require(ctx, env, log, names) -> None` - Real env: every named gate must be wired before any work starts, else FAIL_TECHNICAL.
- **function `run`** [L52-70]: `def run(ctx, env, log, name, *args, world=None, model=None, **kw)` - Run gate `name` and write its gates.jsonl line (PASS, or FAIL with the status). A dry env
- **function `_sha`** [L74-75]: `def _sha(p) -> str`
- **function `live_locks`** [L78-92]: `def live_locks(stores) -> list` - RUN.lock present, or OPERATION_ACTIVE.json not {"state": "idle"} (or unreadable).
- **function `g0`** [L95-116]: `def g0(release: dict, stores, hits, attempt_suffix=None) -> dict` - AUTHORITY: release schema hwbm-release-v1; addenda 25, 26, 43, 44, 47 by sha256; FREEZE;
- **function `lineage`** [L120-133]: `def lineage(registry, tables_by_world: dict, p_d2a: dict) -> dict` - H2 / H2F: tables (canon, ids) or HIST-form disjoint from `registry` and from each other
- **function `maps_sha256`** [L137-143]: `def maps_sha256() -> str` - Digest of the oracle index maps (circular and axial cell of each state, unit circle).
- **function `decimal_reference_q`** [L146-153]: `def decimal_reference_q(T, E, pi, canon, k: int = REF_ROWS) -> np.ndarray` - Decimal (80 digits, c1_oracle.decimal_reference, exact Decimal(float) inputs) predictive
- **function `oracle_with_reference`** [L156-158]: `def oracle_with_reference(T, E, pi, canon) -> tuple` - (q for all rows, Decimal reference q for the first REF_ROWS rows).
- **function `orc_gate`** [L161-173]: `def orc_gate(rows: dict, record_maps) -> dict` - ORC: maps bound to the O record, stochastic sums <= 1e-12 on every row, Decimal reference
- **function `t_pre_gate`** [L176-181]: `def t_pre_gate(rows: dict, record_maps, fn, rows512) -> dict` - T-PRE: oracle on all TEST rows and frozen maps bound (ORC form), then the bitwise
- **function `extension_certificate`** [L185-209]: `def extension_certificate(raw: dict, canon, ext, k4b_scores=None, k4b_cert=None, cache=None) -> dict` - The CF extension certificate: the frozen k4b row bounds (Fraction references and
- **function `cr_gate`** [L212-219]: `def cr_gate(carrier, a_val) -> dict` - CR: cond <= 1e8, sigma ratio >= 1e-6 (re-checked), carrier identities <= 1e-10 on VAL.
- **function `sup_e1`** [L223-240]: `def sup_e1(proc: dict, key: str, k, cal: dict, val: dict, carrier) -> dict` - SUP at resid_post_3 on VAL, per arm, from states only. A dose arm outside the N2 support
- **function `rel_gate`** [L243-257]: `def rel_gate(release: dict, worker_session: str, reg2_sha: str, live_session=None) -> dict` - REL: coordinator ACCEPT; the release binds N* (a TEST rung), the REG2 sha256 and the worker

