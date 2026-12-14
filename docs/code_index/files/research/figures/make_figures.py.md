# `research/figures/make_figures.py`

- Source: [research/figures/make_figures.py](../../../../../research/figures/make_figures.py)
- Kind: python
- Lines: 243

## Module docstring

> Draw the diagrams and plots of the research pages as static SVG.

## Imports

### Internal (repo files)

- none

### External (third-party)

- none

### Standard library

- `json` (lines 6)
- `math` (lines 7)
- `pathlib` (lines 8)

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

- `FONT`
- `HERE`
- `REC`
- `ROOT`

## Classes and functions

- **function `text`** [L17-18]: `def text(x, y, s, size=14, fill=INK, anchor='middle', extra='')`
- **function `line`** [L21-23]: `def line(x1, y1, x2, y2, stroke=INK, w=1.5, extra='')`
- **function `dot`** [L26-27]: `def dot(x, y, r=4, fill=TEAL)`
- **function `arrow`** [L30-32]: `def arrow(x1, y1, x2, y2, stroke=INK, w=1.8, extra='')`
- **function `save`** [L35-43]: `def save(name, w, h, title, body)`
- **function `programme`** [L46-76]: `def programme()`
- **function `worlds`** [L79-107]: `def worlds()`
- **function `two_band`** [L110-154]: `def two_band()`
- **function `memory`** [L157-185]: `def memory()`
- **function `ceiling`** [L188-214]: `def ceiling()`
- **function `order`** [L217-237]: `def order()`

