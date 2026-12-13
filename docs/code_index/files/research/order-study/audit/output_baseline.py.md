# `research/order-study/audit/output_baseline.py`

- Source: [research/order-study/audit/output_baseline.py](../../../../../../research/order-study/audit/output_baseline.py)
- Kind: python
- Lines: 191

## Module docstring

> Exploratory topological pilot audit, closed history cohorts only.

## Imports

### Internal (repo files)

- none

### External (third-party)

- `numpy` (lines 17)
- `torch` (lines 65, 66)

### Standard library

- `argparse` (lines 8)
- `csv` (lines 9)
- `json` (lines 10)
- `os` (lines 11)
- `pathlib` (lines 13)
- `sys` (lines 12)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- none

## Top-level constants

- none

## Classes and functions

- **function `read`** [L20-21]: `def read(path)`
- **function `process`** [L24-40]: `def process(sigma, stay)`
- **function `posterior`** [L43-48]: `def posterior(w, T, E)`
- **function `lookup`** [L51-61]: `def lookup(art, checkpoint)`
- **function `logits`** [L64-87]: `def logits(path, perm, w)`
- **function `phase`** [L90-91]: `def phase(x)`
- **function `audit`** [L94-177]: `def audit(root, oracle_only)`

