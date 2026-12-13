"""Artificial score vectors exercise the paired inference contract."""

import json
from statistics import NormalDist
import unittest

import numpy as np

from inference import analyze, pilot


def _scores(e, d):
    e = np.asarray(e, dtype=np.float64)
    d = np.broadcast_to(np.asarray(d, dtype=np.float64), e.shape).copy()
    trend = np.linspace(-0.25, 0.25, e.size)
    return {
        "e": e.copy(),
        "d": d,
        "I": np.full_like(e, 1.0),
        "G": 0.5 + trend,
        "G_removed": 0.125 + trend,
        "direct_gain": -trend,
        "model_energy": e.copy(),
        "cross": (d + e) / 2,
        "d_T08": d - 0.5,
        "d_T125": d + 0.25,
    }


class InferenceTests(unittest.TestCase):
    def test_intersections_and_zero_boundary(self):
        e = np.ones(30)
        all_positive = {f"fit{i}": _scores(e, 0.5) for i in range(3)}
        result = analyze(all_positive, reps=17)
        self.assertEqual(result["verdict"], "supported")
        for fit in result["models"].values():
            self.assertEqual(fit["lower_d"], 0.5)
            self.assertEqual(fit["upper_d"], 0.5)
            self.assertEqual(fit["S_ci95"], [0.5, 0.5])
            self.assertEqual(fit["residual"]["cosine_alignment"], 0.75)
            self.assertEqual(fit["residual"]["relative_rms"], 1.0)
            self.assertEqual(fit["temperature"]["0.8"]["S"], 0.0)
            self.assertEqual(fit["temperature"]["1.25"]["S"], 0.75)

        all_positive["fit2"] = _scores(e, 0.0)
        result = analyze(all_positive, reps=17)
        self.assertEqual(result["verdict"], "inconclusive")
        self.assertEqual(result["models"]["fit2"]["lower_d"], 0.0)
        self.assertEqual(result["models"]["fit0"]["lower_d"], 0.5)

    def test_paired_bootstrap_matches_single_draw_matrix(self):
        e = np.arange(1, 19, dtype=np.float64)
        fits = {"first": _scores(e, e - 9), "second": _scores(e, 9 - e)}
        reps = 417
        seed = 12709
        result = analyze(fits, reps=reps, seed=seed)
        rng = np.random.Generator(np.random.PCG64(seed))
        indices = rng.integers(0, e.size, size=(reps, e.size), dtype=np.int64)
        sampled_e = e[indices]
        kept = indices != e.size - 1
        tail = 0.05 / 3

        for model_id, scores in fits.items():
            fit = result["models"][model_id]
            sampled_d = scores["d"][indices]
            mean_d = sampled_d.mean(axis=1)
            expected_bounds = np.quantile(mean_d, [tail, 1 - tail], method="linear")
            np.testing.assert_allclose([fit["lower_d"], fit["upper_d"]], expected_bounds)
            np.testing.assert_allclose(
                fit["S_ci95"], np.quantile(mean_d / sampled_e.mean(axis=1), [0.025, 0.975])
            )
            expected_trimmed = np.sum(sampled_d * kept, axis=1) / np.sum(
                sampled_e * kept, axis=1
            )
            np.testing.assert_allclose(
                fit["top1pct"]["S_ci95"], np.quantile(expected_trimmed, [0.025, 0.975])
            )
            for name, rows in {
                "G": scores["G"],
                "G_removed": scores["G_removed"],
                "direct_gain": scores["direct_gain"],
                "G_minus_G_removed": scores["G"] - scores["G_removed"],
                "KL_gap": scores["I"] - scores["G"],
            }.items():
                np.testing.assert_allclose(
                    fit[f"{name}_ci95"], np.quantile(rows[indices].mean(axis=1), [0.025, 0.975])
                )

        np.testing.assert_allclose(
            result["models"]["first"]["lower_d"], -result["models"]["second"]["upper_d"]
        )

    def test_top_energy_exclusion_uses_fixed_size_and_stable_ties(self):
        e = np.ones(2048)
        e[[1, 3, 8]] = 3
        d = np.linspace(-1, 1, e.size)
        result = analyze({"fit": _scores(e, d)}, reps=3)
        excluded = [1, 3, 8] + [i for i in range(21) if i not in (1, 3, 8)]
        self.assertEqual(result["top1pct"]["excluded_row_indices"], excluded)
        self.assertEqual(result["top1pct"]["retained_n"], 2027)
        self.assertEqual(result["oracle_energy"]["top1pct_share"], e[excluded].sum() / e.sum())
        keep = np.ones(2048, dtype=bool)
        keep[excluded] = False
        self.assertEqual(result["models"]["fit"]["top1pct"]["mean_d"], d[keep].mean())
        self.assertEqual(result["models"]["fit"]["top1pct"]["S"], d[keep].mean() / e[keep].mean())

    def test_exact_oracle_and_additive_residual_controls(self):
        e = np.arange(1, 10, dtype=np.float64)
        oracle = _scores(e, e)
        oracle["G"] = oracle["I"].copy()
        additive = _scores(e, 0)
        additive["model_energy"] = np.zeros_like(e)
        additive["cross"] = np.zeros_like(e)
        result = analyze({"oracle": oracle, "additive": additive}, reps=137)
        self.assertEqual(result["models"]["oracle"]["S_ci95"], [1.0, 1.0])
        self.assertEqual(result["models"]["oracle"]["KL_gap_ci95"], [0.0, 0.0])
        self.assertEqual(result["models"]["additive"]["S_ci95"], [0.0, 0.0])
        self.assertEqual(result["models"]["additive"]["residual"]["relative_rms"], 0.0)
        self.assertIsNone(result["models"]["additive"]["residual"]["cosine_alignment"])

    def test_zero_energy_and_empty_retained_draws_serialize_as_null(self):
        scores = _scores(np.zeros(2), 0.0)
        result = analyze({"fit": scores}, reps=400)
        fit = result["models"]["fit"]
        self.assertIsNone(fit["S"])
        self.assertIsNone(fit["S_ci95"])
        self.assertIsNone(fit["residual"]["cosine_alignment"])
        self.assertIsNone(fit["top1pct"]["mean_d_ci95"])
        json.dumps(result, allow_nan=False)
        json.dumps(pilot({"fit": scores}), allow_nan=False)

    def test_pilot_projected_precision(self):
        scores = _scores([2, 2, 2, 2], [-2, -1, 0, 1])
        result = pilot({"fit": scores})
        expected_se = np.sqrt(5 / 3 / 2048)
        expected_mde = expected_se * (
            NormalDist().inv_cdf(1 - 0.05 / 3) + NormalDist().inv_cdf(0.8)
        ) / 2
        self.assertEqual(result["target_n"], 2048)
        self.assertEqual(result["n"], 4)
        self.assertAlmostEqual(result["models"]["fit"]["projected_se_d_at_2048"], expected_se)
        self.assertAlmostEqual(result["models"]["fit"]["normalized_mde_80pct"], expected_mde)
        self.assertNotIn("verdict", result)
        self.assertNotIn("mean_d", result["models"]["fit"])

    def test_invalid_data_and_unpaired_oracles_fail(self):
        e = [1, 2, 3]
        valid = _scores(e, 0)
        with self.assertRaisesRegex(ValueError, "same oracle rows"):
            analyze({"one": valid, "two": _scores(e[::-1], 0)}, reps=10)
        with self.assertRaisesRegex(ValueError, "row counts differ"):
            analyze({"one": {**valid, "G": np.zeros(4)}}, reps=10)
        with self.assertRaisesRegex(ValueError, "finite float64"):
            analyze({"one": {**valid, "G": np.full(3, np.nan)}}, reps=10)
        with self.assertRaisesRegex(ValueError, "unexpected score fields"):
            analyze({"one": {**valid, "extra": np.zeros(3)}}, reps=10)
        with self.assertRaisesRegex(ValueError, "positive integer"):
            analyze({"one": valid}, reps=0)


if __name__ == "__main__":
    unittest.main()
