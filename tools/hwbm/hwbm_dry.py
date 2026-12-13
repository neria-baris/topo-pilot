"""HWBM synthetic dry run, scenarios 1-11 (API_CONTRACT.md section 18; design D section 10).

The real stage drivers (hwbm_jobs.run_stage) run on a real 12 x 12 cylinder kernel with a
synthetic emission, planted models (real LayerNorm and unembed) and a planted chart. No real root
is read or written; endpoints are computed, never planted (scenario-level planting is limited to
the code a planted model carries and, for scenario 9, a forced O-4 failure to test failure scope).
"""

from __future__ import annotations  # noqa: I001

import json
import shutil
from pathlib import Path

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_jobs as jobs
import hwbm_known as known
import hwbm_ln as ln
import hwbm_meter as meter_adapter
import hwbm_oracle as orc
import hwbm_registry as reg
import hwbm_support as sup
import hws_worlds as hw
import numpy as np
from c1_records import C1GateFailure

from topo_pilot.contracts import SeedTree, SequenceLayout
from topo_pilot.dataset import HMMSampler

D = 32
TAG = "w*"
N = {"oracle": 1200, "cal": 1500, "val": 800, "test": 1500, "B": 60}
ROLE_ID = {"oracle_fit": 1, "oracle_feas": 2, "cal": 3, "val": 4, "test": 5}
A_MIX = np.array([[2.0, 0.6], [-0.4, 1.4]])
SCEN = {1: ("moment", {"moment_compatible", "radial_concentration_response"}),
        2: ("angle", {"angle_only_within_margin"}),
        3: ("conf", {"confound_associated_radius"}),
        4: ("harm", {"few_harmonics"}),
        6: ("moment", set()), 9: ("moment", set())}


def kernel(sigma: float = 2.5, flat: bool = False) -> dict:
    T = np.asarray(hw.build_transition(hw.build_world(12), 0.2).T)
    x, y = np.arange(144) // 12, np.arange(144) % 12
    E = np.zeros((144, 36))
    for a in range(6):
        for b in range(6):
            dx = np.abs(x - (2 * a + 0.5))
            d2 = np.minimum(dx, 12 - dx) ** 2 + (y - (2 * b + 0.5)) ** 2
            E[:, 6 * a + b] = np.exp(-d2 / (2 * sigma**2))
    E = np.ones((144, 36)) if flat else E
    return {"T": T, "E": E / E.sum(1, keepdims=True), "pi": np.full(144, 1 / 144), "p": 0.2}


def _readout(proc, B1):
    """M [36,2]: first-harmonic fit of the log predictive of point beliefs by cell."""
    L = np.array([np.log((np.eye(144)[(x * 12 + np.arange(12))].mean(0) @ proc["T"]) @ proc["E"])
                  for x in range(12)])
    M = np.linalg.lstsq(orc.U, L - L.mean(1, keepdims=True), rcond=None)[0].T
    M = M + 0.05 * np.random.default_rng(5).normal(size=M.shape)  # break ties between symbols
    WU = np.zeros((36, D))  # reads the two carrier coordinates only; rows sum to zero (J-proof)
    WU[:, :2] = M @ np.linalg.inv(B1[:2, :2])
    WU[:, 2:] = -WU[:, :2].sum(axis=1, keepdims=True) / (D - 2)
    return WU


def dry_env(scenario: int = 1, sigma: float = 2.5) -> dict:
    code, _ = SCEN.get(scenario, ("moment", set()))
    proc = kernel(sigma, flat=scenario == 5)
    B1 = np.zeros((D, 2))
    B1[0, 0] = B1[1, 1] = 6.0
    eps = 100.0
    WU = _readout(proc, B1) * np.sqrt(eps)
    cache = {}

    def sample(tag, role, n, block):
        key = (role, n, block)
        if key not in cache:
            gen = SeedTree(cfg.MASTERS["dry"]).generator("data", cfg.DRY_SCOPE, tag, role, block)
            tok, st = HMMSampler(proc["T"], proc["E"], proc["pi"], SequenceLayout()).sample(n, gen)
            cache[key] = np.ascontiguousarray(tok[:, :32], dtype=np.uint8)
        return cache[key]

    def ids(tag, role, n, block):
        return ROLE_ID[role] * 10**6 + np.arange(n, dtype=np.int64)

    zw = {}

    def model_rows(tag, k, role, canon):
        r = orc.oracle_rows(proc["T"], proc["E"], proc["pi"], canon)
        rng = np.random.default_rng([k, ROLE_ID[role], 11])
        mu, kap, psi = r["mu"][:, 0], r["kappa"], r["psibar"]
        u = np.column_stack((np.cos(psi), np.sin(psi)))
        if code == "angle":
            c = 2.0 * u
        elif code == "conf":
            f = orc.tier1_phase_free(canon)[3]
            if "w" not in zw:
                zw["w"] = np.linalg.lstsq(f - f.mean(0), kap - kap.mean(), rcond=1e-6)[0]
            z = (f @ zw["w"] - (f @ zw["w"]).mean()) / (f @ zw["w"]).std()
            c = (2.0 + 0.8 * z)[:, None] * u
        else:
            c = np.column_stack((mu.real, mu.imag)) @ A_MIX.T
        a = c @ B1.T
        scale = 1.5 * np.exp(0.5 * rng.normal(size=(len(a), 1)))  # complement noise only
        z = rng.normal(size=(len(a), D - 2))
        a[:, 2:] += scale * (z - z.mean(axis=1, keepdims=True))  # zero-sum: no LN leak
        if code == "harm":
            a[:, 2:4] += 12.0 * np.column_stack((r["mu"][:, 1].real, r["mu"][:, 1].imag))
        phi = np.mod(psi + 0.1 * rng.normal(size=len(psi)), 2 * np.pi)
        return {"a": a, "phi": phi, "supported": np.ones(len(psi), bool)}

    head = {"WU": WU, "gamma": np.ones(D), "beta": np.zeros(D), "eps": eps}
    return {
        "worlds": (TAG,), "models": {TAG: [0, 1]}, "proc": lambda tag: proc, "sample": sample,
        "ids": ids, "identity": lambda tag: True, "learning": lambda tag, k: "PASS",
        "model_rows": model_rows, "head": lambda tag, k: head,
        "logits": lambda tag, k, rep: ln.ln_out(rep, head["gamma"], head["beta"], eps) @ WU.T,
        "eps_for": lambda name: 0.0, "registry": lambda v: {"status": "PASS"},
        "rows": {"cal": N["cal"], "val": N["val"]}, "n_oracle": N["oracle"], "B": N["B"],
        "B_val": N["B"], "B_end": N["B"], "n_test": N["test"], "suite": lambda w: 0,
        "o_gates": lambda tag: {"O-2": True, "O-3": True, "O-4": True, "O-5": {2: True, 3: True},
                                "O-6": "high-coverage"}}


def real_env(ctx) -> dict:
    import hwbm_real

    return hwbm_real.real_env(ctx)


def _ctx(job, stage, store, suffix="", n=None):
    return jobs.StageContext(job, stage, store, {"N": n, "accept": True, "protocol_sha256": "dry"},
                             "dry-session", True, suffix, None, f"{job}-{stage}{suffix}", 1e9)


def _o_gates_from(store) -> dict:
    g = json.loads((store / "stages" / "O" / "oracle_stats.json").read_text("utf-8"))[TAG]["gates"]
    return {"O-2": g["O-2"], "O-3": g["O-3"], "O-4": g["O-4"],
            "O-5": {int(k): v for k, v in g["O-5"].items()},
            "O-6": g["O-6"]}


def _dry_ladder(store) -> dict:
    p1 = json.loads((store / "stages" / "E1" / "p1.json").read_text("utf-8"))
    return {"N_f": {f: (8192 if v in ("UNDERPOWERED", "INCONCLUSIVE/NUMERICAL") else v)
                    for f, v in p1["N_f"].items()}}


CHAIN = ("O", "E1", "REL", "E2", "EXPORT")  # the scenario-dependent stages
FULL = ("JB1", "O", "JB2", "KC", "ID_REG1", "E1", "REL", "E2", "EXPORT")  # D section 14 order


def run_chain(job: str, scenario: int, store: Path, sigma: float = 2.5, stages=CHAIN) -> dict:
    """The stages (default O -> E1 -> REL -> E2 -> export) with the actual stage driver;
    endpoints computed. The dry registry is the env stub: no registry is built or read."""
    env = dry_env(scenario, sigma)
    if scenario == 6:
        env["rows"] = {"cal": N["cal"], "val": 50}
    out = {"scenario": scenario, "stages": {}}
    for stage in stages:
        if stage == "E2":
            # job 0309 F-9: E2 enforces E1's ladder. The dry VAL (800 rows, 60 draws) cannot power
            # it, so the dry hands E2 E1's ladder with every failed family at the smallest rung
            # and exercises the classification; enforcement itself is tested in test_q_e1_fixes.
            env["p1"] = lambda: _dry_ladder(store)
            env["o_gates"] = lambda tag: (dict(_o_gates_from(store), **{"O-4": False})
                                          if scenario == 9 else _o_gates_from(store))
        rec = jobs.run_stage(_ctx(job, stage, store, n=N["test"]), env)
        out["stages"][stage] = rec
        if stage == "JB1" and not rec.get("failed"):  # later stages read the certified bounds
            table = jobs.inf.load_certified(store)
            env["eps_for"] = lambda name, t=table: jobs.inf.eps_for(name, {"table": t})
        if rec.get("failed") or (stage == "E1" and scenario == 6):
            break
    return out


def _flags(store) -> dict:
    d = store / "stages" / "E2"
    return {f.name: json.loads(f.read_text("utf-8")) for f in sorted(d.glob("outcome_*.json"))}


def _scenario_chain(job, s, root, full=False) -> dict:
    store = root / f"s{s}"
    store.mkdir()
    run_chain(job, s, store, stages=FULL if full and s == 1 else CHAIN)
    need = SCEN[s][1]
    outs = _flags(store)
    got = {n: {k for k, v in o["flags"].items() if v} for n, o in outs.items()}
    if s == 6:
        p1 = json.loads((store / "stages" / "E1" / "p1.json").read_text("utf-8"))
        ok = p1["N_f"].get("representation") == "UNDERPOWERED"
        return {"observed": "UNDERPOWERED" if ok else str(p1["N_f"]), "pass": ok}
    if s == 9:
        ok = bool(outs) and all(o["form"] == "PARAMETERIZATION_UNRESOLVED" for o in outs.values())
        return {"observed": "PARAMETERIZATION_UNRESOLVED" if ok else "OTHER", "pass": ok,
                "flags": {n: sorted(v) for n, v in got.items()}}
    ok = bool(got) and all(need <= f for f in got.values())
    return {"observed": {n: sorted(v) for n, v in got.items()}, "pass": ok}


def _s5(job, root):
    store = root / "s5"
    store.mkdir()
    res = run_chain(job, 5, store)
    stopped = res["stages"]["O"].get("failed") and "E1" not in res["stages"]
    return {"outcome": "ORACLE_INFEASIBLE_STOP" if stopped else "CONTINUED",
            "pass": bool(stopped), "status": res["stages"]["O"].get("status")}


def _s7(job, root):
    r = root / "inv"
    (r / "known").mkdir(parents=True)
    (r / "unlisted").mkdir()
    table = root / "table.json"
    table.write_text(json.dumps({"root": ["known"], "scratch": []}), "utf-8")
    env = {"worlds": (TAG,), "identity": lambda t: True,
           "registry": lambda v: reg.inventory_check(r, r / "none", table) and {"status": "PASS"}}
    store = root / "s7"
    store.mkdir()
    first = jobs.run_stage(_ctx(job, "ID_REG1", store), env)
    table.write_text(json.dumps({"root": ["known", "unlisted"], "scratch": []}), "utf-8")
    second = jobs.run_stage(_ctx(job, "ID_REG1", store, "GATES"), env)
    ok = first.get("status") == "INCONCLUSIVE/REGISTRY_INCOMPLETE" and not second.get("failed")
    return {"outcome": first.get("status"), "pass": bool(ok), "rerun": "GATES passes"}


def _s8(job, root):
    marker = root / "MARKER"
    marker.write_text("1", "utf-8")
    try:
        marker.open("x").close()
        race = False
    except FileExistsError:
        race = True
    meter_adapter.bind(job, "DRY", root, "dry", 5000.0)
    cap = meter_adapter.meter.OUTPUT_CAP == cfg.OUTPUT_CAP
    stop = meter_adapter.classify_stop(f"output cap {cfg.OUTPUT_CAP + 1} bytes", "RUN")
    try:
        jobs.gate_pf({"files": [], "root": str(cfg.REPO), "basetemps": [str(cfg.REPO / "x")]})
        inside = False
    except C1GateFailure:
        inside = True
    jobs.gate_pf({"files": [], "root": str(cfg.REPO), "basetemps": [str(root / "test_hwbm-bt")]})
    ok = race and cap and stop == "INCONCLUSIVE/RESOURCE" and inside
    return {"outcome": "contained", "pass": bool(ok)}


def _s10(job, root):
    rng = np.random.default_rng(3)
    w = rng.integers(0, 36, 3000)
    mu = rng.normal(size=(36, 6)) * 5
    a = mu[w] + rng.normal(size=(3000, 6))
    fit = sup.fit_support(a, w)
    g = sup.support_gate(fit, w, a, {"a_plus": a + 6.0, "a_minus": a}, np.ones(3000, bool))
    stats = {"G_R": {"lower": 0.05, "upper": 0.06}, "G_RC": {"lower": 0.05, "upper": 0.06},
             "E1": {"lower": 0.01, "upper": 0.05}, "A_rad": {"lower": 0.3, "upper": 0.4}}
    gates = {"CFID": True, "SUP": g["status"] == "PASS"}
    cl = known.dec.classify_model(stats, gates, {}, {"M": 0.01})
    ok = g["status"] == "INCONCLUSIVE/SUPPORT" and cl["flags"]["moment_compatible"] \
        and not cl["flags"]["radial_concentration_response"]
    return {"outcome": g["status"], "pass": bool(ok), "causes": cl["response_failure_causes"]}


def _s11(job, root):
    store = root / "s11"
    out = store / "stages" / "E1"
    out.mkdir(parents=True)
    why = "per-run CPU limit 5.0"
    cls = meter_adapter.classify_stop(why, "RUN")
    jobs.atomic_json(out / "VOID.json", {"job": job, "stage": "E1", "attempt_suffix": "",
                                         "cpu_s": 5.0, "reason": why, "status": cls})
    stub = {"registry": lambda v: {"status": "PASS"}}
    rerun = jobs.run_stage(_ctx(job, "REL", store, "STAGES"), stub)
    ok = cls == "VOID/WATCHDOG" and not (out / "STAGE_COMPLETE.json").exists() and \
        not rerun.get("failed")
    return {"outcome": cls, "pass": bool(ok)}


def run_dry(job_id: str, scenario, scratch_root: Path, rng_master: int, full: bool = False) -> dict:
    if int(rng_master) != cfg.MASTERS["dry"]:
        raise C1GateFailure("INVALID", f"dry master must be {cfg.MASTERS['dry']}")
    root = Path(scratch_root) / f"hwbm-dry-{job_id}"
    root.mkdir(parents=True, exist_ok=False)
    todo = list(range(1, 12)) if scenario == "all" else [int(scenario)]
    fns = {5: _s5, 7: _s7, 8: _s8, 10: _s10, 11: _s11}
    res = {}
    try:
        for s in todo:
            res[s] = fns[s](job_id, root) if s in fns else _scenario_chain(job_id, s, root, full)
    finally:
        if scenario != "all" and len(todo) == 1 and todo[0] in res:
            res[todo[0]]["root"] = str(root)
    out = {"scenarios": res, "pass": all(v["pass"] for v in res.values()),
           "release_token": all(v["pass"] for v in res.values())}
    if len(todo) == 1:
        out["outcome"] = res[todo[0]].get("outcome", res[todo[0]].get("observed"))
    return out


def cleanup(root: Path) -> None:
    shutil.rmtree(root, ignore_errors=True)
