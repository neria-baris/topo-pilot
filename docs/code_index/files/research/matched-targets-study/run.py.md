# `research/matched-targets-study/run.py`

- Source: [research/matched-targets-study/run.py](../../../../../research/matched-targets-study/run.py)
- Kind: python
- Lines: 251

## Module docstring

> Train small matched transformers without access to the author packages.

## Imports

### Internal (repo files)

- `from period import measure` -> [research/matched-targets-study/period.py](period.py.md) (line 14, via same directory)

### External (third-party)

- `numpy` (lines 8)
- `scipy` (lines 9)
- `torch` (lines 10, 11, 12)

### Standard library

- `argparse` (lines 2)
- `hashlib` (lines 3)
- `json` (lines 4)
- `math` (lines 5)
- `pathlib` (lines 6)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/matched-targets-study/summarize.py](summarize.py.md) (line 8, import)
- [research/matched-targets-study/verify.py](verify.py.md) (line 9, import)

## Top-level constants

- `ARMS`
- `BATCH`
- `LENGTH`
- `N`
- `SEEDS`
- `SIDE`
- `SYMS`
- `UPDATES`

## Classes and functions

- **function `wrap`** [L33-34]: `def wrap(d)`
- **function `dynamics`** [L37-46]: `def dynamics(square=False)`
- **function `draw`** [L49-64]: `def draw(T, E, count, seed, stratified=False)`
- **function `belief`** [L67-73]: `def belief(T, E, h)` - Vectorized exact 144-state Bayesian recursion.
- **function `target_kernel`** [L76-79]: `def target_kernel(mix)`
- **function `gain`** [L82-83]: `def gain(p)`
- **function `forecast`** [L86-87]: `def forecast(contrast, amp)`
- **function `calibrate`** [L90-100]: `def calibrate(contrast, requested)`
- **class `Block(nn.Module)`** [L103-116]
- **method `Block.__init__`** [L104-108]: `def __init__(self)`
- **method `Block.forward`** [L110-116]: `def forward(self, x)`
- **class `Net(nn.Module)`** [L119-129]
- **method `Net.__init__`** [L120-125]: `def __init__(self)`
- **method `Net.forward`** [L127-129]: `def forward(self, h)`
- **function `cross`** [L132-133]: `def cross(p, q)`
- **function `inference`** [L137-143]: `def inference(net, h)` decorators: @torch.inference_mode()
- **function `panel`** [L146-161]: `def panel(h, exact, last_q, net, initial, arm, seed, rep, amp)`
- **function `run`** [L164-206]: `def run(arm, seed, out)`
- **function `preflight`** [L209-223]: `def preflight()`
- **function `main`** [L226-246]: `def main()`

