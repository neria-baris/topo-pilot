# `research/order-study/standalone/oracle.py`

- Source: [research/order-study/standalone/oracle.py](../../../../../../research/order-study/standalone/oracle.py)
- Kind: python
- Lines: 139

## Module docstring

> Stationary slow-walk cylinder, exact next-symbol oracle, and recency control.

## Imports

### Internal (repo files)

- none

### External (third-party)

- `numpy` (lines 5)

### Standard library

- `itertools` (lines 3)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/order-study/checkpoints.py](../checkpoints.py.md) (line 17, import)
- [research/order-study/ipf_check.py](../ipf_check.py.md) (line 74, import)
- [research/order-study/matched.py](../matched.py.md) (line 17, import)
- [research/order-study/standalone/ablation_scale.py](ablation_scale.py.md) (line 9, import)
- [research/order-study/standalone/diagnostics.py](diagnostics.py.md) (line 9, import)
- [research/order-study/standalone/experiment.py](experiment.py.md) (line 11, import)
- [research/order-study/standalone/integrity.py](integrity.py.md) (line 6, import)
- [research/order-study/standalone/measure.py](measure.py.md) (line 3, import)
- [research/order-study/standalone/network.py](network.py.md) (line 6, import)
- [research/order-study/standalone/prepare.py](prepare.py.md) (line 11, import)
- [research/order-study/standalone/replay_holdout.py](replay_holdout.py.md) (line 10, import)
- [research/order-study/standalone/test_oracle.py](test_oracle.py.md) (line 8, import)

## Top-level constants

- `BLOCK`
- `CENTERS`
- `LENGTH`
- `ORDERS`
- `SIDE`
- `STATES`
- `STEP`
- `SYMBOLS`

## Classes and functions

- **function `process`** [L18-34]: `def process()` - Return transition and emission matrices in canonical state/symbol order.
- **function `draw`** [L37-56]: `def draw(n, seed)` - Draw independent length-32 histories with a PCG64 stream and stationary starts.
- **function `_histories`** [L59-65]: `def _histories(h)`
- **function `expand`** [L68-73]: `def expand(h)` - Expand histories over all 24 lexicographic permutations of block indices.
- **function `_advance`** [L76-86]: `def _advance(mass, stay)` - Apply the transition stencil to a batch of arbitrary state masses.
- **function `_branch_plan`** [L89-95]: `def _branch_plan()` - Map each lexicographic block prefix to its parent and appended index.
- **function `evaluate`** [L98-130]: `def evaluate(h)` - Return log next-symbol probabilities and conditional weights for labeled orders.
- **function `recency`** [L133-139]: `def recency(h)` - Return joint logits using the unit phase of a 0.75-decay circular mean.

