"""Stationary slow-walk cylinder, exact next-symbol oracle, and recency control."""

from itertools import permutations

import numpy as np


SIDE = 12
STATES = SIDE**2
SYMBOLS = 36
LENGTH = 32
BLOCK = slice(24, 28)
STEP = (1 - 5 / 6) / 4
ORDERS = np.array(list(permutations(range(4))))
CENTERS = np.exp(2j * np.pi * (0.5 + 2 * (np.arange(SYMBOLS) // 6)) / SIDE)


def process():
    """Return transition and emission matrices in canonical state/symbol order."""
    x, y = np.indices((SIDE, SIDE)).reshape(2, -1)
    a, b = np.indices((6, 6)).reshape(2, -1)

    def wrap(delta):
        return (delta + SIDE / 2) % SIDE - SIDE / 2

    dx = wrap(x[:, None] - x)
    dy = y[:, None] - y
    transition = STEP * (np.abs(dx) + np.abs(dy) == 1)
    np.fill_diagonal(transition, 1 - transition.sum(axis=1))
    dx = wrap(x[:, None] - (0.5 + 2 * a))
    dy = y[:, None] - (0.5 + 2 * b)
    emission = np.exp(-(dx**2 + dy**2) / (2 * 1.25**2))
    emission /= emission.sum(axis=1, keepdims=True)
    return transition, emission


def draw(n, seed):
    """Draw independent length-32 histories with a PCG64 stream and stationary starts."""
    rng = np.random.Generator(np.random.PCG64(seed))
    transition, emission = process()
    transition_cdf = transition.cumsum(axis=1)
    emission_cdf = emission.cumsum(axis=1)
    last_target = STATES - 1 - np.argmax(transition[:, ::-1] > 0, axis=1)
    transition_cdf[np.arange(STATES) >= last_target[:, None]] = 1.0
    emission_cdf[:, -1] = 1.0

    def sample(cdf, states):
        return (rng.random(n)[:, None] >= cdf[states]).sum(axis=1)

    histories = np.empty((n, LENGTH), dtype=np.uint8)
    states = rng.integers(STATES, size=n)
    for position in range(LENGTH):
        histories[:, position] = sample(emission_cdf, states)
        if position + 1 < LENGTH:
            states = sample(transition_cdf, states)
    return histories


def _histories(h):
    h = np.asarray(h)
    if h.ndim != 2 or h.shape[1] != LENGTH:
        raise ValueError("Expected histories with shape (n, 32)")
    if h.dtype.kind not in "iu" or np.any(h < 0) or np.any(h >= SYMBOLS):
        raise ValueError("Expected integer canonical symbols in [0, 36)")
    return h


def expand(h):
    """Expand histories over all 24 lexicographic permutations of block indices."""
    h = _histories(h)
    expanded = np.repeat(h[:, None, :], len(ORDERS), axis=1)
    expanded[:, :, BLOCK] = h[:, BLOCK][:, ORDERS]
    return expanded


def _advance(mass, stay):
    """Apply the transition stencil to a batch of arbitrary state masses."""
    grid = mass.reshape(*mass.shape[:-1], SIDE, SIDE)
    result = grid * stay
    result[..., 1:, :] += STEP * grid[..., :-1, :]
    result[..., :-1, :] += STEP * grid[..., 1:, :]
    result[..., 0, :] += STEP * grid[..., -1, :]
    result[..., -1, :] += STEP * grid[..., 0, :]
    result[..., :, 1:] += STEP * grid[..., :, :-1]
    result[..., :, :-1] += STEP * grid[..., :, 1:]
    return result.reshape(mass.shape)


def _branch_plan():
    """Map each lexicographic block prefix to its parent and appended index."""
    parents = {(): 0}
    for depth in range(1, 5):
        prefixes = list(permutations(range(4), depth))
        yield [parents[prefix[:-1]] for prefix in prefixes], [prefix[-1] for prefix in prefixes]
        parents = {prefix: index for index, prefix in enumerate(prefixes)}


def evaluate(h):
    """Return log next-symbol probabilities and conditional weights for labeled orders."""
    h = _histories(h)
    n = len(h)
    transition, emission = process()
    stay = transition.diagonal().reshape(SIDE, SIDE)
    next_symbol = _advance(emission.T, stay).T
    observed_mass = emission.T
    branches = tuple(_branch_plan())
    log_probs = np.empty((n, len(ORDERS), SYMBOLS), dtype=np.float64)
    order_weights = np.empty((n, len(ORDERS)), dtype=np.float64)

    for start in range(0, n, 128):
        chunk = slice(start, start + 128)
        histories = h[chunk]
        posterior = np.full((len(histories), STATES), 1 / STATES)
        for symbols in histories[:, :BLOCK.start].T:
            posterior = _advance(posterior, stay) * observed_mass[symbols]
            posterior /= posterior.sum(axis=1, keepdims=True)

        # The shared prefix likelihood cancels in conditional order weights.
        # Keep the likelihood from the block and suffix in the branch masses.
        mass = posterior[:, None, :]
        block = histories[:, BLOCK]
        for parents, indices in branches:
            mass = _advance(mass, stay)[:, parents, :] * observed_mass[block[:, indices]]
        for symbols in histories[:, BLOCK.stop:].T:
            mass = _advance(mass, stay) * observed_mass[symbols, None, :]

        likelihood = mass.sum(axis=-1, keepdims=True)
        log_probs[chunk] = np.log((mass / likelihood) @ next_symbol)
        order_weights[chunk] = likelihood[..., 0] / likelihood[..., 0].sum(axis=1, keepdims=True)
    return log_probs, order_weights


def recency(h):
    """Return joint logits using the unit phase of a 0.75-decay circular mean."""
    weights = 0.75 ** np.arange(LENGTH - 1, -1, -1)
    direction = np.sum(weights * CENTERS[expand(h)], axis=-1)
    direction[np.abs(direction) < 1e-10] = CENTERS[0]
    direction /= np.abs(direction)
    return 2 * np.real(direction[..., None] * CENTERS.conj())
