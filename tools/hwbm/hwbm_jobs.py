"""HWBM stage drivers and stage records (API_CONTRACT.md section 17; design D sections 8, 9, 14).

Each stage is one metered job. The drivers take the world/model/data access through an `env`
mapping of callables so the same driver runs on the synthetic dry environment
(hwbm_dry) and on the real roots; the real-root env is bound at the execution freeze.
"""

from __future__ import annotations  # noqa: I001

import argparse
import dataclasses
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_carrier as car
import hwbm_decide as dec
import hwbm_estimands as est
import hwbm_inference as inf
import hwbm_intervention as iv
import hwbm_known as known
import hwbm_ln as ln
import hwbm_oracle as orc
import hwbm_placebo as pl
import hwbm_registry as reg
import hwbm_support as sup
import numpy as np
from c1_records import C1GateFailure
from hwbm_registry import (  # noqa: F401
    data_generator,
    end_gate,
    gate_pf,
    gate_s0,
    sample_role,
    t_pre,
    world_process,
)

from topo_pilot.contracts import SeedTree

STAGES = ("JB1", "O", "JB2", "KC", "ID_REG1", "E1", "REL", "E2", "EXPORT")

@dataclasses.dataclass(frozen=True)
class StageContext:
    job_id: str
    stage: str
    store: Path
    release: dict
    worker_session: str
    dry: bool
    attempt_suffix: str
    policy: object
    ledger_label: str
    max_cpu: float


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def atomic_json(path: Path, obj) -> None:
    tmp = Path(str(path) + ".tmp")
    tmp.write_bytes((json.dumps(obj, sort_keys=True, indent=1, default=float) + "\n").encode())
    os.replace(tmp, path)


def sha256_file(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def stage_dir(ctx: StageContext) -> Path:
    name = ctx.stage + (f"_{ctx.attempt_suffix}" if ctx.attempt_suffix else "")
    return ctx.store / "stages" / name


class Gates:
    """One gates.jsonl line per gate (append, flushed at once)."""

    def __init__(self, ctx: StageContext, out: Path):
        self.ctx, self.path, self.names, self.t0 = ctx, out / "gates.jsonl", [], time.process_time()

    def add(self, gate, status="PASS", outcome=None, world=None, model=None, scope="all",
            values=None, inputs=None):
        rec = {"gate": gate, "job": self.ctx.job_id, "stage": self.ctx.stage,
               "attempt_suffix": self.ctx.attempt_suffix, "world": world, "model": model,
               "status": status, "outcome": outcome, "scope": scope, "values": values or {},
               "inputs_sha256": inputs or {}, "cpu_s": time.process_time() - self.t0,
               "ts_utc": _now()}
        with self.path.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(rec, sort_keys=True, default=float) + "\n")
        self.names.append(gate)


# ------------------------------------------------------------------------------------------ stage O
def _o_world(env, tag, n, log):
    p = env["proc"](tag)
    canons = {r: env["sample"](tag, r, n, 0) for r in ("oracle_fit", "oracle_feas")}
    fit, feas = (inf.oracle_rowset(p, canons[r]) for r in ("oracle_fit", "oracle_feas"))
    ok = env["identity"](tag)
    log.add("O-0", "PASS" if ok else "FAIL", world=tag)
    if not ok:
        cfg.fail("FAIL_TECHNICAL/IDENTITY", f"O-0 {tag}")
    log.add("O-1", world=tag, values=orc.check_multiplier_against_T(p["T"], p["p"]))
    orc.check_stochastic(feas["q"])
    ids = [env["ids"](tag, r, n, 0) for r in canons]
    coll = len(reg._digest_set((canons["oracle_fit"], ids[0]))[0]
               & reg._digest_set((canons["oracle_feas"], ids[1]))[0])
    if coll:
        cfg.fail("FAIL_TECHNICAL/LINEAGE", f"O-8 {tag}: {coll} collisions")
    log.add("O-8", world=tag, values={"collisions": coll})
    ref = iv.oracle_reference(feas["b32"], p["T"], p["E"], 1.0 + cfg.DOSE, 1.0 - cfg.DOSE)
    mask = iv.eligibility(ref["q_plus"], ref["q_nat"], ref["q_minus"], feas["kappa"],
                          ref["feasible"])
    rows, d2 = inf.oracle_stage_rows(fit, feas, ref, mask)
    return rows, d2, mask


O_NAMES = ("Omega_2", "Omega_3", "S_1", "S_2", "S_3", "H_2", "H_3", "kappa_E", "Delta")


def stage_O(ctx, env, log) -> dict:
    n = env.get("n_oracle", cfg.ROWS["oracle_feas"])
    per = {tag: _o_world(env, tag, n, log) for tag in env["worlds"]}

    def theta(tag, idx):
        rows, d2, mask = per[tag]
        v = [rows[k][idx].mean() for k in O_NAMES[:-1]]
        return np.array(v + [d2[idx].sum() / max(mask[idx].sum(), 1)])

    hat, boot = [], []
    for tag in env["worlds"]:
        rng = SeedTree(cfg.MASTERS["oracle"]).generator("boot", cfg.SCOPE, cfg.world_key(tag))
        hat.append(theta(tag, np.arange(n)))
        boot.append(inf.bootstrap_theta(lambda idx, t=tag: theta(t, idx), n,
                                        env.get("B", cfg.B_ORC), rng))
    hat, boot = np.concatenate(hat), np.hstack(boot)
    eps = np.array([env["eps_for"](f"{t}:{k}") for t in env["worlds"] for k in O_NAMES])
    bd = inf.simultaneous_bounds(hat, boot, eps, alpha=0.05)
    res, J, any_ok = {}, len(O_NAMES), False
    for i, tag in enumerate(env["worlds"]):
        sl = slice(i * J, (i + 1) * J)
        os_ = {k: {"lower": bd["lower"][sl][j], "upper": bd["upper"][sl][j]}
               for j, k in enumerate(O_NAMES)}
        for k in (2, 3):
            j = O_NAMES.index(f"H_{k}")
            os_[f"h_{k}"] = bd["c_alpha"] * bd["se"][sl][j] * np.sqrt(n / 32768.0) + eps[sl][j]
        g = dec.oracle_gates(os_, {"M": cfg.M_MARGIN})
        res[tag] = {"gates": g, "stats": {k: {a: float(b) for a, b in v.items()}
                                          for k, v in os_.items() if isinstance(v, dict)}}
        any_ok = any_ok or g["O-2"]
        for gate in ("O-2", "O-3", "O-4", "O-6"):
            ok = bool(g[gate])
            log.add(gate, "PASS" if ok else "FAIL",
                    None if ok else "INCONCLUSIVE/ORACLE_UNIDENTIFIABLE", world=tag, scope="world")
        log.add("O-5", values={str(k): v for k, v in g["O-5"].items()}, world=tag, scope="world")
    atomic_json(stage_dir(ctx) / "oracle_stats.json", res)
    if not any_ok:
        cfg.fail("INCONCLUSIVE/ORACLE_UNIDENTIFIABLE", "O-2 failed in every world: stop and report")
    return {"outputs": ["oracle_stats.json"], "n_star": None}


# ------------------------------------------------------------------------- suites, KC, ID+REG1
def _suite(ctx, env, log, which):
    run = env.get("suite")
    rc = run(which) if run else subprocess.call(
        [sys.executable, "-m", "pytest", "tests/hwbm", "-q", "-x", "-p", "no:cacheprovider",
         "--basetemp", str(ctx.store.parent / "test_hwbm-basetemp")], cwd=cfg.REPO)
    log.add("PF", "PASS" if rc == 0 else "FAIL", None if rc == 0 else "INVALID")
    return {"outputs": [], "n_star": None} if rc == 0 else cfg.fail("INVALID", f"{which}: rc {rc}")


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


def stage_ID_REG1(ctx, env, log) -> dict:
    for tag in env["worlds"]:
        ok = env["identity"](tag)
        log.add("H1", "PASS" if ok else "FAIL", world=tag, scope="world")
        if not ok:
            cfg.fail("FAIL_TECHNICAL/IDENTITY", f"H1 {tag}")
    log.add("REG1", values={"status": env["registry"]("K-REG1").get("status")})
    return {"outputs": [], "n_star": None}


def stage_REL(ctx, env, log) -> dict:
    if not ctx.release.get("accept"):
        cfg.fail("INCONCLUSIVE/AUTHORITY", "REL: coordinator ACCEPT absent")
    log.add("REL", values={"status": env["registry"]("K-REG2").get("status")})
    return {"outputs": [], "n_star": ctx.release.get("N")}


# ----------------------------------------------------------------------------------- E1 and E2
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


def stage_E1(ctx, env, log, worlds=None) -> dict:
    rows = dict(env.get("rows", cfg.ROWS))
    hats, boots, names = [], [], []
    for tag in worlds or env["worlds"]:
        key = cfg.world_key(tag)
        for k in env["models"][tag]:
            if env["learning"](tag, k) != "PASS":
                log.add("LRN", "FAIL", "INCONCLUSIVE/NOT_LEARNED", tag, k, "model")
                continue
            sets, carrier, head = _model_sets(env, tag, k,
                                              (("cal", rows["cal"]), ("val", rows["val"])))
            cal, val = sets["cal"], sets["val"]
            env.get("model_gates", lambda *a: None)(log, tag, k, sets, carrier, head)
            gauge = car.fit_gauge(cal["c"], cal["md"]["phi"], cal["md"]["supported"])
            agree = car.chart_agreement(val["c"], val["md"]["phi"], val["md"]["supported"], gauge)
            ok = agree >= cfg.CFID_MIN
            log.add("CFID", "PASS" if ok else "FAIL", world=tag, model=k, scope="world",
                    values={"agreement": agree})
            if not ok:
                cfg.fail("INCONCLUSIVE/CARRIER_UNAVAILABLE", f"CFID {tag}/{k}")
            rng = SeedTree(cfg.MASTERS["valprec"]).generator("boot", cfg.SCOPE, key)
            out = known.run_pipeline(cal, val, rng, env.get("B_val", cfg.B_VAL))
            hats.append(out["theta"]), boots.append(out["boot"])
            names += [f"{tag}:{k}:{s}" for s in est.STAT_ORDER]
    if not hats:
        cfg.fail("INCONCLUSIVE/NOT_LEARNED", "no model reached P1")
    hat, boot = np.concatenate(hats), np.hstack(boots)
    rep = inf.centred_val_report(boot, hat)
    se = dict(zip(names, rep["se_V"]))
    eps = {n: env["eps_for"](n.split(":")[-1]) for n in names}
    fams = {}
    for n in names:
        fams.setdefault(est.ESTIMANDS[n.split(":")[-1]].family, []).append(n)
    delta = {n: inf.delta_for(n.split(":")[-1]) for n in names}
    rung = inf.rung_rule(fams, se, rep["c_alpha_V"], eps, delta, cfg.M_MARGIN)
    p1 = {"se_V": {n: float(v) for n, v in se.items()}, "c_alpha_V": rep["c_alpha_V"],
          "zero_se": [names[i] for i in rep["zero_se"]], "N_f": rung["N_f"],
          "N_star": rung["N_star"]}
    inf.check_unsealed_hwbm(p1)
    log.add("P1", values={"N_star": rung["N_star"], "N_f": rung["N_f"]})
    atomic_json(stage_dir(ctx) / "p1.json", p1)
    sha = inf.write_sealed_hwbm(ctx.store, {
        "protocol_sha256": ctx.release.get("protocol_sha256", ""),
        "means": dict(zip(names, hat)), "signed_effects": {}, "model_comparisons": {}})
    return {"outputs": ["p1.json"], "n_star": rung["N_star"], "sealed_sha256": sha}


def stage_E2(ctx, env, log, n_star=None) -> dict:
    n_star = n_star or ctx.release.get("N")
    if n_star not in cfg.TEST_RUNGS and not env.get("n_test"):
        cfg.fail("INVALID", "E2 needs N* from the release")
    nt, rows, recs = env.get("n_test", n_star), dict(env.get("rows", cfg.ROWS)), {}
    for tag in env["worlds"]:
        key, p = cfg.world_key(tag), env["proc"](tag)
        for k in env["models"][tag]:
            sets, carrier, head = _model_sets(env, tag, k, (("cal", rows["cal"]), ("test", nt)))
            tst, cal = sets["test"], sets["cal"]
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
                                     interv=ir["interv"])
            recs[(tag, k)] = (out, ir)
    keys = list(recs)
    hat = np.concatenate([recs[x][0]["theta"] for x in keys])
    eps = np.array([env["eps_for"](s) for _ in keys for s in est.STAT_ORDER])
    bd = inf.simultaneous_bounds(hat, np.hstack([recs[x][0]["boot"] for x in keys]), eps,
                                 alpha=0.05)
    J, outcomes = len(est.STAT_ORDER), {}
    for i, (tag, k) in enumerate(keys):
        sl, ir = slice(i * J, (i + 1) * J), recs[(tag, k)][1]
        stats = {s: {"estimate": float(hat[sl][j]), "lower": float(bd["lower"][sl][j]),
                     "upper": float(bd["upper"][sl][j])} for j, s in enumerate(est.STAT_ORDER)}
        gates = {"CFID": True, "SUP": ir["support"]["status"] == "PASS",
                 "disabled": ["intervention"] if ir["degenerate"] else [],
                 "max_placebo": ir["max_placebo"]}
        res = dec.classify_model(stats, gates, env["o_gates"](tag), {"M": cfg.M_MARGIN})
        outcomes[f"{tag}:{k}"] = res
        atomic_json(stage_dir(ctx) / f"outcome_{tag.replace('*', 'S')}_{k}.json", res)
    end_gate({"c_alpha": float(bd["c_alpha"])})
    sealed = inf.open_sealed(ctx.store, True)
    log.add("END", values={"n_star": nt})
    outs = [f.name for f in stage_dir(ctx).glob("outcome_*.json")]
    return {"outputs": outs, "n_star": nt, "outcomes": outcomes, **sealed}


def stage_export(ctx, env, log) -> dict:
    recs = {}
    for f in sorted((ctx.store / "stages" / "E2").glob("outcome_*.json")):
        recs.setdefault(f.stem.split("_")[1].replace("S", "*"), []).append(
            json.loads(f.read_text("utf-8")))
    cross = {}
    for key in ("moment_compatible", "angle_only_within_margin", "radial_concentration_response"):
        wc = {t: dec.world_claim([{key: r["flags"][key]} for r in rs], key)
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
    fns = {"JB1": lambda: _suite(ctx, env, log, "JB1"), "JB2": lambda: _suite(ctx, env, log, "JB2"),
           "O": lambda: stage_O(ctx, env, log), "KC": lambda: stage_KC(ctx, env, log),
           "ID_REG1": lambda: stage_ID_REG1(ctx, env, log), "E1": lambda: stage_E1(ctx, env, log),
           "REL": lambda: stage_REL(ctx, env, log), "E2": lambda: stage_E2(ctx, env, log),
           "EXPORT": lambda: stage_export(ctx, env, log)}
    try:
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
                     "output_cap": cfg.OUTPUT_CAP, "memory_cap": 12 * 1024**3},
           "n_star": res.get("n_star"), "sealed_sha256": res.get("sealed_sha256"),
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
