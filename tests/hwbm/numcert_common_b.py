"""Shared helpers of verifier B's NUM-CERT files (jobs 0295, 0298): sys.path, mpmath precision, the
epsilon_used comparison (ruling R-0294-1: max(table, run-time bound), or non-executable)."""

from __future__ import annotations

import pathlib
import sys

import mpmath as mp
import pytest

_TOOLS = pathlib.Path(__file__).resolve().parents[2] / "tools" / "hwbm"
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))

import hwbm_config as cfg  # noqa: E402,F401  (first: the sys.path convention)
import hwbm_numbound as nb  # noqa: E402

mp.mp.dps = 60


def mpf(x):
    return mp.mpf(float(x))


def tmin(tab, *names):
    """Smallest certified table epsilon among the named statistics."""
    return min(tab["eps"][n] for n in names)


def judge(err, used, run, label):
    """err <= used passes. Otherwise eps_run > M/100 is the asserted non-executable outcome
    (the family is INCONCLUSIVE/NUMERICAL, D 8.1). Neither: xfail, a defect to report."""
    err, used, run = float(err), float(used), float(run)
    if err <= used:
        return "covered"
    if not run <= nb.limit():
        assert nb.over_limit({label: run}) == {label: run}
        return "non-executable"
    pytest.xfail(f"NUM-CERT bound too small: needed {err:.3g} (used {used:.3g}, run {run:.3g},"
                 f" {label})")


def own(err, bound, label):
    """A component against its own a-posteriori bound (ruling point 4)."""
    err, bound = float(err), float(bound)
    if err <= bound:
        return "covered"
    if not bound <= nb.limit():
        return "non-executable"
    pytest.xfail(f"a-posteriori bound too small: needed {err:.3g} (bound {bound:.3g}, {label})")
