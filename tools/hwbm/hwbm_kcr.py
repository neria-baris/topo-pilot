"""HWBM real-activation known cases KR1-KR3 (moved verbatim out of hwbm_known to keep every
module within 400 lines; hwbm_known re-exports kc_r and kr3)."""

from __future__ import annotations  # noqa: I001

import copy

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_carrier as car
import hwbm_estimands as est
import hwbm_inference as inf
import hwbm_intervention as iv
import hwbm_ln as ln
import hwbm_oracle as orc
import hwbm_probes as prb
import k4b_scores
import numpy as np

M = cfg.M_MARGIN


def kc_r(model64, basis: dict, B1: np.ndarray, rows: dict, policy) -> dict:
    """KR1/KR2 (annihilating head patched at resid_post_3 / ln_final_out) on the real model."""
    import c2_model

    a = c2_model.activations3(model64, rows["inputs"])
    a3, u = a["resid_post_3"], a["ln_final_out"]
    Wp = ln.annihilating_head(basis["WU"], basis["gamma"], B1)
    edit = copy.deepcopy(model64)
    edit.unembed.weight.data = edit.unembed.weight.data.new_tensor(Wp)  # keeps float64
    a0 = a3.mean(axis=0)
    c = (a3 - a0) @ np.linalg.pinv(B1).T
    ap, _ = iv.dose_states(a3, a0, B1, c, cfg.DOSE)
    got = iv.patched_logits_at(edit, rows["inputs"], "resid_post_3", ap, policy, "kc_r")
    cf = ln.ln_mediated_logits(Wp, a3, ap, basis["gamma"], basis["beta"], basis["ln_eps"])
    kr1 = ln.relative_agreement(got, cf)
    J = np.eye(a3.shape[1]) - 1.0 / a3.shape[1]
    dl = ln.direct_ln_patch_delta(basis["gamma"], J, B1, c, ln.sigma(a3, basis["ln_eps"]), cfg.DOSE)
    at = lambda rep: iv.patched_logits_at(edit, rows["inputs"], "ln_final_out", rep, policy, "kc_r")  # noqa: E731
    kr2 = float(np.abs(at(u + dl) - at(u)).max())
    return {"KR1": {"pass": kr1 <= 1e-9, "value": kr1}, "KR2": {"pass": kr2 <= 1e-12, "value": kr2}}


def _decoy_cx(x: dict, cc: dict, D: np.ndarray, zmed: float, a0: np.ndarray) -> dict:
    """Predictor-set input of one role under the decoy carrier: the decoy coordinates, their
    moment-estimate radius, and the confound groups 1-8 from hwbm_oracle.confound_tier1 (the
    function that builds them for the real carrier) with the decoy a0, a_perp and phase; sigma
    does not depend on the carrier and is taken from the row set. Tier 2 is the row set's."""
    _z, mh, r = car.moment_estimate(D, cc["c"], zmed)
    t1 = orc.confound_tier1(x["canon32"], x["a"], a0, cc["a_perp"], x["tier1"][6][:, 3], mh)
    return {"c": cc["c"], "r": r, "a_perp": cc["a_perp"], "n_coord": cc["n"], "tier1": t1,
            "tier2": x["tier2"], "mu1": x["mu1"], "maxent_mk": {}}


def kr3(cal: dict, val: dict, rng: np.random.Generator, draws: int = 200) -> dict:
    """KR3 (design l.223): G_{R|C} of hwbm_estimands (kappa; sets C and C+r, the same probe
    plan) with the carrier fitted on the SHA-phase decoy in place of the real one: r and the
    confound groups, including the carrier-dependent group 6 and group 8, come from that carrier
    through hwbm_oracle.confound_tier1; Tier 2 is the row set's. It must not give a lower bound
    above M on VAL. cal/val: a, canon32, mu1, kappa, tier1, tier2. Only pass/fail leaves the
    caller unsealed; the value is returned for sealing."""
    phi = k4b_scores.sha_phase(cal["canon32"])
    carrier = car.fit_carrier(cal["a"], phi, np.ones(len(phi), bool))
    cc = [car.carrier_coords(carrier, x["a"]) for x in (cal, val)]
    D = car.fit_D(cc[0]["c"], cal["mu1"])
    zmed = float(np.median(np.abs(cc[0]["c"] @ D.T @ np.array([1, 1j]))))
    sc, sv = (prb.predictor_sets(_decoy_cx(x, c, D, zmed, carrier.a0))[0]
              for x, c in zip((cal, val), cc))
    y, plan = cal["kappa"][:, None], prb.make_plan(len(phi))
    V = est.variance_norm(y)
    mb, mf = (prb.select_and_fit(sc[s], y, plan) for s in ("C", "C_r"))
    yv = val["kappa"][:, None]
    lb = est.row_loss(yv, prb.clip_unit(prb.predict(mb, sv["C"])))
    lf = est.row_loss(yv, prb.clip_unit(prb.predict(mf, sv["C_r"])))
    g = est.increment(lb, lf, V)
    bs = np.array([g[idx].mean() for idx in inf.index_stream(len(g), draws, rng)])
    lower = float(g.mean() - 1.645 * bs.std(ddof=1))
    return {"pass": lower <= M, "sealed_value": float(g.mean()), "sealed_lower": lower}
