"""IPF projection of weighted order-conditional distributions onto additive logits."""

from itertools import permutations
from pathlib import Path
import sys

import numpy as np


ORDERS = np.asarray(list(permutations(range(4))), dtype=np.int64)


def _moments(probabilities, weights):
    """Return slot-item-outcome joint masses under the supplied order weights."""
    out = np.empty((len(probabilities), 4, 4, 6), dtype=np.float64)
    for slot in range(4):
        for item in range(4):
            selected = ORDERS[:, slot] == item
            out[:, slot, item, :] = np.einsum(
                "ni,niy->ny", weights[:, selected], probabilities[:, selected, :]
            )
    return out


def project(q, a, tol=2e-13, max_iter=100_000):
    """IPF-project q[n,24,6] onto additive slot-by-item logits.

    The projection minimizes weighted conditional KL from q, keeping each
    order's mass fixed at a. Its fitted probabilities have the form
    softmax_y(sum_j beta[j, item_at_order_j, y]).
    """
    q = np.asarray(q, dtype=np.float64)
    a = np.asarray(a, dtype=np.float64)
    if q.ndim != 3 or q.shape[1:] != (24, 6):
        raise ValueError("q must have shape (n, 24, 6)")
    if a.shape != q.shape[:2]:
        raise ValueError("a must have shape (n, 24)")
    if not np.isfinite(q).all() or not np.isfinite(a).all():
        raise ValueError("q and a must be finite")
    if np.any(q <= 0) or np.any(a <= 0):
        raise ValueError("q and a must be strictly positive")
    if not np.allclose(q.sum(axis=2), 1, atol=1e-12, rtol=0):
        raise ValueError("q rows must sum to one")
    if not np.allclose(a.sum(axis=1), 1, atol=1e-12, rtol=0):
        raise ValueError("a rows must sum to one")
    if not np.isfinite(tol) or tol <= 0 or isinstance(max_iter, bool) or max_iter < 1:
        raise ValueError("tol and max_iter must be positive")

    target = _moments(q, a)
    fitted = np.full_like(q, 1.0 / 6.0)
    for _ in range(max_iter):
        for slot in range(4):
            for item in range(4):
                selected = ORDERS[:, slot] == item
                current = np.einsum(
                    "ni,niy->ny", a[:, selected], fitted[:, selected, :]
                )
                # Multiplicative scaling is the IPF update for this margin;
                # renormalizing each order preserves its fixed order mass.
                scale = target[:, slot, item, :] / current
                block = fitted[:, selected, :] * scale[:, None, :]
                fitted[:, selected, :] = block / block.sum(axis=2, keepdims=True)

        error = np.max(np.abs(_moments(fitted, a) - target))
        if error < tol:
            return fitted
    raise RuntimeError(f"IPF did not converge: max marginal error {error:.3g}")


def _self_check():
    """Check eight saved histories against the standalone exact HMM oracle."""
    standalone = Path(__file__).resolve().parent / "standalone"
    sys.path.insert(0, str(standalone))
    import oracle

    with np.load(standalone / "records" / "sample.npz") as sample:
        histories = sample["h"][:8]
    logq, weights = oracle.evaluate(histories)
    logqx = logq.reshape(8, 24, 6, 6)
    logqx = np.logaddexp.reduce(logqx, axis=3)
    q = np.exp(logqx - np.logaddexp.reduce(logqx, axis=2, keepdims=True))
    fitted = project(q, weights)
    difference = np.max(np.abs(_moments(fitted, weights) - _moments(q, weights)))
    print(f"n={len(q)}; max slot-item-outcome marginal error={difference:.3e}")
    assert difference < 1e-10
    assert np.allclose(fitted.sum(axis=2), 1, atol=1e-13, rtol=0)


if __name__ == "__main__":
    _self_check()
