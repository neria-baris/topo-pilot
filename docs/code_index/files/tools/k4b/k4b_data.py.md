# `tools/k4b/k4b_data.py`

- Source: [tools/k4b/k4b_data.py](../../../../../tools/k4b/k4b_data.py)
- Kind: python
- Lines: 190

## Module docstring

> K4b process assembly, sampling, sequence IDs, history tables, separation (API.md §2).

## Imports

### Internal (repo files)

- `import c1_data` -> [tools/c1prime/c1_data.py](../c1prime/c1_data.py.md) (line 11, via unique basename)
- `import k4b_config` -> [tools/k4b/k4b_config.py](k4b_config.py.md) (line 12, via same directory)
- `import scores` -> [tools/x4_circle_history/scores.py](../x4_circle_history/scores.py.md) (line 14, via unique basename)
- `from c1_records import C1GateFailure` -> [tools/c1prime/c1_records.py](../c1prime/c1_records.py.md) (line 15, via unique basename)
- `from k4b_config import BLOCK, MODELS, PANEL, PROCESS, SCOPE` -> [tools/k4b/k4b_config.py](k4b_config.py.md) (line 16, via same directory)
- `from topo_pilot.contracts import SeedTree, SequenceLayout` -> [src/topo_pilot/contracts/__init__.py](../../src/topo_pilot/contracts/__init__.py.md) (line 18, via package root)
- `from topo_pilot.dataset import HMMSampler` -> [src/topo_pilot/dataset/__init__.py](../../src/topo_pilot/dataset/__init__.py.md) (line 19, via package root)
- `from topo_pilot.dataset.checks import check_disjoint, make_sequence_ids, process_code` -> [src/topo_pilot/dataset/checks.py](../../src/topo_pilot/dataset/checks.py.md) (line 20, via package root)
- `import inputs` -> [tools/x4_oracle_profile/inputs.py](../x4_oracle_profile/inputs.py.md) (line 38, via unique basename) (inside a function)
- `import oracle_profile` -> [tools/x4_oracle_profile/oracle_profile.py](../x4_oracle_profile/oracle_profile.py.md) (line 39, via unique basename) (inside a function)
- `import c1_model` -> [tools/c1prime/c1_model.py](../c1prime/c1_model.py.md) (line 100, via unique basename) (inside a function)

### External (third-party)

- `numpy` (lines 13)

### Standard library

- `__future__` (lines 7)
- `collections` (lines 9)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwsb/test_b_registry.py](../../tests/hwsb/test_b_registry.py.md) (line 26, import)
- [tests/hwsc/test_b_binding.py](../../tests/hwsc/test_b_binding.py.md) (line 170, import)
- [tests/hwsc/test_b_binding.py](../../tests/hwsc/test_b_binding.py.md) (line 225, import)
- [tests/hwsc/test_b_binding.py](../../tests/hwsc/test_b_binding.py.md) (line 336, import)
- [tests/hwsc/test_b_binding.py](../../tests/hwsc/test_b_binding.py.md) (line 360, import)
- [tests/hwsc/test_b_registry.py](../../tests/hwsc/test_b_registry.py.md) (line 32, import)
- [tests/hwsc/test_b_registry2.py](../../tests/hwsc/test_b_registry2.py.md) (line 29, import)
- [tests/hwsc/test_b_streams.py](../../tests/hwsc/test_b_streams.py.md) (line 29, import)
- [tests/hwsd/test_b_binding.py](../../tests/hwsd/test_b_binding.py.md) (line 23, import)
- [tests/hwsd/test_b_util.py](../../tests/hwsd/test_b_util.py.md) (line 35, import)
- [tests/hwsg/test_b_binding.py](../../tests/hwsg/test_b_binding.py.md) (line 48, dynamic)
- [tests/hwsg/test_b_registry.py](../../tests/hwsg/test_b_registry.py.md) (line 27, dynamic)
- [tests/hwsg/test_r0259_e2_context.py](../../tests/hwsg/test_r0259_e2_context.py.md) (line 69, dynamic)
- [tests/hwsu/test_b_of_driver.py](../../tests/hwsu/test_b_of_driver.py.md) (line 25, import)
- [tests/hwsu/test_b_of_obligation.py](../../tests/hwsu/test_b_of_obligation.py.md) (line 25, import)
- [tests/hwsu/test_b_of_registry.py](../../tests/hwsu/test_b_of_registry.py.md) (line 25, import)
- [tests/hwsu/test_b_of_streams.py](../../tests/hwsu/test_b_of_streams.py.md) (line 19, import)
- [tests/hwsu/test_b_u2_hwsd.py](../../tests/hwsu/test_b_u2_hwsd.py.md) (line 22, import)
- [tests/hwsu/test_b_u2_registry.py](../../tests/hwsu/test_b_u2_registry.py.md) (line 22, import)
- [tests/k4b/test_b_data.py](../../tests/k4b/test_b_data.py.md) (line 23, import)
- [tools/c2_readout/c2_registry.py](../c2_readout/c2_registry.py.md) (line 24, import)
- [tools/hwbm/hwbm_real.py](../hwbm/hwbm_real.py.md) (line 223, import)
- [tools/hwbm/hwbm_real.py](../hwbm/hwbm_real.py.md) (line 291, import)
- [tools/hwsb/hwsb_gates.py](../hwsb/hwsb_gates.py.md) (line 265, import)
- [tools/hwsc/hwsc_data.py](../hwsc/hwsc_data.py.md) (line 16, import)
- [tools/hwsc/hwsc_jobs.py](../hwsc/hwsc_jobs.py.md) (line 18, import)
- [tools/hwsc/hwsc_known.py](../hwsc/hwsc_known.py.md) (line 24, import)
- [tools/hwsd/hwsd_data.py](../hwsd/hwsd_data.py.md) (line 21, import)
- [tools/hwsd/hwsd_dry3.py](../hwsd/hwsd_dry3.py.md) (line 26, import)
- [tools/hwsd/hwsd_known2.py](../hwsd/hwsd_known2.py.md) (line 21, import)
- [tools/hwsd/hwsd_score.py](../hwsd/hwsd_score.py.md) (line 19, import)
- [tools/hwsg/hwsg_jobs.py](../hwsg/hwsg_jobs.py.md) (line 25, import)
- [tools/hwsu/hwsu_of.py](../hwsu/hwsu_of.py.md) (line 23, import)
- [tools/hwsu/hwsu_pairs.py](../hwsu/hwsu_pairs.py.md) (line 9, import)
- [tools/hwsu/u2/hwsu_dry2d.py](../hwsu/u2/hwsu_dry2d.py.md) (line 22, import)
- [tools/hwsu/u2/hwsu_gates.py](../hwsu/u2/hwsu_gates.py.md) (line 30, import)
- [tools/hwsu/u2/hwsu_registry.py](../hwsu/u2/hwsu_registry.py.md) (line 26, import)
- [tools/hwsu/u2/hwsu_regsrc.py](../hwsu/u2/hwsu_regsrc.py.md) (line 18, import)
- [tools/k4b/k4b_driver.py](k4b_driver.py.md) (line 18, import)
- [tools/k4b/k4b_fresh.py](k4b_fresh.py.md) (line 18, import)

## Top-level constants

- `IDENTITY`
- `INCOMPLETE`
- `LINEAGE`
- `PREDICATES`
- `PREDICATE_REASON`

## Classes and functions

- **function `_int_map`** [L28-33]: `def _int_map(d, what) -> dict`
- **function `load_process`** [L36-71]: `def load_process(cfg=None) -> dict` - inputs.load_process, re-keyed by int seed; perms and canonical emissions checked.
- **function `history_generator`** [L74-75]: `def history_generator(split, block) -> np.random.Generator`
- **function `sequence_ids`** [L78-80]: `def sequence_ids(split, block) -> np.ndarray`
- **function `sample_block`** [L83-92]: `def sample_block(T, E_canon, pi, split, block) -> tuple` - One HMMSampler.sample(3072, rng) call; w33 and the states dropped; rows sorted by id.
- **function `named_from_canonical`** [L95-96]: `def named_from_canonical(canon32, perm) -> np.ndarray`
- **function `model_inputs`** [L99-102]: `def model_inputs(canon32, perm)`
- **function `digests`** [L105-106]: `def digests(canon32) -> list`
- **function `lowest_rows`** [L109-110]: `def lowest_rows(seq_ids, n=PANEL) -> np.ndarray`
- **function `duplicates`** [L113-122]: `def duplicates(canon32) -> dict` - Counted by digest, never removed. n_duplicate_rows = n_rows - n_unique (API §13 item 24).
- **function `history_table`** [L125-147]: `def history_table(canon32, seq_ids, split, block) -> dict` - Rows in ascending sequence_id; landmarks (cal, val), ref rows and decoder panels (cal).
- **function `separation_cal_val`** [L150-151]: `def separation_cal_val(U_cal, U_val, reg1) -> dict`
- **function `separation_fresh`** [L154-157]: `def separation_fresh(U_test, reg2) -> dict`
- **function `seq_disjoint`** [L160-175]: `def seq_disjoint(blocks, frozen_union, frozen_ranges=()) -> dict`
- **function `sealed_d2a_predicate`** [L178-180]: `def sealed_d2a_predicate(canon32) -> np.ndarray` - True where all 32 symbols lie in {0,...,4} (the sealed D-2a alphabet, §3.4 e).
- **function `predicate_check`** [L186-190]: `def predicate_check(canon32, predicates) -> dict`

