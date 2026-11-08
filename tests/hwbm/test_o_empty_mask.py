"""Job 0309 F-2: an empty eligible mask is an outcome, not an exception (real functions)."""

from __future__ import annotations  # noqa: I001

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb

OUT = "INCONCLUSIVE/ORACLE_INELIGIBLE"


def _sets():
    dry, jobs, cfg = hb("hwbm_dry"), hb("hwbm_jobs"), hb("hwbm_config")
    env = dry.dry_env(1)
    tag = dry.TAG
    sets, carrier, head = jobs._model_sets(env, tag, 0, (("cal", 1500), ("val", 800)))
    cal, val = sets["cal"], sets["val"]
    val = dict(val, kappa=np.zeros_like(val["kappa"]))  # no row is above TAU0: empty mask
    return env, tag, cal, val, carrier, head, cfg


def test_sup_e1_logs_an_empty_mask_as_its_outcome():
    gt = hb("hwbm_gates")
    env, tag, cal, val, carrier, _h, _c = _sets()
    out = gt.sup_e1(env["proc"](tag), "0", 0, cal, val, carrier)
    assert out["_outcome"] == OUT and out["F_D"] == 0.0 and out["dose_ok"] is False
    assert out["reason"] == "empty eligible mask"


def test_empty_mask_runs_the_real_intervention_chain_to_nan_statistics():
    sup, iv, pl, est = hb("hwbm_support"), hb("hwbm_intervention"), hb("hwbm_placebo"), \
        hb("hwbm_estimands")
    known, cfg = hb("hwbm_known"), hb("hwbm_config")
    env, tag, cal, val, carrier, head, _ = _sets()
    p = env["proc"](tag)
    fit = sup.fit_support(cal["a"], cal["canon"][:, 31])
    ref = iv.oracle_reference(val["orc"]["b32"], p["T"], p["E"], 1 + cfg.DOSE, 1 - cfg.DOSE)
    frames = pl.placebo_frames(carrier.B1, cfg.MASTERS["placebo"], "k", "0")
    ir = sup.intervention_rows(val["a"], carrier, val["c"], val["canon"][:, 31], ref, val["kappa"],
                               frames, lambda rep: env["logits"](tag, 0, rep), head, fit)
    assert ir["support"]["status"] == OUT and not ir["interv"]["mask"].any()
    assert np.isnan(ir["max_placebo"]) and ir["fallback_rate"] == 0.0
    rng = np.random.default_rng(3)
    out = known.run_pipeline(cal, val, rng, 20, interv=ir["interv"])  # no exception
    th = dict(zip(est.STAT_ORDER, out["theta"]))
    for s in est.FAMILIES["intervention"]:
        if s != "coverage":
            assert np.isnan(th[s]), s
    assert th["coverage"] == 0.0
