# `tools/hwbm/hwbm_real_gates.py`

- Source: [tools/hwbm/hwbm_real_gates.py](../../../../../tools/hwbm/hwbm_real_gates.py)
- Kind: python
- Lines: 146

## Module docstring

> Real-root adapters of the HWBM gate chain (job 0280): bind the pure gate functions of hwbm_gates
> to the RealEnv of hwbm_real and expose them as `env["gates"]`. Nothing is read at construction;
> parent-store files are read only when a gate runs, through the guarded readers of hwbm_real.

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 9, via same directory)
- `import hwbm_gates` -> [tools/hwbm/hwbm_gates.py](hwbm_gates.py.md) (line 12, via same directory)
- `import hwbm_registry` -> [tools/hwbm/hwbm_registry.py](hwbm_registry.py.md) (line 13, via same directory)
- `import hwbm_release` -> [tools/hwbm/hwbm_release.py](hwbm_release.py.md) (line 14, via same directory)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 16, via unique basename)
- `from topo_pilot.contracts import SeedTree` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 18, via package root)
- `import hws_exact` -> [tools/hws/hws_exact.py](../hws/hws_exact.py.md) (line 34, via unique basename) (inside a function)
- `import hwbm_known` -> [tools/hwbm/hwbm_known.py](hwbm_known.py.md) (line 91, via same directory) (inside a function)

### External (third-party)

- `numpy` (lines 15)

### Standard library

- `__future__` (lines 5)
- `json` (lines 7)
- `os` (lines 135)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_real.py](hwbm_real.py.md) (line 342, import)

## Top-level constants

- `PARENTS`

## Classes and functions

- **class `RealGates`** [L23-145]
- **method `RealGates.__init__`** [L24-27]: `def __init__(self, env)`
- **method `RealGates._table`** [L30-31]: `def _table(self, tag, role, n)`
- **method `RealGates._p_d2a`** [L33-37]: `def _p_d2a(self, tag) -> float`
- **method `RealGates.o_record`** [L39-42]: `def o_record(self, tag) -> dict`
- **method `RealGates.load_registry`** [L44-47]: `def load_registry(self, which)` - The registry named by the release (`kreg1` / `kreg2`): path and sha256 from the
- **method `RealGates.g0`** [L50-55]: `def g0(self)`
- **method `RealGates.h1`** [L57-60]: `def h1(self, tag)`
- **method `RealGates.h2`** [L62-69]: `def h2(self, tag, rows)`
- **method `RealGates.orc`** [L71-76]: `def orc(self, tag, rows)`
- **method `RealGates.cf`** [L78-86]: `def cf(self, tag, k, sets)`
- **method `RealGates.kc_r`** [L88-111]: `def kc_r(self, tag, k, carrier, head, sets=None)` - KR1, KR2 on the real model; KR3 (design 11) on the CAL/VAL row sets: pass/fail in the
- **method `RealGates.h2f`** [L114-119]: `def h2f(self, tag, n)`
- **method `RealGates.t_pre`** [L121-131]: `def t_pre(self, tag, k, tst, rows_val)`
- **method `RealGates.rel`** [L134-139]: `def rel(self)`
- **method `RealGates.table`** [L141-145]: `def table(self) -> dict`

