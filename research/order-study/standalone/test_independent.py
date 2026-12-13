"""Synthetic tests for the independent verifier."""

from itertools import permutations, product
import json
import unittest

import numpy as np

from independent import verify


def dense_reference(h):
    states = list(product(range(12), repeat=2))
    centers = list(product(np.arange(0.5, 12, 2), repeat=2))
    orders = list(permutations(range(4)))
    transition = np.zeros((144, 144))
    emission = np.empty((144, 36))
    for source, (x, y) in enumerate(states):
        for target, (u, v) in enumerate(states):
            dx = min(abs(x - u), 12 - abs(x - u))
            transition[source, target] = (dx + abs(y - v) == 1) / 24
        transition[source, source] = 1 - transition[source].sum()
        for symbol, (u, v) in enumerate(centers):
            dx = min(abs(x - u), 12 - abs(x - u))
            emission[source, symbol] = np.exp(-(dx**2 + (y - v)**2) / (2 * 1.25**2))
    emission /= emission.sum(axis=1, keepdims=True)

    histories = np.stack([h.copy() for order in orders], axis=1)
    for index, order in enumerate(orders):
        histories[:, index, 24:28] = h[:, [24 + item for item in order]]
    forward = np.broadcast_to(1 / 144, histories.shape[:2] + (144,))
    for symbols in np.moveaxis(histories, -1, 0):
        forward = (forward * emission.T[symbols]) @ transition
    likelihood = forward.sum(axis=-1)
    return np.log((forward @ emission) / likelihood[..., None]), likelihood / likelihood.sum(axis=1, keepdims=True)


def assignment_reference(logq, weights, logits):
    orders = list(permutations(range(4)))
    design = np.array([np.eye(4)[list(order)].reshape(-1) for order in orders])
    symbol_phase = np.repeat(np.exp(1j * np.pi * np.arange(0.5, 12, 2) / 6), 6)

    def residual(log_values):
        z = (log_values @ symbol_phase / 36).T
        return (z - design @ np.linalg.lstsq(design, z, rcond=None)[0]).T

    t, r = residual(logq), residual(logits)
    qx = np.exp(logq).reshape(len(logq), 24, 6, 6).sum(axis=-1)

    def model_horizontal(log_values):
        probabilities = np.exp(log_values)
        probabilities /= probabilities.sum(axis=-1, keepdims=True)
        return probabilities.reshape(len(logq), 24, 6, 6).sum(axis=-1)

    px = model_horizontal(logits)
    px_removed = model_horizontal(logits - 2 * np.real(r[..., None] * symbol_phase.conj()))

    def score(px_x, denominator):
        return np.einsum("no,nox,nox->n", weights, qx, np.log(px_x / denominator))

    def gain(px_x):
        mix = np.einsum("no,nox->nx", weights, px_x)
        return score(px_x, mix[:, None, :])

    def energy(x):
        return (np.abs(x)**2).mean(axis=1)

    e = energy(t)
    return {
        "e": e,
        "d": e - energy(r - t),
        "I": gain(qx),
        "G": gain(px),
        "G_removed": gain(px_removed),
        "direct_gain": score(px, px_removed),
        "model_energy": energy(r),
        "cross": (t.conj() * r).real.mean(axis=1),
        "d_T08": e - energy(r / 0.8 - t),
        "d_T125": e - energy(r / 1.25 - t),
    }


class IndependentVerificationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(72)
        cls.h = rng.integers(0, 36, size=(2, 32), dtype=np.uint8)
        cls.h[:, 24:28] = [[0, 5, 30, 35], [6, 21, 6, 21]]
        cls.logq, cls.weights = dense_reference(cls.h)
        cls.logits = 2 * cls.logq + rng.normal(0, 0.25, cls.logq.shape)
        cls.metrics = assignment_reference(cls.logq, cls.weights, cls.logits)

    def test_dense_oracle_and_assignment_fit_agree(self):
        errors = verify(self.h, self.logq, self.weights, self.logits, self.metrics)
        self.assertEqual(set(errors), {"logq", "weights", *self.metrics})
        self.assertLess(max(errors.values()), 1e-13)
        json.dumps(errors, allow_nan=False)

    def test_repeat_orders_have_equal_probability(self):
        orders = np.array(list(permutations(range(4))))
        blocks = self.h[1, 24:28][orders]
        _, labels, counts = np.unique(blocks, axis=0, return_inverse=True, return_counts=True)
        np.testing.assert_array_equal(counts, np.full(6, 4))
        for label in range(6):
            weights = self.weights[1, labels == label]
            np.testing.assert_array_equal(weights, np.full(4, weights[0]))

    def test_oracle_predictor_attains_primary_score_and_information_ceiling(self):
        metrics = assignment_reference(self.logq, self.weights, self.logq)
        np.testing.assert_array_equal(metrics["d"], metrics["e"])
        np.testing.assert_allclose(metrics["G"], metrics["I"], atol=1e-15, rtol=0)
        verify(self.h, self.logq, self.weights, self.logq, metrics)

    def test_rejects_swapped_prediction_rows(self):
        wrong_logq = self.logq.copy()
        wrong_logq[:, [0, 1]] = wrong_logq[:, [1, 0]]
        with self.assertRaisesRegex(AssertionError, "logq"):
            verify(self.h, wrong_logq, self.weights, self.logits, self.metrics)

    def test_rejects_wrong_weights(self):
        weights = np.full_like(self.weights, 1 / 24)
        with self.assertRaisesRegex(AssertionError, "weights"):
            verify(self.h, self.logq, weights, self.logits, self.metrics)

    def test_rejects_wrong_ablation_score(self):
        metrics = {**self.metrics, "G_removed": self.metrics["G_removed"] + 1e-4}
        with self.assertRaisesRegex(AssertionError, "G_removed"):
            verify(self.h, self.logq, self.weights, self.logits, metrics)


if __name__ == "__main__":
    unittest.main()
