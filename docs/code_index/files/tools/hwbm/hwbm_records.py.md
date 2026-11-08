# `tools/hwbm/hwbm_records.py`

- Source: [tools/hwbm/hwbm_records.py](../../../../../tools/hwbm/hwbm_records.py)
- Kind: python
- Lines: 65

## Module docstring

> HWBM stage records: the stage context, atomic JSON, hashes, stage directory and the gate log
> (split out of hwbm_jobs to keep every module within 400 lines; no behaviour change).

## Imports

### Internal (repo files)

- none

### External (third-party)

- none

### Standard library

- `__future__` (lines 4)
- `dataclasses` (lines 6)
- `datetime` (lines 11)
- `hashlib` (lines 7)
- `json` (lines 8)
- `os` (lines 9)
- `pathlib` (lines 12)
- `time` (lines 10)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_estage.py](hwbm_estage.py.md) (line 25, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 38, import)
- [tools/hwbm/hwbm_stage_o.py](hwbm_stage_o.py.md) (line 21, import)

## Top-level constants

- none

## Classes and functions

- **class `StageContext`** [L16-26] decorators: @dataclasses.dataclass(frozen=True)
- **function `_now`** [L29-30]: `def _now() -> str`
- **function `atomic_json`** [L33-36]: `def atomic_json(path: Path, obj) -> None`
- **function `sha256_file`** [L39-40]: `def sha256_file(p: Path) -> str`
- **function `stage_dir`** [L43-45]: `def stage_dir(ctx: StageContext) -> Path`
- **class `Gates`** [L48-65] - One gates.jsonl line per gate (append, flushed at once).
- **method `Gates.__init__`** [L51-53]: `def __init__(self, ctx: StageContext, out: Path)`
- **method `Gates.add`** [L55-65]: `def add(self, gate, status='PASS', outcome=None, world=None, model=None, scope='all', values=None, inputs=None)`

