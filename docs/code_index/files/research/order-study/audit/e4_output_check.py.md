# `research/order-study/audit/e4_output_check.py`

- Source: [research/order-study/audit/e4_output_check.py](../../../../../../research/order-study/audit/e4_output_check.py)
- Kind: python
- Lines: 120

## Module docstring

> Check circular agreement of stored cylinder-O predictions against the E4 audit.

## Imports

### Internal (repo files)

- none

### External (third-party)

- `numpy` (lines 20)

### Standard library

- `argparse` (lines 13)
- `csv` (lines 14)
- `hashlib` (lines 15)
- `json` (lines 16)
- `pathlib` (lines 17)
- `sys` (lines 18)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/order-study/audit/check_loop.py](check_loop.py.md) (line 18, import)
- [research/order-study/same_cohort.py](../same_cohort.py.md) (line 18, import)

## Top-level constants

- none

## Classes and functions

- **function `load`** [L23-41]: `def load(root, kind, identity, keep)` - Validate canonical content SHA-256 and return only the arrays used.
- **function `ph`** [L44-45]: `def ph(x)`
- **function `softmax`** [L48-51]: `def softmax(logits)`
- **function `agreement`** [L54-57]: `def agreement(v, target)`
- **function `main`** [L60-112]: `def main(root)`

