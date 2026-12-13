"""HWBM stage E1 (split out of hwbm_jobs by size; hwbm_jobs re-exports these names): the per-world
gates, every learned model's validation statistics and the P1 ladder (API_CONTRACT.md section 17;
design D sections 7.3, 8.1). Job 0309: the VAL intervention rows (F-7), the O-gate exclusions
from the ladder (F-8), the LRN record (F-6) and the sealed KR3 values (F-4).
"""

from __future__ import annotations  # noqa: I001

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_carrier as car
import hwbm_estimands as est
import hwbm_gates as gt
import hwbm_inference as inf
import hwbm_intervention as iv
import hwbm_known as known
import hwbm_ln as ln
import hwbm_numbound as nb
import hwbm_oracle as orc
import hwbm_placebo as pl
import hwbm_support as sup
import numpy as np
from c1_records import C1GateFailure
from hwbm_records import atomic_json, stage_dir

from topo_pilot.contracts import SeedTree

_scoped_eps = nb.scoped_eps  # eps_used = max(table, eps_run); NoBound or > M/100: family only


def _log_numerical(log, numerical, run) -> None:
    if numerical:
        log.add("NUM-CERT", "FAIL", "INCONCLUSIVE/NUMERICAL", scope="family",
                values={"families": numerical, "eps_run_over_limit": nb.over_limit(run),
                        "limit": nb.limit()})


def o_excluded(o: dict) -> list:
    """Statistic names that carry no claim in a world from its O gates (design 8.1; job 0309 F-8):
    O-2 or O-3 false: the kappa increments G_R, G_RC, G_RC_T2 (E1, E_prec stay: 8.1), the
    confound and the intervention families; O-4 false: dE; O-5(k) false: harmonic k; O-6 not
    licensed: the intervention family. They stay in Theta and are reported."""
    fam, out = est.FAMILIES, set()
    if not (o.get("O-2") and o.get("O-3")):
        out |= {"G_R", "G_RC", "G_RC_T2", *fam["confound"], *fam["intervention"]}
    if not o.get("O-4"):
        out.add("dE")
    for k in (2, 3):
        if not (o.get("O-5") or {}).get(k, False):
            out |= set(fam[f"harmonic{k}"])
    if o.get("O-6") is None:
        out |= set(fam["intervention"])
    return sorted(out)


def _model_sets(env, tag, k, roles):
    """Carrier fitted on the first role (CAL; CR gate) and the row sets of every role."""
    p, head, out, carrier = env["proc"](tag), env["head"](tag, k), {}, None
    for role, n in roles:
        canon = env["sample"](tag, role, n, 0)
        r = orc.oracle_rows(p["T"], p["E"], p["pi"], canon)
        md = env["model_rows"](tag, k, role, canon)
        if carrier is None:
            carrier = car.fit_carrier(md["a"], md["phi"], md["supported"])
        t2 = orc.tier2_functionals(p["T"], p["E"], p["pi"], canon)
        sig = ln.sigma(md["a"], head["eps"])
        out[role] = dict(car.model_rowset(r, t2, canon, md, carrier, sig),
                         canon=canon, md=md, orc=r)
    return out, carrier, head


def _val_interv(env, tag, k, key, cal, val, carrier, head, cache):
    """The intervention rows on VAL through the same path as E2 (F-7), or None on an empty
    eligible mask (the family is then unavailable: NaN statistics)."""
    p, w32 = env["proc"](tag), val["canon"][:, 31]
    try:  # G-7: SUP is scoped to the model (8.1); a failed recomputation leaves its family out
        fit = cache["fit"] if "fit" in cache else sup.fit_support(cal["a"], cal["canon"][:, 31])
        ref = cache["ref"] if "ref" in cache else iv.oracle_reference(
            val["orc"]["b32"], p["T"], p["E"], 1 + cfg.DOSE, 1 - cfg.DOSE)
        frames = cache["frames"] if "frames" in cache else pl.placebo_frames(
            carrier.B1, cfg.MASTERS["placebo"], key, str(k))
    except C1GateFailure:
        return None
    if not iv.eligibility(ref["q_plus"], ref["q_nat"], ref["q_minus"], val["kappa"],
                          ref["feasible"]).any():
        return None
    return sup.intervention_rows(val["a"], carrier, val["c"], w32, ref, val["kappa"], frames,
                                 lambda rep: env["logits"](tag, k, rep), head, fit)["interv"]


def _e1_world(ctx, env, log, tag, rows):
    """One world of E1: its gates and every learned model's validation statistics."""
    key, hats, boots, names, runs = cfg.world_key(tag), [], [], [], {}
    for name in ("H1", "H2", "ORC"):
        gt.run(ctx, env, log, name, tag, *(() if name == "H1" else (rows,)), world=tag)
    excl = o_excluded(env["o_gates"](tag))
    off = set(est.FAMILIES["intervention"]) <= set(excl)  # F-8: the family has no claim here
    out_excl = []
    for k in env["models"][tag]:
        status = env["learning"](tag, k)
        vals = env.get("learning_values", lambda t, kk: {})(tag, k)
        if status != "PASS":
            log.add("LRN", "FAIL", "INCONCLUSIVE/NOT_LEARNED", tag, k, "model", vals)
            continue
        log.add("LRN", "PASS", None, tag, k, "model", vals)
        sets, carrier, head = _model_sets(env, tag, k, (("cal", rows["cal"]), ("val", rows["val"])))
        cal, val = sets["cal"], sets["val"]
        gt.run(ctx, env, log, "CF", tag, k, sets, world=tag, model=k)
        gt.run(ctx, env, log, "CR", carrier, val["md"]["a"], world=tag, model=k)
        gauge = car.fit_gauge(cal["c"], cal["md"]["phi"], cal["md"]["supported"])
        agree = car.chart_agreement(val["c"], val["md"]["phi"], val["md"]["supported"], gauge)
        ok = agree >= cfg.CFID_MIN
        why = None if ok else "INCONCLUSIVE/CARRIER_UNAVAILABLE"
        log.add("CFID", "PASS" if ok else "FAIL", why, tag, k, "world", {"agreement": agree})
        if not ok:
            cfg.fail("INCONCLUSIVE/CARRIER_UNAVAILABLE", f"CFID {tag}/{k}")
        gt.run(ctx, env, log, "KC-R", tag, k, carrier, head, sets, world=tag, model=k)
        cache = {}
        gt.run(ctx, env, log, "SUP", tag, k, cal, val, carrier, cache, world=tag, model=k)
        interv = None if off else _val_interv(env, tag, k, key, cal, val, carrier, head, cache)
        rng = SeedTree(cfg.MASTERS["valprec"]).generator("boot", cfg.SCOPE, key)
        out = known.run_pipeline(cal, val, rng, env.get("B_val", cfg.B_VAL), interv=interv)
        hats.append(out["theta"])
        boots.append(out["boot"])
        names += [f"{tag}:{k}:{s}" for s in est.STAT_ORDER]
        out_excl += [f"{tag}:{k}:{s}" for s in excl]
        runs.update(zip(names[-len(est.STAT_ORDER):], out["eps_run"]))
    return hats, boots, names, runs, out_excl


def stage_E1(ctx, env, log, worlds=None) -> dict:
    rows = dict(env.get("rows", cfg.ROWS))
    gt.require(ctx, env, log, gt.REAL_E1)  # real env: every gate wired, else FAIL_TECHNICAL
    gt.run(ctx, env, log, "G0")
    hats, boots, names, runs, excl, wf = [], [], [], {}, [], gt.WorldFailures(log)
    todo = tuple(worlds or env["worlds"])
    for tag in todo:
        with wf.guard(tag):  # a world-scope gate failure drops this world's cohort only (D 8.1)
            h, b, n, r, x = _e1_world(ctx, env, log, tag, rows)
            runs.update(r)
            hats += h
            boots += b
            names += n
            excl += x
    failures = wf.finish(stage_dir(ctx), len(todo))
    if not hats:
        cfg.fail("INCONCLUSIVE/NOT_LEARNED", "no model reached P1")
    hat, boot = np.concatenate(hats), np.hstack(boots)
    rep = inf.centred_val_report(boot, hat)
    se = dict(zip(names, rep["se_V"]))
    live = [n for n in names if n not in set(excl)]  # excluded statistics carry no claim (F-8)
    eps, numerical = _scoped_eps(env, live, runs)
    _log_numerical(log, numerical, runs)
    fams = {}
    for n in names:
        fams.setdefault(est.ESTIMANDS[n.split(":")[-1]].family, []).append(n)
    delta = {n: inf.delta_for(n.split(":")[-1]) for n in names}
    rung = inf.rung_rule(fams, se, rep["c_alpha_V"], eps, delta, cfg.M_MARGIN, excluded=excl)
    for fam in numerical:
        rung["N_f"][fam] = "INCONCLUSIVE/NUMERICAL"
    p1 = {"numerical_families": numerical, "se_V": {n: float(v) for n, v in se.items()},
          "c_alpha_V": rep["c_alpha_V"], "excluded": sorted(excl),
          "zero_se": [names[i] for i in rep["zero_se"]], "N_f": rung["N_f"],
          "N_star": rung["N_star"]}
    reached = sorted({n.rsplit(":", 1)[0] for n in names})  # H-2: names and statuses only
    cause = {f["world"]: f["status"] for f in failures}
    p1["reached"] = reached
    p1["not_reached"] = {f"{t}:{k}": cause.get(t, "INCONCLUSIVE/NOT_LEARNED")
                         for t in todo for k in env["models"][t] if f"{t}:{k}" not in reached}
    inf.check_unsealed_hwbm(p1)
    log.add("P1", values={"N_star": rung["N_star"], "N_f": rung["N_f"]})
    atomic_json(stage_dir(ctx) / "p1.json", p1)
    sha = inf.write_sealed_hwbm(ctx.store, {
        "protocol_sha256": ctx.release.get("protocol_sha256", ""),
        "means": dict(zip(names, hat)), "signed_effects": {},
        "model_comparisons": env.get("sealed_extra", dict)()})  # KR3 decoy values (F-4)
    return {"outputs": ["p1.json"], "n_star": rung["N_star"], "sealed_sha256": sha,
            "world_failures": failures}
