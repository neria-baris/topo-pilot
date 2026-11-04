"""Author A (job 0271): Tier-2 functionals on a degenerate full-size toy, harmonic/zero-rule properties."""

from __future__ import annotations  # noqa: I001

import math

import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb


def test_tier2_surprisal_uniform_emission():
    o = hb("hwbm_oracle")
    T = np.eye(144)
    E = np.full((144, 36), 1 / 36)
    pi = np.full(144, 1 / 144)
    canon = np.zeros((3, 32), dtype=np.uint8)
    canon[1, :] = 7
    canon[2, ::2] = 3
    out = o.tier2_functionals(T, E, pi, canon)
    for key in ("expected_seam_crossings", "time_since_crossing", "axial_mean", "axial_var",
                "joint_entropy_b32", "last_symbol_surprisal"):
        assert key in out and out[key].shape == (3,)
        assert np.all(np.isfinite(out[key]))
    # identity kernel + uniform emissions: every symbol has predictive probability 1/36
    assert np.allclose(out["last_symbol_surprisal"], math.log(36), atol=1e-12)
    # nothing is learned, so the belief stays uniform over 144 states
    assert np.allclose(out["joint_entropy_b32"], math.log(144), atol=1e-10)


def test_tier2_deterministic_no_mutation():
    o = hb("hwbm_oracle")
    T, E, pi = np.eye(144), np.full((144, 36), 1 / 36), np.full(144, 1 / 144)
    canon = np.random.default_rng(1).integers(0, 36, size=(4, 32)).astype(np.uint8)
    c0 = canon.copy()
    a = o.tier2_functionals(T, E, pi, canon)
    b = o.tier2_functionals(T, E, pi, canon)
    assert np.array_equal(canon, c0)
    for k in a:
        assert np.array_equal(a[k], b[k])
