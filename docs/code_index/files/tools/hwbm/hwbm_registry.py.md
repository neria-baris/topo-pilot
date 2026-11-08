# `tools/hwbm/hwbm_registry.py`

- Source: [tools/hwbm/hwbm_registry.py](../../../../../tools/hwbm/hwbm_registry.py)
- Kind: python
- Lines: 332

## Module docstring

> HWBM registry adapter: own-draw projection, the frozen folder inventory, the sources override
> for hwsg_registry.build, separation checks and the namespace search (API_CONTRACT.md section 15;
> design D section 12). The registry never opens sealed/, payload.npz or state.pt; path-opening
> goes through hwsg_config.guard/read_json/read_bytes.

## Imports

### Internal (repo files)

- `import hwbm_config` -> [tools/hwbm/hwbm_config.py](hwbm_config.py.md) (line 18, via same directory)
- `import hwbm_hwsg_source` -> [tools/hwbm/hwbm_hwsg_source.py](hwbm_hwsg_source.py.md) (line 21, via same directory)
- `import hwsc_config` -> [tools/hwsc/hwsc_config.py](../hwsc/hwsc_config.py.md) (line 22, via unique basename)
- `import hwsc_data` -> [tools/hwsc/hwsc_data.py](../hwsc/hwsc_data.py.md) (line 23, via unique basename)
- `import hwsc_registry` -> [tools/hwsc/hwsc_registry.py](../hwsc/hwsc_registry.py.md) (line 24, via unique basename)
- `import hwsg_config` -> [tools/hwsg/hwsg_config.py](../hwsg/hwsg_config.py.md) (line 25, via unique basename)
- `import hwsg_registry` -> [tools/hwsg/hwsg_registry.py](../hwsg/hwsg_registry.py.md) (line 26, via unique basename)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 28, via unique basename)
- `from topo_pilot.contracts import SeedTree, SequenceLayout` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 30, via package root)
- `from topo_pilot.dataset import HMMSampler` -> [src/topo_pilot/dataset/__init__.py](../../src/topo_pilot/dataset/__init__.py.md) (line 31, via package root)

### External (third-party)

- `numpy` (lines 27)

### Standard library

- `__future__` (lines 7)
- `collections` (lines 14)
- `hashlib` (lines 9)
- `itertools` (lines 15)
- `json` (lines 10)
- `os` (lines 11)
- `pathlib` (lines 16)
- `re` (lines 12)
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

- [tests/hwbm/test_b_lineage.py](../../tests/hwbm/test_b_lineage.py.md) (line 16, import)
- [tools/hwbm/hwbm_dry.py](hwbm_dry.py.md) (line 23, import)
- [tools/hwbm/hwbm_gates.py](hwbm_gates.py.md) (line 22, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 27, import)
- [tools/hwbm/hwbm_jobs.py](hwbm_jobs.py.md) (line 46, import)
- [tools/hwbm/hwbm_real.py](hwbm_real.py.md) (line 28, import)
- [tools/hwbm/hwbm_real_gates.py](hwbm_real_gates.py.md) (line 13, import)
- [tools/hwbm/hwbm_stage_o.py](hwbm_stage_o.py.md) (line 19, import)

## Top-level constants

- `ARCHIVE`
- `INCOMPLETE`
- `INVENTORY_PATH`
- `LINEAGE`
- `ROLES`
- `STORE_NAME`
- `TEXT_SUFFIXES`
- `VERSIONS`
- `_REG_DIGESTS`

## Classes and functions

- **function `own_draw`** [L43-48]: `def own_draw(path) -> bool` - .../hwbm-store/worlds/<w>/stages/S3|S7/HIST_*.npz (copy of the hwsg_config._own_draw
- **function `certificate_inv`** [L51-60]: `def certificate_inv(inv: dict) -> dict` - The inventory without the own store's E1/E2 draw tables (hwsg_config.certificate_inv
- **function `own_store_class`** [L66-80]: `def own_store_class(path) -> str | None` - What an array under hwbm-store is: a draw table (own_draw), a registry digest file
- **function `inventory_own`** [L83-102]: `def inventory_own(root, readers) -> dict` - hwsg_registry.inventory_g with hwbm-store treated as this study's own store: its violation
- **function `_top_names`** [L105-106]: `def _top_names(p: Path) -> list`
- **function `inventory_table`** [L109-111]: `def inventory_table(root: Path) -> dict` - Contract form: the frozen table and the topo-scratch location are module constants.
- **function `inventory_check`** [L114-135]: `def inventory_check(root: Path, scratch: Path, table_path: Path) -> dict` - Every top-level folder of root and of topo-scratch must be covered by name in the frozen
- **function `source_archive`** [L138-148]: `def source_archive(archive: Path) -> dict` - Digests of history arrays under topo-archive through the inherited token reader.
- **function `hwbm_sources`** [L151-178]: `def hwbm_sources(root, scratch, worlds) -> dict` - The sources_fn override for hwsg_registry.build: hwsg-store through hwbm_hwsg_source
- **function `build_registry`** [L181-194]: `def build_registry(version: str, out_dir, root, scratch, worlds, extra=None) -> dict`
- **function `_digest_set`** [L197-200]: `def _digest_set(t) -> tuple`
- **function `separation`** [L203-215]: `def separation(reg, tables_by_world: dict) -> dict` - hwsg_registry.separation_g plus the within-HWBM disjointness of the roles of each world
- **function `_rel_exclude`** [L218-226]: `def _rel_exclude(root: Path, e) -> str` - An excluded path is given relative to tree_root or absolute (then made relative).
- **function `namespace_search`** [L229-254]: `def namespace_search(tree_root: Path, tokens: Iterable[str], exclude: Iterable[str]) -> list` - Whole-token search of tools, src and tests under tree_root (not .git, not the public
- **function `gate_s0`** [L258-264]: `def gate_s0(freeze: dict, request: dict) -> dict`
- **function `gate_pf`** [L267-274]: `def gate_pf(paths: dict) -> dict`
- **function `t_pre`** [L277-281]: `def t_pre(fn, rows512) -> dict`
- **function `archive_stale_lock`** [L284-306]: `def archive_stale_lock(store: Path, name: str, attested_by: str, reason: str) -> Path` - G0 stale-lock attestation (D 8.1): move <store>/<name> (a RUN.lock or OPERATION_ACTIVE.json
- **function `end_gate`** [L309-313]: `def end_gate(endpoint: dict) -> dict`
- **function `world_process`** [L316-317]: `def world_process(tag: str) -> tuple`
- **function `data_generator`** [L320-321]: `def data_generator(split, world_key, role, block) -> np.random.Generator`
- **function `sample_role`** [L324-332]: `def sample_role(T, E_canon, pi, tag: str, role: str, n: int, block: int = 0) -> tuple` - One HMMSampler.sample on the role stream; rows in ascending sequence-ID order.

