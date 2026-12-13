"""Small-batch verification of the slow-walk permutation experiment."""

from itertools import permutations

import numpy as np


ORDERS = np.array(list(permutations(range(4))))
PHASE = np.exp(2j * np.pi * (0.5 + 2 * (np.arange(36) // 6)) / 12)
ATOL = 5e-12


def _advance(belief):
    """Apply the reflecting vertical and periodic horizontal slow walk."""
    vertical = np.pad(belief, [(0, 0)] * (belief.ndim - 1) + [(1, 1)], mode="edge")
    neighbors = (
        np.roll(belief, 1, axis=-2)
        + np.roll(belief, -1, axis=-2)
        + vertical[..., :-2]
        + vertical[..., 2:]
    )
    return (5 / 6) * belief + neighbors / 24


def _oracle(h):
    """Filter all labeled orders and return predictive log laws and orbit weights."""
    histories = np.repeat(h[:, None, :], len(ORDERS), axis=1)
    histories[..., 24:28] = h[:, 24:28][:, ORDERS]

    distance = np.abs(np.arange(12)[:, None] - (0.5 + 2 * np.arange(6)))
    circular_distance = np.minimum(distance, 12 - distance)
    horizontal = np.exp(-0.5 * (circular_distance / 1.25) ** 2)
    vertical = np.exp(-0.5 * (distance / 1.25) ** 2)
    horizontal /= horizontal.sum(axis=1, keepdims=True)
    vertical /= vertical.sum(axis=1, keepdims=True)
    emission = np.einsum("xa,yb->abxy", horizontal, vertical).reshape(36, 12, 12)

    belief = np.full(histories.shape[:2] + (12, 12), 1 / 144)
    log_likelihood = np.zeros(histories.shape[:2])
    for position in range(32):
        belief *= emission[histories[..., position]]
        likelihood = belief.sum(axis=(-2, -1))
        log_likelihood += np.log(likelihood)
        belief = _advance(belief / likelihood[..., None, None])

    q = np.einsum("noxy,wxy->now", belief, emission)
    weight = np.exp(log_likelihood - np.logaddexp.reduce(log_likelihood, axis=1, keepdims=True))
    return np.log(q), weight


def _interaction(log_joint):
    z = (log_joint * PHASE).mean(axis=-1)
    center = z.mean(axis=1, keepdims=True)
    fitted = np.broadcast_to(center, z.shape).copy()
    # For a zero-row/column-sum assignment effect, conditioning on one entry
    # adds one third of that entry through the other three slots in expectation.
    for slot in range(4):
        for item in range(4):
            selected = ORDERS[:, slot] == item
            conditional_mean = z[:, selected].mean(axis=1, keepdims=True)
            fitted[:, selected] += (3 / 4) * (conditional_mean - center)
    return z - fitted


def _log_normalize(values):
    return values - np.logaddexp.reduce(values, axis=-1, keepdims=True)


def _horizontal(log_joint):
    return np.logaddexp.reduce(log_joint.reshape(*log_joint.shape[:-1], 6, 6), axis=-1)


def _checking_metrics(logq, weights, logits):
    t = _interaction(logq)
    model_log_joint = _log_normalize(logits)
    r = _interaction(model_log_joint)
    e = (np.abs(t) ** 2).mean(axis=1)
    removed = logits - 2 * np.real(r[..., None] * PHASE.conj())

    log_qx = _horizontal(logq)
    log_px = _horizontal(model_log_joint)
    log_removed_x = _horizontal(_log_normalize(removed))
    true_joint = weights[..., None] * np.exp(log_qx)

    def gain(log_x):
        log_mix = np.logaddexp.reduce(np.log(weights[..., None]) + log_x, axis=1)
        return (true_joint * (log_x - log_mix[:, None, :])).sum(axis=(1, 2))

    def improvement(residual):
        return e - (np.abs(t - residual) ** 2).mean(axis=1)

    return {
        "e": e,
        "d": improvement(r),
        "I": gain(log_qx),
        "G": gain(log_px),
        "G_removed": gain(log_removed_x),
        "direct_gain": (true_joint * (log_px - log_removed_x)).sum(axis=(1, 2)),
        "model_energy": (np.abs(r) ** 2).mean(axis=1),
        "cross": np.real(t.conj() * r).mean(axis=1),
        "d_T08": improvement(_interaction(_log_normalize(logits / 0.8))),
        "d_T125": improvement(_interaction(_log_normalize(logits / 1.25))),
    }


def verify(h, logq, weights, logits, metrics):
    """Raise on disagreement and return the maximum absolute error per array."""
    h = np.asarray(h)
    if h.ndim != 2 or h.shape[1] != 32 or not 1 <= len(h) <= 4:
        raise ValueError("Expected one to four base histories of length 32")
    if h.dtype != np.uint8 or np.any(h >= 36):
        raise ValueError("Expected canonical uint8 symbols in the range 0 to 35")

    expected_logq, expected_weights = _oracle(h)
    logits = np.asarray(logits, dtype=np.float64)
    if logits.shape != expected_logq.shape or not np.isfinite(logits).all():
        raise ValueError("Expected finite model logits with shape (n, 24, 36)")
    expected_metrics = _checking_metrics(expected_logq, expected_weights, logits)

    def check(name, actual, expected):
        actual = np.asarray(actual, dtype=np.float64)
        if actual.shape != expected.shape or not np.isfinite(actual).all():
            raise ValueError(f"Invalid shape or nonfinite values for {name}")
        error = float(np.max(np.abs(actual - expected)))
        if error > ATOL:
            raise AssertionError(f"{name}: maximum absolute error {error:.6g} exceeds {ATOL:.6g}")
        return error

    errors = {
        "logq": check("logq", logq, expected_logq),
        "weights": check("weights", weights, expected_weights),
    }
    for name, expected in expected_metrics.items():
        errors[name] = check(name, metrics[name], expected)
    return errors
