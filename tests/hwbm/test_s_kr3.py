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
