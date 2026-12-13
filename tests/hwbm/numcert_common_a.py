"""Job 0297 verifier A: shared assertions. eps_used = max(table, run); a statistic whose run-time
bound exceeds the executability limit M/100 is asserted NON-EXECUTABLE (family INCONCLUSIVE/
NUMERICAL), never a silent pass."""

from __future__ import annotations  # noqa: I001

import numpy as np
import pytest
from test_a_common import hb

LOG: list = []


def xf(reason_needed):
    return pytest.mark.xfail(reason=f"NUM-CERT bound too small: needed {reason_needed}",
                             strict=False)


def check(name, err, eps):
    """Plain comparison against a fixed bound (components without an a-posteriori block)."""
    LOG.append((name, float(err), float(eps), "pass"))
    print(f"NUMCERT_A {name}: err={float(err):.3e} eps={float(eps):.3e}")
    assert err <= eps, f"NUM-CERT bound too small: needed {err:.3e} (eps {eps:.3e}) for {name}"


def bounded(name, err, run, table_eps=0.0):
    """err = measured |float64 - reference| (scalar or array), run = eps_run of the same shape.
    Executable (max(run) <= M/100): err <= max(table, run) elementwise. Otherwise the outcome is
    the asserted non-executable verdict, and the bound is still required to be a valid bound."""
    nb = hb("hwbm_numbound")
    err, run = np.asarray(err, dtype=np.float64), np.asarray(run, dtype=np.float64)
    used = np.maximum(run, table_eps)
    valid = bool(np.all(err <= used))
    nonexec = not bool(np.all(run <= nb.limit()))
    verdict = "NONEXEC" if nonexec else ("pass" if valid else "FAIL")
    LOG.append((name, float(err.max()), float(used.max()), verdict))
    print(f"NUMCERT_A {name}: err={float(err.max()):.3e} eps_run={float(run.max()):.3e} "
          f"eps_used={float(used.max()):.3e} limit={nb.limit():.0e} -> {verdict}")
    assert valid, f"{name}: measured error exceeds eps_used (bound invalid): {err.max():.3e}"
    return nonexec
