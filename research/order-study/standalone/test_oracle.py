"""Synthetic checks against direct cylinder and forward-likelihood calculations."""

from itertools import permutations
import unittest

import numpy as np

from oracle import draw, evaluate, expand, process, recency


def toy_histories():
    return np.array([
        np.arange(32) % 36,
        np.tile([0, 35, 35, 17], 8),
        np.full(32, 19),
        (np.arange(32) * 13 + 3) % 36,
    ], dtype=np.uint8)


class OracleTests(unittest.TestCase):
    def test_process_matches_coordinate_definition(self):
        transition, emission = process()
        expected_transition = np.zeros((144, 144))
        expected_emission = np.empty((144, 36))
        for state in range(144):
            x, y = divmod(state, 12)
            targets = [((x - 1) % 12, y), ((x + 1) % 12, y)]
            targets.extend((x, v) for v in (y - 1, y + 1) if 0 <= v < 12)
            for u, v in targets:
                expected_transition[state, 12 * u + v] = 1 / 24
            expected_transition[state, state] = 1 - len(targets) / 24
            for symbol in range(36):
                a, b = divmod(symbol, 6)
                center_x, center_y = 0.5 + 2 * a, 0.5 + 2 * b
                dx = min(abs(x - center_x), 12 - abs(x - center_x))
                dy = y - center_y
                expected_emission[state, symbol] = np.exp(-(dx**2 + dy**2) / 3.125)
            expected_emission[state] /= expected_emission[state].sum()
        np.testing.assert_allclose(transition, expected_transition, atol=1e-15, rtol=0)
        np.testing.assert_allclose(emission, expected_emission, atol=1e-15, rtol=0)
        np.testing.assert_allclose(transition.sum(axis=0), 1.0, atol=1e-15, rtol=0)
        np.testing.assert_allclose(transition.sum(axis=1), 1.0, atol=1e-15, rtol=0)
        np.testing.assert_allclose(emission.sum(axis=1), 1.0, atol=1e-15, rtol=0)
        self.assertTrue((emission > 0).all())

    def test_draw_repeats_a_direct_inverse_cdf_simulation(self):
        n, seed = 5, 717
        rng = np.random.Generator(np.random.PCG64(seed))
        transition, emission = process()
        starts = rng.integers(144, size=n)
        draws = rng.random((63, n))
        expected = np.empty((n, 32), dtype=np.uint8)
        for row, state in enumerate(starts):
            for position in range(32):
                expected[row, position] = np.searchsorted(
                    np.cumsum(emission[state]), draws[2 * position, row], side="right"
                )
                if position < 31:
                    state = np.searchsorted(
                        np.cumsum(transition[state]), draws[2 * position + 1, row], side="right"
                    )
        sampled = draw(n, seed)
        self.assertEqual(sampled.dtype, np.uint8)
        np.testing.assert_array_equal(sampled, expected)
        self.assertFalse(np.array_equal(sampled, draw(n, seed + 1)))
        self.assertEqual(draw(0, seed).shape, (0, 32))

    def test_expand_keeps_labeled_repeats_and_outside_positions(self):
        h = toy_histories()
        expected = np.stack([
            np.column_stack((h[:, :24], h[:, order], h[:, 28:]))
            for order in permutations(range(24, 28))
        ], axis=1)
        expanded = expand(h)
        np.testing.assert_array_equal(expanded, expected)
        self.assertEqual(np.unique(expanded[1], axis=0).shape[0], 12)
        self.assertEqual(np.unique(expanded[2], axis=0).shape[0], 1)

    def test_evaluate_matches_unscaled_densely_filtered_histories(self):
        h = toy_histories()
        transition, emission = process()
        orders = np.array(list(permutations(range(24, 28))))
        flat = np.repeat(h, 24, axis=0)
        flat[:, 24:28] = h[:, orders].reshape(-1, 4)
        mass = emission[:, flat[:, 0]].T / 144
        for symbols in flat[:, 1:].T:
            mass = (mass @ transition) * emission[:, symbols].T
        joint = (mass @ transition @ emission).reshape(len(h), 24, 36)
        expected_likelihood = joint.sum(axis=-1, keepdims=True)
        expected_weights = expected_likelihood[..., 0]
        expected_weights = expected_weights / expected_weights.sum(axis=1, keepdims=True)

        log_probs, weights = evaluate(h)
        np.testing.assert_allclose(log_probs, np.log(joint / expected_likelihood), atol=5e-14, rtol=0)
        np.testing.assert_allclose(weights, expected_weights, atol=1e-14, rtol=0)
        np.testing.assert_allclose(np.exp(log_probs).sum(axis=-1), 1, atol=1e-14, rtol=0)
        np.testing.assert_allclose(weights.sum(axis=-1), 1, atol=1e-14, rtol=0)
        np.testing.assert_allclose(weights[2], 1 / 24, atol=1e-14, rtol=0)
        self.assertGreater(np.ptp(weights[1]), 0.01)

    def test_recency_matches_a_scalar_recurrence(self):
        def angle(symbol):
            return 2 * np.pi * (0.5 + 2 * (symbol // 6)) / 12

        h = toy_histories()
        expanded = expand(h)
        expected = np.empty((len(h), 24, 36))
        for row, orders in enumerate(expanded):
            for index, history in enumerate(orders):
                vector = 0j
                for symbol in history:
                    vector = 0.75 * vector + np.exp(1j * angle(symbol))
                phase = np.angle(vector) if abs(vector) >= 1e-10 else angle(0)
                expected[row, index] = [2 * np.cos(phase - angle(w)) for w in range(36)]
        np.testing.assert_allclose(recency(h), expected, atol=5e-14, rtol=0)

    def test_array_validation_and_empty_batch(self):
        empty = np.empty((0, 32), dtype=np.uint8)
        self.assertEqual(expand(empty).shape, (0, 24, 32))
        self.assertEqual(recency(empty).shape, (0, 24, 36))
        self.assertEqual(tuple(x.shape for x in evaluate(empty)), ((0, 24, 36), (0, 24)))
        for invalid in (np.zeros((2, 31), dtype=int), np.full((1, 32), 36), np.zeros((1, 32))):
            for function in (evaluate, expand, recency):
                with self.assertRaises(ValueError):
                    function(invalid)


if __name__ == "__main__":
    unittest.main()
