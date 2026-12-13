"""Small independent examples for the controls added during revision."""
import unittest
from matched import D, additive
from ipf_check import project
import numpy as np
import oracle_design


def softmax(x):
    e = np.exp(x - x.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True)


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(20261213)
        self.a = softmax(self.rng.normal(size=(4, 24)))

    def test_projection_fixes_additive_logits(self):
        self.assertEqual(D.shape, (24, 16))
        self.assertEqual(np.linalg.matrix_rank(D), 10)
        p = softmax(D @ self.rng.normal(scale=.2, size=(4, 16, 6)))
        np.testing.assert_allclose(additive(p, self.a), p, atol=2e-12, rtol=0)

    def test_projection_preserves_moments_and_decomposes_kl(self):
        q = softmax(self.rng.normal(scale=.3, size=(4, 24, 6)))
        f = additive(q, self.a)
        weights = self.a[:, :, None]
        mu = (weights * q).sum(1, keepdims=True)
        np.testing.assert_allclose(D.T @ (weights * (f-q)), 0, atol=1e-12)
        np.testing.assert_allclose((weights * f).sum(1, keepdims=True), mu, atol=1e-12, rtol=0)
        np.testing.assert_allclose(f, project(q, self.a), atol=1e-10, rtol=0)

        def kl(p, r):
            return (weights * p * np.log(p/r)).sum((1, 2))

        np.testing.assert_allclose(kl(q, mu), kl(q, f) + kl(f, mu), atol=1e-12, rtol=0)
        self.assertTrue(np.all(kl(q, f) > 1e-6))

    def test_invariance_to_labeling_and_logit_offsets(self):
        q = softmax(self.rng.normal(scale=.3, size=(4, 24, 6)))
        labels = [5, 2, 1, 4, 3, 0]
        shifted = np.log(q) + self.rng.normal(size=(4, 24, 1))
        np.testing.assert_allclose(additive(softmax(shifted[:, :, labels]), self.a),
                                   additive(q, self.a)[:, :, labels], atol=1e-12, rtol=0)

    def test_joint_output_recovers_the_posterior_across_both_tasks(self):
        design = oracle_design
        wave = design.phase
        for a in design.level:
            for b in design.level:
                for j in design.axis:
                    p = design.posterior(j, a, b)
                    harmonics = []
                    for k in (1, 2):
                        joint = (p @ design.channel(k).reshape(24, -1)).reshape(2, 24)
                        m = (joint[0] - joint[1]) @ wave / .45
                        harmonics.append(m * wave.conj() ** k)
                    reconstructed = (1 + 2 * sum(harmonics).real) / 24
                    np.testing.assert_allclose(reconstructed, p, atol=1e-14, rtol=0)


if __name__ == "__main__":
    unittest.main()
