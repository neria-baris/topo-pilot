"""HWBM gate chain (job 0280; design D section 14, gate table lines 141-163, job order line 255).

The pure gate functions and the `run` dispatcher the E1/E2/REL drivers use. In the real env
(`ctx.dry` False) every gate of the chain is mandatory: `env["gates"]` must provide it, and a
missing gate is FAIL_TECHNICAL. The dry environments carry no gate table, so their stage runs are
unchanged. The real-root adapters that bind these functions are in hwbm_real_gates.
"""

from __future__ import annotations  # noqa: I001

import contextlib
import hashlib
import json
import time
from fractions import Fraction
from pathlib import Path

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_oracle as orc
import hwbm_registry as reg
import hwbm_release as rl
import hwbm_support as sup
import numpy as np
from c1_records import C1GateFailure

MISSING = "FAIL_TECHNICAL"
LINEAGE, ORACLE = "FAIL_TECHNICAL/LINEAGE", "FAIL_TECHNICAL/ORACLE"
AUTH, CHART = "INCONCLUSIVE/AUTHORITY", "INCONCLUSIVE/CHART_UNAVAILABLE"
EXT_CAP = Fraction(1, 10**4)  # k4b_config.CAP: extension certificate (design line 147)
RISK_CAP = Fraction(1, 100)
# Registered order (design lines 141-163). REG1 is the ID_REG1 stage; REL is the REL stage.
E1_ORDER = ("G0", "H1", "H2", "ORC", "LRN", "CF", "CR", "CFID", "KC-R", "SUP", "P1")
E2_ORDER = ("REL", "H2F", "T-PRE", "SUP", "END")
REAL_E1 = ("G0", "H1", "H2", "ORC", "CF", "CR", "KC-R", "SUP")  # env["gates"] keys E1 needs
REAL_E2 = ("H2F", "T-PRE")
SCOPE = {"G0": "all", "REL": "all", "KC-R": "all"}  # every other gate: that world's cohort


class WorldFailures:
    """D 8.1 failure scope for the per-world loops of ID_REG1, E1 and E2. A C1GateFailure whose
    gate was just logged FAIL with scope "world" drops that world's cohort (recorded with scope
    "world:<tag>") and the other worlds continue; any other failure (scope "all", unlogged,
    shared code) propagates and stops the stage. `finish` stops the stage when no world is left."""

    def __init__(self, log):
        self.log, self.items = log, []

    @contextlib.contextmanager
    def guard(self, tag):
        try:
            yield
        except C1GateFailure as exc:
            last = self.log.last
            if not (last and last[1] == "FAIL" and last[2] == exc.status and last[3] == "world"):
                raise
            self.items.append({"world": tag, "gate": last[0], "status": exc.status,
                               "reason": str(exc.reason)[:500], "scope": f"world:{tag}"})
            self.log.last = None

    def finish(self, out, n_worlds) -> list:
        if self.items:
            reg_json = Path(out) / "world_failures.json"
            reg_json.write_text(json.dumps(self.items, indent=1, sort_keys=True) + "\n", "utf-8")
        if self.items and len(self.items) >= n_worlds:
            first = self.items[0]
            raise C1GateFailure(first["status"], f"every world failed; first: {first['world']} "
                                f"{first['gate']}: {first['reason']}")
        return self.items


def require(ctx, env, log, names) -> None:
    """Real env: every named gate must be wired before any work starts, else FAIL_TECHNICAL."""
    if ctx.dry:
        return
    have = env.get("gates") or {}
    miss = [n for n in names if n not in have]
    if miss:
        log.add(miss[0], "FAIL", MISSING, scope="all", values={"missing": miss})
        raise C1GateFailure(MISSING, f"real env lacks gates {miss}")


def run(ctx, env, log, name, *args, world=None, model=None, **kw):
    """Run gate `name` and write its gates.jsonl line (PASS, or FAIL with the status). A dry env
    without the gate skips it; a real env without it is FAIL_TECHNICAL. A gate may return
    {"_outcome": status} for a declared non-stopping failure (logged FAIL, the stage continues)."""
    fn = (env.get("gates") or {}).get(name)
    scope = SCOPE.get(name, "world")
    if fn is None:
        if ctx.dry:
            return None
        log.add(name, "FAIL", MISSING, world, model, "all", {"missing": name})
        raise C1GateFailure(MISSING, f"gate {name} is not wired in the real env")
    try:
        vals = dict(fn(*args, **kw) or {})
    except C1GateFailure as exc:
        log.add(name, "FAIL", exc.status, world, model, scope, {"reason": str(exc.reason)[:500]})
        raise
    out = vals.pop("_outcome", None)
    log.add(name, "FAIL" if out else "PASS", out, world, model, scope, vals)
    return vals


# ------------------------------------------------------------------------------------- G0
def _sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def live_locks(stores) -> list:
    """RUN.lock present, or OPERATION_ACTIVE.json not {"state": "idle"} (or unreadable)."""
    live = []
    for s in map(Path, stores):
        if (s / "RUN.lock").exists():
            live.append(str(s / "RUN.lock"))
        op = s / "OPERATION_ACTIVE.json"
        if op.exists():
            try:
                idle = json.loads(op.read_bytes().decode("utf-8")).get("state") == "idle"
            except (ValueError, OSError):
                idle = False
            if not idle:
                live.append(str(op))
    return live


def g0(release: dict, stores, hits, attempt_suffix=None) -> dict:
    """AUTHORITY: release schema hwbm-release-v1; addenda 25, 26, 43, 44, 47 by sha256; FREEZE;
    seeds/scopes unused; no live lock or operation in any parent store. Any defect is
    INCONCLUSIVE/AUTHORITY."""
    rl.validate(release, "E1", attempt_suffix)
    add, got = release["addenda"], {}
    for n in rl.ADDENDA:
        e = add.get(n) or add.get(int(n))
        if not Path(e["path"]).is_file():
            raise C1GateFailure(AUTH, f"G0: addendum {n} file not found")
        got[n] = _sha(e["path"])
        if got[n] != e["sha256"]:
            raise C1GateFailure(AUTH, f"G0: addendum {n} sha256 differs from the release")
    fz = release["freeze_sha256"]
    if not Path(release["freeze_path"]).is_file() or _sha(release["freeze_path"]) != fz:
        raise C1GateFailure(AUTH, "G0: FREEZE file missing or differs from freeze_sha256")
    if hits:
        raise C1GateFailure(AUTH, f"G0: seeds/scopes already in use: {list(hits)[:3]}")
    live = live_locks(stores)
    if live:
        raise C1GateFailure(AUTH, f"G0: live lock/operation {live}")
    return {"addenda_sha256": got, "freeze_sha256": fz, "stores": [str(s) for s in stores]}


# ------------------------------------------------------------------------------- H2 / H2F
def lineage(registry, tables_by_world: dict, p_d2a: dict) -> dict:
    """H2 / H2F: tables (canon, ids) or HIST-form disjoint from `registry` and from each other
    (hwbm_registry.separation, sealed-D-2a predicate included), and rows * p_D2a <= 1/100 per
    world. Any defect is FAIL_TECHNICAL/LINEAGE; nothing is redrawn."""
    sep = reg.separation(registry, tables_by_world)
    if sep["status"] != "PASS":
        raise C1GateFailure(LINEAGE, json.dumps(sep, default=str)[:2000])
    risk = {}
    for w, tabs in tables_by_world.items():
        rows = sum(len(reg.hwsg_registry._table(t)["seq_ids"]) for t in tabs.values())
        risk[w] = Fraction(rows) * Fraction(float(p_d2a[w]))
        if risk[w] > RISK_CAP:
            raise C1GateFailure(LINEAGE, f"rows * p_D2a = {risk[w]} > 1/100 in world {w}")
    return {"collisions": sep["collisions"], "risk": {w: str(v) for w, v in risk.items()}}


# ------------------------------------------------------------------------------- ORC, T-PRE
def maps_sha256() -> str:
    """Digest of the oracle index maps (circular and axial cell of each state, unit circle)."""
    h = hashlib.sha256()
    for arr in (orc.STATE_X, orc.STATE_Y, orc.THETA, orc.U):
        h.update(np.ascontiguousarray(arr, dtype=np.float64).tobytes())
    h.update(f"{cfg.N_CELLS},{cfg.N_STATES}".encode())
    return h.hexdigest()


def decimal_reference_q(T, E, pi, canon, k: int = cfg.REF_ROWS) -> np.ndarray:
    """Decimal (80 digits, c1_oracle.decimal_reference, exact Decimal(float) inputs) predictive
    rows q32 for the first k rows, as float64: the ORC / T-PRE reference set."""
    import c1_oracle

    rows = np.asarray(canon)[: int(k)]
    return np.array([[float(x) for x in c1_oracle.decimal_reference(T, E, pi, r)["q32"]]
                     for r in rows], dtype=np.float64)


def oracle_with_reference(T, E, pi, canon) -> tuple:
    """(q for all rows, Decimal reference q for the first cfg.REF_ROWS rows)."""
    return orc.oracle_rows(T, E, pi, canon)["q"], decimal_reference_q(T, E, pi, canon)


def orc_gate(rows: dict, record_maps) -> dict:
    """ORC: maps bound to the O record, stochastic sums <= 1e-12 on every row, Decimal reference
    rows (the first len(ref) rows) <= 2e-12 relative (hwbm_oracle.check_stochastic).
    rows = {role: (q, ref)}."""
    if record_maps != maps_sha256():
        raise C1GateFailure(ORACLE, "ORC: oracle maps differ from the O record")
    out = {}
    for role, (q, ref) in rows.items():
        out[role] = orc.check_stochastic(q)  # sums on every row (1e-12)
        if ref is not None:  # reference rows against the Decimal reference (2e-12 relative)
            out[role].update(ref_rows=len(ref), **{k: v for k, v in orc.check_stochastic(
                np.asarray(q)[: len(ref)], ref).items() if k == "ref_rel_err"})
    return out


def t_pre_gate(rows: dict, record_maps, fn, rows512) -> dict:
    """T-PRE: oracle on all TEST rows and frozen maps bound (ORC form), then the bitwise
    determinism of fn on 512 VAL rows (FAIL_TECHNICAL/DETERMINISM)."""
    out = orc_gate(rows, record_maps)
    reg.t_pre(fn, rows512)
    return dict(out, determinism_rows=int(len(rows512)))


# ------------------------------------------------------------------------------- CF, CR
def extension_certificate(raw: dict, canon, ext, k4b_scores=None, k4b_cert=None,
                          cache=None) -> dict:
    """The CF extension certificate: the frozen k4b row bounds (Fraction references and
    error_bound via k4b_cert) of the endpoint arrays the production extension gives on every row of
    `canon` (all VAL rows, as in K4b); above 1e-4 is CHART_UNAVAILABLE. Cost is recorded.
     shares the references of one world's VAL rows across its three models."""
    if k4b_scores is None or k4b_cert is None:
        import k4b_cert
        import k4b_scores
    t0 = time.process_time()
    T, E, pi = raw["T"], raw["E_canon_shared"], raw["pi"]
    key = hashlib.sha256(np.ascontiguousarray(canon).tobytes()).hexdigest()
    if cache is None or key not in cache:  # moments and references depend on the rows only
        got = (k4b_scores.oracle_moments(T, E, pi, canon, raw["features"]),
               k4b_cert.references(T, E, pi, raw["coords"], canon))
        if cache is not None:
            cache[key] = got
    m, refs = got if cache is None else cache[key]
    a = k4b_scores.endpoint_arrays(ext.phase, ext.supported, m[32], m[4])
    b = k4b_cert.endpoint_bounds(a, ext.supported, ext.phase, refs, k4b_cert.envelopes())
    worst = max(Fraction(b["max"][s]) for s in ("minus", "plus", "norm"))
    if worst > EXT_CAP:
        raise C1GateFailure(CHART, f"CF: extension certificate {float(worst):.3g} > 1e-4")
    return {"extension_max_B": float(worst), "extension_cap": float(EXT_CAP),
            "extension_rows": int(len(canon)), "extension_cpu_s": time.process_time() - t0}


def cr_gate(carrier, a_val) -> dict:
    """CR: cond <= 1e8, sigma ratio >= 1e-6 (re-checked), carrier identities <= 1e-10 on VAL."""
    import hwbm_carrier as car

    if not (carrier.cond_B1 <= cfg.COND_MAX and carrier.sigma_ratio_B1 >= cfg.SIGMA_RATIO_MIN):
        raise C1GateFailure(car.UNID, f"CR: cond {carrier.cond_B1:.3g}")
    car.carrier_coords(carrier, a_val)  # raises CARRIER_UNIDENTIFIABLE above IDENT_TOL
    return {"cond_B1": carrier.cond_B1, "sigma_ratio_B1": carrier.sigma_ratio_B1}


# ------------------------------------------------------------------------------- SUP, REL
def sup_e1(proc: dict, key: str, k, cal: dict, val: dict, carrier, cache=None) -> dict:
    """SUP at resid_post_3 on VAL, per arm, from states only. A dose arm outside the N2 support
    sets INCONCLUSIVE/SUPPORT for the intervention family; the stage continues. `cache`, if given,
    receives fit, ref and frames so the VAL intervention rows (F-7) do not recompute them."""
    import hwbm_intervention as iv
    import hwbm_placebo as pl

    try:
        fit = sup.fit_support(cal["a"], cal["canon"][:, 31])
        ref = iv.oracle_reference(val["orc"]["b32"], proc["T"], proc["E"], 1 + cfg.DOSE,
                                  1 - cfg.DOSE)
        frames = pl.placebo_frames(carrier.B1, cfg.MASTERS["placebo"], key, str(k))
        g = sup.e1_support(val["a"], carrier, val["c"], val["canon"][:, 31], ref, val["kappa"],
                           frames, fit)
        if cache is not None:
            cache.update(fit=fit, ref=ref, frames=frames)
    except C1GateFailure as exc:
        return {"_outcome": exc.status, "reason": str(exc.reason)[:300]}
    out = {"F_D": g["F_D"], "cap": g["cap"], "dose_ok": g["dose_ok"],
           "placebo_unsupported": len(g["placebo_unsupported"])}
    if g.get("reason"):
        out["reason"] = g["reason"]
    return out if g["status"] == "PASS" else dict(out, _outcome=g["status"])


def rel_gate(release: dict, worker_session: str, built: dict, store, live_session=None) -> dict:
    """REL validates release A only (the coordinator makes release B from this stage's record):
    ACCEPT, N* a TEST rung, the worker session; and the K-REG2 manifest this stage built must
    still be at its recorded path and re-hash to its recorded sha256. Anything else is
    INCONCLUSIVE/AUTHORITY and no TEST row is drawn."""
    if not release.get("accept"):
        raise C1GateFailure(AUTH, "REL: coordinator ACCEPT absent")
    rl.validate(release, "E1")
    if release.get("N") not in cfg.TEST_RUNGS:
        raise C1GateFailure(AUTH, f"REL: N* {release.get('N')!r} is not a registered rung")
    if not worker_session or release.get("worker_session") != worker_session:
        raise C1GateFailure(AUTH, "REL: release does not bind the worker session")
    if live_session and live_session != worker_session:
        raise C1GateFailure(AUTH, "REL: running session differs from the bound worker session")
    f = Path(store) / str(built.get("path", ""))
    if built.get("version") != "K-REG2" or not f.is_file() or _sha(f) != built.get("sha256"):
        raise C1GateFailure(AUTH, "REL: built K-REG2 manifest differs from its stage record")
    return {"n_star": release["N"], "kreg2_path": built["path"], "kreg2_sha256": built["sha256"]}
