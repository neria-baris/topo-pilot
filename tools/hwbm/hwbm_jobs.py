"""HWBM stage drivers and stage records (API_CONTRACT.md section 17; design D sections 8, 9, 14).

Each stage is one metered job. The drivers take the world/model/data access through an `env`
mapping of callables so the same driver runs on the synthetic dry environment
(hwbm_dry) and on the real roots; the real-root env is bound at the execution freeze.
"""

from __future__ import annotations  # noqa: I001

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_decide as dec
import hwbm_estimands as est
import hwbm_gates as gt
import hwbm_inference as inf
import hwbm_intervention as iv
import hwbm_known as known
import hwbm_placebo as pl
import hwbm_registry as reg
import hwbm_support as sup
import numpy as np
from c1_records import C1GateFailure
from hwbm_estage import (  # noqa: F401  (moved: 400-line limit)
    _e1_world,
    _log_numerical,
    _model_sets,
    _scoped_eps,
    stage_E1,
)
from hwbm_records import (  # noqa: F401
    Gates,
    StageContext,
    _now,
    atomic_json,
    sha256_file,
    stage_dir,
)
from hwbm_registry import (  # noqa: F401
    data_generator,
    end_gate,
    gate_pf,
    gate_s0,
    sample_role,
    t_pre,
    world_process,
)
from hwbm_s0 import gate as s0_gate
from hwbm_stage_o import O_NAMES, stage_O  # noqa: F401

from topo_pilot.contracts import SeedTree

PF_BASETEMP_ROOT = Path("X:/Downloads/hwbm-pytest")  # outside the root and topo-scratch (F-1)
STAGES = ("JB1", "O", "JB2", "KC", "ID_REG1", "E1", "REL", "E2", "EXPORT")

# ------------------------------------------------------------------------- suites, KC, ID+REG1
def _suite(ctx, env, log, which):
    run = env.get("suite")
    if run:
        rc = run(which)
    else:
        bt = PF_BASETEMP_ROOT / f"test_hwbm-{ctx.job_id}{ctx.attempt_suffix}"
        PF_BASETEMP_ROOT.mkdir(parents=True, exist_ok=True)
        files = [str(f) for d in ("tools/hwbm", "tests/hwbm")
                 for f in sorted((cfg.REPO / d).glob("*.py"))]  # PF: 400-line limit
        gate_pf({"files": files, "root": str(ctx.store.parent), "basetemps": [str(bt)]})
        rc = subprocess.call(
            [sys.executable, "-m", "pytest", "tests/hwbm", "-q", "-x", "-p", "no:cacheprovider",
             "--basetemp", str(bt)], cwd=cfg.REPO)
    log.add("PF", "PASS" if rc == 0 else "FAIL", None if rc == 0 else "INVALID")
    return {"outputs": [], "n_star": None} if rc == 0 else cfg.fail("INVALID", f"{which}: rc {rc}")


def stage_JB1(ctx, env, log) -> dict:
    """Oracle-phase suites, then the NUM-CERT table (D 8, 14): written to <store>/stages/JB1/
    num_cert.json, its sha256 in the stage record. Nothing is written into the repo."""
    _suite(ctx, env, log, "JB1")
    import hwbm_numcert as nc  # lazy: imports hwbm_dry's environments

    table = env["num_cert"]() if "num_cert" in env else nc.compute(_model_sets)  # env: tests only
    atomic_json(stage_dir(ctx) / inf.NUM_CERT_FILE, table)
    sha = sha256_file(stage_dir(ctx) / inf.NUM_CERT_FILE)
    log.add("NUM-CERT", values={"sha256": sha, "n_bounds": len(table["eps"]),
                                "omitted": table["omitted_nonfinite"]})
    return {"outputs": [inf.NUM_CERT_FILE], "n_star": None, "num_cert_sha256": sha}


def stage_KC(ctx, env, log) -> dict:
    rng = np.random.default_rng(cfg.MASTERS["dry"])
    for c in list(known._KS) + ["KI1", "KI2a", "KI2b", "KI2c", "KI2d", "KI3", "KI4", "KI5", "KI6"]:
        kc = known.make_ks(c, rng, 3000) if c.startswith("KS") else known.make_ki(c, rng, 1500)
        log.add("KC", values={"case": c, **known.run_known_case(kc)})
    known.run_known_case(known.make_kp())
    toks = [str(v) for v in (*cfg.MASTERS.values(), *range(640201, 640221),
                             *range(649941, 649961))]
    hits = reg.namespace_search(cfg.REPO, toks, env.get("exclude", ("tools/hwbm", "tests/hwbm")))
    if hits:
        cfg.fail("FAIL_TECHNICAL/KNOWN_CASE", f"namespace collisions: {hits[:3]}")
    return {"outputs": [], "n_star": None}


def _registry_pass(env, log, version, gate) -> dict:
    """Build/check the registry; any status other than PASS is the stage's failure (F-8)."""
    man = env["registry"](version)
    st = man.get("status")
    if gate != "REL" or st != "PASS":  # REL's own line is written by the stage on success
        log.add(gate, "PASS" if st == "PASS" else "FAIL", None if st == "PASS" else st,
                values={"status": st})
    if st != "PASS":
        cfg.fail(st if st in cfg.STATUSES else reg.INCOMPLETE, f"{version} status {st!r}")
    return man


def stage_ID_REG1(ctx, env, log) -> dict:
    wf = gt.WorldFailures(log)
    for tag in env["worlds"]:
        with wf.guard(tag):
            ok = env["identity"](tag)
            log.add("H1", "PASS" if ok else "FAIL", None if ok else "FAIL_TECHNICAL/IDENTITY",
                    world=tag, scope="world")
            if not ok:
                cfg.fail("FAIL_TECHNICAL/IDENTITY", f"H1 {tag}")
    failures = wf.finish(stage_dir(ctx), len(env["worlds"]))
    _registry_pass(env, log, "K-REG1", "REG1")
    ref = env["registry_ref"]("K-REG1") if "registry_ref" in env else None
    return {"outputs": [], "n_star": None, "registry": ref, "world_failures": failures}


def stage_REL(ctx, env, log) -> dict:
    if not ctx.release.get("accept"):
        cfg.fail("INCONCLUSIVE/AUTHORITY", "REL: coordinator ACCEPT absent")
    man = _registry_pass(env, log, "K-REG2", "REL")
    if gt.run(ctx, env, log, "REL") is None:  # real env: ACCEPT, N*, REG2 sha, worker session
        log.add("REL", values={"status": man.get("status")})
    ref = env["registry_ref"]("K-REG2") if "registry_ref" in env else None
    return {"outputs": [], "n_star": ctx.release.get("N"), "registry": ref}


# ----------------------------------------------------------------------------------- E1 and E2
def stage_E2(ctx, env, log, n_star=None) -> dict:
    n_star = n_star or ctx.release.get("N")
    if n_star not in cfg.TEST_RUNGS and not env.get("n_test"):
        cfg.fail("INVALID", "E2 needs N* from the release")
    nt, rows, recs = env.get("n_test", n_star), dict(env.get("rows", cfg.ROWS)), {}
    gt.require(ctx, env, log, gt.REAL_E2)
    # E1's P1 ladder (release key e1_suffix, like jb1_suffix): failed families stay report-only
    if not ctx.dry and not isinstance(ctx.release.get("e1_suffix"), str):  # H-4
        cfg.fail("INCONCLUSIVE/AUTHORITY", "E2 needs the release key e1_suffix (a string)")
    p1 = env["p1"]() if "p1" in env else inf.load_p1(ctx.store, ctx.release.get("e1_suffix", ""))
    reached = p1.get("reached")  # H-2: E1's reached models; absent only in a dry hand-made ladder
    if reached is None and not ctx.dry:
        cfg.fail("INCONCLUSIVE/AUTHORITY", "E1's p1.json lacks 'reached'")
    if not ctx.dry and p1.get("N_star") != ctx.release.get("N"):  # G-4: a stale ladder
        cfg.fail("INCONCLUSIVE/AUTHORITY", "release N differs from the N* of E1's p1.json")
    wf = gt.WorldFailures(log)
    skipped, attempted, ran = {}, 0, {}
    for tag in env["worlds"]:
        todo = [k for k in env["models"][tag] if reached is None or f"{tag}:{k}" in reached]
        for k in env["models"][tag]:
            if k not in todo:  # not reached in E1: no TEST rows, a failed record (8.1)
                cause = (p1.get("not_reached") or {}).get(f"{tag}:{k}", "INCONCLUSIVE/NOT_LEARNED")
                skipped[f"{tag}:{k}"] = dec.failed_record(tag, k, cause)
                atomic_json(stage_dir(ctx) / f"outcome_{tag.replace('*', 'S')}_{k}.json",
                            skipped[f"{tag}:{k}"])
        if not todo:
            continue
        attempted += 1
        ran[tag] = todo
        with wf.guard(tag):  # a world-scope gate failure drops this world's cohort only (D 8.1)
            recs.update(_e2_world(ctx, env, log, tag, nt, rows, todo))
    if not attempted:
        cfg.fail("INCONCLUSIVE/AUTHORITY", "E2: E1's p1.json reaches no model of any world")
    failures = wf.finish(stage_dir(ctx), attempted)  # J-2: the worlds actually attempted
    for f in failures:  # J-5: a world dropped in E2 is reported like one dropped in E1
        for k in ran[f["world"]]:
            path = stage_dir(ctx) / f"outcome_{f['world'].replace('*', 'S')}_{k}.json"
            if not path.exists():
                skipped[f"{f['world']}:{k}"] = dec.failed_record(f["world"], k, f["status"])
                atomic_json(path, skipped[f"{f['world']}:{k}"])
    keys = list(recs)
    hat = np.concatenate([recs[x][0]["theta"] for x in keys])
    names = [f"{t}:{k}:{s}" for t, k in keys for s in est.STAT_ORDER]
    runs = {nm: r for nm, r in zip(names, np.concatenate([recs[x][0]["eps_run"] for x in keys]))}
    eps_by, numerical = _scoped_eps(env, names, runs)
    _log_numerical(log, numerical, runs)
    eps = np.array([eps_by[nm] for nm in names])
    res = _e2_endpoint(ctx, env, log, recs, keys, hat, eps, nt, failures, numerical, p1)
    res["outcomes"].update(skipped)
    return res


def _e2_world(ctx, env, log, tag, nt, rows, models=None) -> dict:
    """One world of E2: H2F, then per model T-PRE, the intervention rows and the pipeline."""
    key, p, recs = cfg.world_key(tag), env["proc"](tag), {}
    gt.run(ctx, env, log, "H2F", tag, nt, world=tag)
    for k in (env["models"][tag] if models is None else models):
        sets, carrier, head = _model_sets(env, tag, k, (("cal", rows["cal"]), ("test", nt)))
        tst, cal = sets["test"], sets["cal"]
        gt.run(ctx, env, log, "T-PRE", tag, k, tst, rows["val"], world=tag, model=k)
        fit = sup.fit_support(cal["a"], cal["canon"][:, 31])
        ref = iv.oracle_reference(tst["orc"]["b32"], p["T"], p["E"], 1 + cfg.DOSE, 1 - cfg.DOSE)
        frames = pl.placebo_frames(carrier.B1, cfg.MASTERS["placebo"], key, str(k))
        ir = sup.intervention_rows(
            tst["a"], carrier, tst["c"], tst["canon"][:, 31], ref, tst["kappa"], frames,
            lambda rep, t=tag, kk=k: env["logits"](t, kk, rep), head, fit)
        st = ir["support"]["status"]
        log.add("SUP", "PASS" if st == "PASS" else "FAIL", None if st == "PASS" else st,
                tag, k, "model")
        rng = SeedTree(cfg.MASTERS["endpoint"]).generator("boot", cfg.SCOPE, key)
        out = known.run_pipeline(cal, tst, rng, env.get("B_end", cfg.B_END),
                                 interv=ir["interv"], report_only=True)  # A1: endpoint only
        recs[(tag, k)] = (out, ir)
    return recs


def _e2_endpoint(ctx, env, log, recs, keys, hat, eps, nt, failures, numerical=(), p1=None) -> dict:
    reached = (p1 or {}).get("reached")
    if reached is not None and any(f"{t}:{k}" not in reached for t, k in keys):
        cfg.fail("INCONCLUSIVE/AUTHORITY", "an outcome for a model E1 did not reach")  # H-2 guard
    bd = inf.simultaneous_bounds(hat, np.hstack([recs[x][0]["boot"] for x in keys]), eps,
                                 alpha=0.05)
    J, outcomes = len(est.STAT_ORDER), {}
    # F-9: a family that failed P1 is report-only, no licence
    p1_dis, p1_why = dec.p1_disabled((p1 or {}).get("N_f", {}))
    for i, (tag, k) in enumerate(keys):
        sl, ir = slice(i * J, (i + 1) * J), recs[(tag, k)][1]
        stats = {s: {"estimate": float(hat[sl][j]), "lower": float(bd["lower"][sl][j]),
                     "upper": float(bd["upper"][sl][j])} for j, s in enumerate(est.STAT_ORDER)}
        gates = {"CFID": True, "SUP": ir["support"]["status"] == "PASS",
                 "disabled": (["intervention"] if ir["degenerate"] else []) + p1_dis,
                 "disabled_causes": p1_why,
                 "max_placebo": ir["max_placebo"]}
        og = env["o_gates"](tag)
        res = dec.classify_model(stats, gates, og, {"M": cfg.M_MARGIN})
        res.update(world=tag, model=k, n_test=nt, stats=stats, c_alpha=float(bd["c_alpha"]),
                   eps={s: float(eps[sl][j]) for j, s in enumerate(est.STAT_ORDER)},
                   zero_se=[s for j, s in enumerate(est.STAT_ORDER) if bd["flag"][sl][j]],
                   coverage=stats["coverage"]["estimate"], licence_tier=og.get("O-6"))  # H-1
        res["numerical_families"] = list(numerical)
        res.update(max_placebo=ir["max_placebo"], degenerate=bool(ir["degenerate"]),
                   sup=ir["support"]["status"], disabled=list(gates["disabled"]),
                   disabled_causes=dict(p1_why), fallback_rate=ir["fallback_rate"])  # J-4
        res["report_only"] = recs[(tag, k)][0]["report_only"]  # amendment 1 A1: not in Theta
        outcomes[f"{tag}:{k}"] = res
        atomic_json(stage_dir(ctx) / f"outcome_{tag.replace('*', 'S')}_{k}.json", res)
    end_gate({"c_alpha": float(bd["c_alpha"])})
    sealed = inf.open_sealed(ctx.store, True)
    log.add("END", values={"n_star": nt})
    outs = [f.name for f in stage_dir(ctx).glob("outcome_*.json")]
    return {"outputs": outs, "n_star": nt, "outcomes": outcomes, "world_failures": failures,
            **sealed}


def stage_export(ctx, env, log) -> dict:
    suf = ctx.release.get("e2_suffix")  # H-5: E2's attempt directory, "" allowed
    if not isinstance(suf, str) and not ctx.dry:
        cfg.fail("INCONCLUSIVE/AUTHORITY", "EXPORT needs the release key e2_suffix (a string)")
    d = ctx.store / "stages" / ("E2" + (f"_{suf}" if suf else ""))
    files = sorted(d.glob("outcome_*.json"))
    if not files:
        cfg.fail("INCONCLUSIVE/AUTHORITY", "EXPORT: no E2 outcome files")
    try:  # J-1: only a finished E2 (compare load_p1): its record lists every file by sha256
        listed = json.loads((d / "STAGE_COMPLETE.json").read_text("utf-8")).get("outputs") or {}
    except (OSError, ValueError) as exc:
        cfg.fail("INCONCLUSIVE/AUTHORITY", f"EXPORT: E2 has no readable STAGE_COMPLETE: {exc!r}")
    if (d / "FAILURE.json").exists() or any(
            listed.get(f.name) != sha256_file(f) for f in files) or any(
            n.startswith("outcome_") and not (d / n).is_file() for n in listed):
        cfg.fail("INCONCLUSIVE/AUTHORITY", "EXPORT: E2 outcome files differ from its stage record")
    recs = {}
    for f in files:
        recs.setdefault(f.stem.split("_")[1].replace("S", "*"), []).append(
            json.loads(f.read_text("utf-8")))
    cross = {}
    for key in ("moment_compatible", "angle_only_within_margin", "radial_concentration_response",
                "radius_size_not_separable"):
        wc = {t: dec.world_claim([{"failed": True} if r.get("failed") else {key: r["flags"][key]}
                                  for r in rs], key)  # a failed record stays in the denominator
              for t, rs in recs.items()}
        cross[key] = {"worlds": wc, "cross": dec.cross_world(wc, key)}
    atomic_json(stage_dir(ctx) / "cross.json", cross)
    return {"outputs": ["cross.json"], "n_star": None}


# ------------------------------------------------------------------------------ run_stage, main
def run_stage(ctx: StageContext, env: dict) -> dict:
    """Dispatch one stage; STAGE_COMPLETE.json (atomic) on success, FAILURE.json on a declared
    failure, never both."""
    if ctx.stage not in STAGES:
        raise ValueError(f"unknown stage {ctx.stage!r}")
    out = stage_dir(ctx)
    out.mkdir(parents=True, exist_ok=True)
    log, t0, started = Gates(ctx, out), time.process_time(), _now()
    fns = {"JB1": lambda: stage_JB1(ctx, env, log), "JB2": lambda: _suite(ctx, env, log, "JB2"),
           "O": lambda: stage_O(ctx, env, log), "KC": lambda: stage_KC(ctx, env, log),
           "ID_REG1": lambda: stage_ID_REG1(ctx, env, log), "E1": lambda: stage_E1(ctx, env, log),
           "REL": lambda: stage_REL(ctx, env, log), "E2": lambda: stage_E2(ctx, env, log),
           "EXPORT": lambda: stage_export(ctx, env, log)}
    try:
        s0_gate(ctx, log)
        res = fns[ctx.stage]()
    except C1GateFailure as exc:
        fail = {"job": ctx.job_id, "stage": ctx.stage, "gate": log.names[-1] if log.names else None,
                "status": exc.status, "reason": exc.reason, "scope": "all",
                "cpu_s": time.process_time() - t0, "ts_utc": _now()}
        atomic_json(out / "FAILURE.json", fail)
        return {"failed": True, **fail}
    outputs = {p: sha256_file(out / p) for p in res.get("outputs", ()) if (out / p).is_file()}
    rec = {"job": ctx.job_id, "stage": ctx.stage, "attempt_suffix": ctx.attempt_suffix,
           "protocol_sha256": ctx.release.get("protocol_sha256"),
           "freeze_sha256": ctx.release.get("freeze_sha256"),
           "code_head": ctx.release.get("code_head"), "worker_session": ctx.worker_session,
           "release_sha256": ctx.release.get("release_sha256"), "gates": log.names,
           "outputs": outputs, "cpu_s": float(time.process_time() - t0),
           "meter": {"adapter": "hwbm-meter-1", "max_cpu": ctx.max_cpu,
                     "output_cap": cfg.OUTPUT_CAP, "memory_cap": cfg.MEMORY_JOB_CAP,
                     "memory_cap_scope": "job (winjob.JobMemoryLimit, enforced)"},
           "n_star": res.get("n_star"), "registry": res.get("registry"),
           "sealed_sha256": res.get("sealed_sha256"),
           "num_cert_sha256": res.get("num_cert_sha256"),
           "world_failures": res.get("world_failures") or [],
           "opened_sha256": res.get("opened_sha256"), "started_utc": started,
           "ended_utc": _now()}
    atomic_json(out / "STAGE_COMPLETE.json", rec)
    return rec


def main(argv: list) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=STAGES)
    ap.add_argument("--job", required=True)
    ap.add_argument("--release", required=True)
    ap.add_argument("--store", required=True)
    ap.add_argument("--max-cpu", type=float, required=True)
    ap.add_argument("--world", default=None)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--suffix", default="")
    ap.add_argument("--n-star", type=int, default=None)
    a = ap.parse_args(argv)
    rel = json.loads(Path(a.release).read_text("utf-8"))
    if a.n_star is not None:
        rel["N"] = a.n_star
    ctx = StageContext(a.job, a.stage, Path(a.store), rel, str(rel.get("worker_session", "")),
                       a.dry, a.suffix, None, f"{a.job}-{a.stage}{a.suffix}", a.max_cpu)
    try:
        import hwbm_dry
        env = hwbm_dry.dry_env() if a.dry else hwbm_dry.real_env(ctx)
    except C1GateFailure as exc:
        print(f"{exc.status}: {exc.reason}", file=sys.stderr)
        return 2
    return 1 if run_stage(ctx, env).get("failed") else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
