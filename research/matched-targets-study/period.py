"""Independent marked period via spanning tree and Smith normal form."""
from functools import lru_cache
from itertools import combinations
from math import prod

import numpy as np
from scipy.spatial.distance import pdist
from sympy import Matrix, ZZ
from sympy.matrices.normalforms import smith_normal_form

EDGES = tuple(combinations(range(12), 2))
INDEX = {edge: i for i, edge in enumerate(EDGES)}
NEEDED = frozenset(INDEX[i, (i + 1)] for i in range(11)) | {INDEX[0, 11]}
TRI = tuple((INDEX[i, j], INDEX[j, k], INDEX[i, k])
            for i, j, k in combinations(range(12), 3))


def smith(rows):
    if not rows:
        return 0, 1
    diag = smith_normal_form(Matrix(rows), domain=ZZ).diagonal()
    nz = [abs(int(x)) for x in diag if x]
    return len(nz), prod(nz)


@lru_cache(maxsize=8192)
def marked(edge_ids):
    """None if ineligible; otherwise nonnegative generator of eval(H^1; cycle)."""
    active = frozenset(edge_ids)
    if not NEEDED <= active:
        return None
    if len(active) == len(EDGES):
        return 0
    kept = [k for k in edge_ids if EDGES[k][1] - EDGES[k][0] != 1]
    coord = dict(zip(kept, range(len(kept))))
    rows = []
    for a, b, c in TRI:
        if a not in active or b not in active or c not in active:
            continue
        row = [0] * len(kept)
        for edge, sign in [(a, 1), (b, 1), (c, -1)]:
            if edge in coord:
                row[coord[edge]] = sign
        rows.append(row)
    marker = [0] * len(kept)
    marker[coord[INDEX[0, 11]]] = 1
    r0, t0 = smith(rows)
    r1, t1 = smith(rows + [marker])
    if r0 == r1:
        return 0
    if t1 % t0:
        raise ArithmeticError("torsion ratio is not integral")
    return t1 // t0


def measure(profile):
    """Collect normalized positive widths; group ties to relative tolerance 1e-10."""
    d = pdist(profile)
    scale = d.max()
    if scale <= 1e-12:
        return {"w1": 0.0, "w2": 0.0, "other": 0.0, "diameter": float(scale)}
    if not np.isfinite(d).all():
        raise ValueError("Invalid distances")
    dd = d / scale
    idx = np.argsort(dd)
    seen = set()
    totals = {"w1": 0.0, "w2": 0.0, "other": 0.0, "diameter": float(scale)}
    pos = 0
    while pos < len(idx):
        start = dd[idx[pos]]
        while pos < len(idx) and dd[idx[pos]] <= start + 1e-10:
            seen.add(int(idx[pos]))
            pos += 1
        if pos == len(idx):
            break
        length = float(dd[idx[pos]] - start)
        d_mark = marked(tuple(sorted(seen)))
        if d_mark:
            totals[f"w{d_mark}" if d_mark <= 2 else "other"] += length
    return totals

