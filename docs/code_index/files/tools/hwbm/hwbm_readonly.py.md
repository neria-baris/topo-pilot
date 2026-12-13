# `tools/hwbm/hwbm_readonly.py`

- Source: [tools/hwbm/hwbm_readonly.py](../../../../../tools/hwbm/hwbm_readonly.py)
- Kind: python
- Lines: 55

## Module docstring

> Read-only content-address check of the parent worlds (job 0280, ruling 0278 (2)).

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 14, via same directory)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 17, via unique basename)
- `from topo_pilot.contracts import ArtifactBackend, ArtifactStore, LocalFSBackend, StageFailure` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 19, via package root)

### External (third-party)

- none

### Standard library

- `__future__` (lines 10)
- `pathlib` (lines 12)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tools/hwbm/hwbm_real.py](hwbm_real.py.md) (line 27, import)

## Top-level constants

- `IDENTITY`

## Classes and functions

- **class `ReadOnlyBackend(ArtifactBackend)`** [L24-40] - Delegates get/exists/list; put is refused.
- **method `ReadOnlyBackend.__init__`** [L27-28]: `def __init__(self, inner: ArtifactBackend)`
- **method `ReadOnlyBackend.put`** [L30-31]: `def put(self, key: str, data: bytes) -> None`
- **method `ReadOnlyBackend.get`** [L33-34]: `def get(self, key: str) -> bytes`
- **method `ReadOnlyBackend.exists`** [L36-37]: `def exists(self, key: str) -> bool`
- **method `ReadOnlyBackend.list`** [L39-40]: `def list(self, prefix: str) -> list[str]`
- **function `readonly_store`** [L43-45]: `def readonly_store(wdir) -> ArtifactStore` - The parent world's artifact store, opened read-only (no directory is created).
- **function `check_process`** [L48-55]: `def check_process(builder, store, *args, **kw)` - Run a process builder on a read-only store: every spec must already exist with the content

