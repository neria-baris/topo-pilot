"""Job 0310 F-10: KR3 is the G_{R|C} statistic of the design with a decoy carrier (pass/fail)."""

from __future__ import annotations  # noqa: I001

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb


def _kr3(scenario):
    dry, jobs, kc = hb("hwbm_dry"), hb("hwbm_jobs"), hb("hwbm_kcr")
    sets, _, _ = jobs._model_sets(dry.dry_env(scenario), dry.TAG, 0,
                                  (("cal", 1500), ("val", 800)))
    f = lambda x: {**x, "canon32": x["canon"]}  # noqa: E731
    return kc.kr3(f(sets["cal"]), f(sets["val"]), np.random.default_rng(1))


@pytest.mark.parametrize("scenario", [2, 3])
def test_kr3_passes_where_the_radius_adds_nothing_beyond_the_confounds(scenario):
    out = _kr3(scenario)  # angle-only and confound-radius planted models
    assert out["pass"] is True and out["sealed_lower"] <= hb("hwbm_config").M_MARGIN


def test_kr3_on_the_dry_moment_code_model_now_passes_with_the_decoy_group_6():
    # with the decoy carrier's own group 6 (norm of a_perp) in the baseline, the moment-code dry
    # model no longer fails the control (job 0310 ruling; it failed with the real carrier's group 6)
    assert _kr3(1)["pass"] is True


def _planted_rows(n, rng, true_carrier=True):
    """Job 0311 G-1: the decoy IS the true carrier. canon random, phi = sha_phase(canon), kappa
    independent of canon, mu1 = kappa e^{i phi}; a by the dry moment recipe (c = mu A_MIX, B1
    scale 6, lognormal complement noise)."""
    dry, ln, ks = hb("hwbm_dry"), hb("hwbm_ln"), hb("k4b_scores")
    canon = rng.integers(0, 36, size=(n, 32)).astype(np.uint8)
    phi = ks.sha_phase(canon)
    kap = rng.uniform(0.1, 0.9, size=n)
    mu = kap * np.exp(1j * phi)
    B1 = np.zeros((dry.D, 2))
    B1[0, 0] = B1[1, 1] = 6.0
    a = (np.column_stack((mu.real, mu.imag)) @ dry.A_MIX.T) @ B1.T
    z = rng.normal(size=(n, dry.D - 2))
    a[:, 2:] += 1.5 * np.exp(0.5 * rng.normal(size=(n, 1))) * (z - z.mean(axis=1, keepdims=True))
    sig = np.zeros((n, 4))
    sig[:, 3] = ln.sigma(a, 100.0)
    return {"a": a, "canon32": canon, "mu1": mu, "kappa": kap, "tier1": {6: sig},
            "tier2": {"t": rng.normal(size=n)}}


def test_kr3_fires_when_the_decoy_is_the_true_carrier():
    rng = np.random.default_rng(7)
    cal, val = _planted_rows(1500, rng), _planted_rows(800, rng)
    out = hb("hwbm_kcr").kr3(cal, val, np.random.default_rng(1))
    assert out["pass"] is False
