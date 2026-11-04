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


def kr3(cal: dict, val: dict, rng: np.random.Generator, draws: int = 200) -> dict:
    """KR3: a carrier fitted on the SHA-phase decoy must not give a lower bound of the radius
    increment for kappa above M on VAL. cal/val: a, canon32, mu1, kappa. Only pass/fail leaves
    the caller unsealed; the value is returned for the sealed file."""
    phi = k4b_scores.sha_phase(cal["canon32"])
    carrier = car.fit_carrier(cal["a"], phi, np.ones(len(phi), bool))
    cc, cv = (car.carrier_coords(carrier, x["a"])["c"] for x in (cal, val))
    D = car.fit_D(cc, cal["mu1"])
    r = [np.linalg.norm(c @ D.T, axis=1)[:, None] for c in (cc, cv)]
    ph = [orc.harmonic_basis(k4b_scores.sha_phase(x["canon32"]), 1) for x in (cal, val)]
    plan, V = prb.make_plan(len(phi)), est.variance_norm(cal["kappa"][:, None])
    mb, mf = (prb.select_and_fit(np.hstack(x), cal["kappa"][:, None], plan)
              for x in ((ph[0],), (ph[0], r[0])))
    lb = est.row_loss(val["kappa"][:, None], prb.clip_unit(prb.predict(mb, ph[1])))
    pf = prb.predict(mf, np.hstack((ph[1], r[1])))
    lf = est.row_loss(val["kappa"][:, None], prb.clip_unit(pf))
    g = est.increment(lb, lf, V)
    bs = np.array([g[idx].mean() for idx in inf.index_stream(len(g), draws, rng)])
    lower = float(g.mean() - 1.645 * bs.std(ddof=1))
    return {"pass": lower <= M, "sealed_value": float(g.mean()), "sealed_lower": lower}
