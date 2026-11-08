"""Job 0311 G-4: e1_suffix is a required E2 release key; E2 refuses a ladder whose N* differs
from the release N."""

from __future__ import annotations  # noqa: I001

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate


def test_e1_suffix_is_required_for_e2_and_may_be_empty():
    rl = hb("hwbm_release")
    assert "e1_suffix" in rl.STAGE_KEYS["E2"] and "e1_suffix" not in rl.STAGE_KEYS["E1"]
    full = dict.fromkeys(rl.STAGE_KEYS["E2"], "x")
    assert rl.missing_for(dict(full, e1_suffix=""), "E2") == []
    assert rl.missing_for({k: v for k, v in full.items() if k != "e1_suffix"}, "E2") == [
        "e1_suffix"]
    assert rl.missing_for(dict(full, e1_suffix=None), "E2") == ["e1_suffix"]


def _stage(n_release, n_star, dry):
    jobs, dry_m = hb("hwbm_jobs"), hb("hwbm_dry")
    env = dry_m.dry_env(1)
    env["p1"] = lambda: {"N_f": {}, "N_star": n_star}
    env["gates"] = {n: (lambda *a, **k: {}) for n in ("H2F", "T-PRE")}
    ctx = jobs.StageContext("j311", "E2", Path("unused"), {"N": n_release, "accept": True},
                            "s", dry, "", None, "j311-E2", 1e9)
    log = type("L", (), {"add": lambda self, *a, **k: None})()
    return jobs.stage_E2(ctx, env, log)


def test_e2_refuses_a_release_n_that_differs_from_the_ladder_n_star():
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        _stage(16384, 8192, False)
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        _stage(8192, None, False)
