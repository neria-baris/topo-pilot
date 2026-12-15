# `research/matched-targets-study/summarize.py`

- Source: [research/matched-targets-study/summarize.py](../../../../../research/matched-targets-study/summarize.py)
- Kind: python
- Lines: 80

## Module docstring

> Frozen primary gate plus descriptive metrics. Uses only JSON records.

## Imports

### Internal (repo files)

- `from run import ARMS, SEEDS` -> [research/matched-targets-study/run.py](run.py.md) (line 8, via same directory)

### External (third-party)

- none

### Standard library

- `argparse` (lines 2)
- `csv` (lines 3)
- `json` (lines 4)
- `pathlib` (lines 5)
- `statistics` (lines 6)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/matched-targets-study/verify.py](verify.py.md) (line 11, import)

## Top-level constants

- none

## Classes and functions

- **function `load_rows`** [L11-23]: `def load_rows(path)`
- **function `conclusion`** [L26-45]: `def conclusion(rows)`
- **function `main`** [L48-75]: `def main()`

