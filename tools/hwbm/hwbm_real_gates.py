"""Real-root adapters of the HWBM gate chain (job 0280): bind the pure gate functions of hwbm_gates
to the RealEnv of hwbm_real and expose them as `env["gates"]`. Nothing is read at construction;
parent-store files are read only when a gate runs, through the guarded readers of hwbm_real."""

from __future__ import annotations  # noqa: I001

import hashlib
import json
from pathlib import Path

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_gates as gt
import hwbm_registry as reg
import numpy as np
from c1_records import C1GateFailure

PARENTS = ("hwsc-store", "hwsu-store", "hwsd-store", "hwsg-store")


class RealGates:
    def __init__(self, env):
        self.r, self.ctx = env, env.ctx
        self.tables = {}  # tag -> {role: (canon, ids)} of the draws this stage has made

    # ------------------------------------------------------------------ helpers
    def _table(self, tag, role, n):
        return (self.r.sample(tag, role, n, 0), self.r.ids(tag, role, n, 0))

    def _p_d2a(self, tag) -> float:
        import hws_exact

        p = self.r.proc(tag)
        return hws_exact.p_d2a(p["T"], p["E"], p["pi"])

    def o_record(self, tag) -> dict:
        f = self.ctx.store / "stages" / "O" / "oracle_stats.json"
        rec = json.loads(f.read_bytes().decode("utf-8")).get(tag) or {}
        return rec

    def load_registry(self, version):
        """The built registry (c2_registry.Registry), re-hashed on load; the release may bind its
        certificate (`kreg1_certificate`). `<version>_store` in the release overrides the store
        that holds `registry/<version>.json`."""
        import c2_registry

        base = Path(self.ctx.release.get(f"{version}_store") or self.ctx.store)
        man = json.loads((base / "registry" / f"{version}.json").read_bytes().decode("utf-8"))
        want = self.ctx.release.get("kreg1_certificate") if version == "K-REG1" else None
        if want is not None and man.get("certificate") != want:
            raise C1GateFailure("FAIL_TECHNICAL/AUTHORITY", f"{version} certificate not bound")
        return c2_registry.Registry.load(base, version)

    def reg_sha(self, version) -> str:
        out = self.ctx.store / f"registry{self.ctx.attempt_suffix}" / f"{version}.json"
        return hashlib.sha256(out.read_bytes()).hexdigest()

    # ------------------------------------------------------------------ E1 gates
    def g0(self):
        toks = [str(v) for v in (*cfg.MASTERS.values(), *range(640201, 640221),
                                 *range(649941, 649961))]
        hits = reg.namespace_search(cfg.REPO, toks, ("tools/hwbm", "tests/hwbm"))
        return gt.g0(self.ctx.release, [self.r.root / s for s in PARENTS], hits)

    def h1(self, tag):
        if not self.r.identity(tag):
            raise C1GateFailure("FAIL_TECHNICAL/IDENTITY", f"H1 {tag}")
        return {"checkpoints": len(self.r.masters(tag))}

    def h2(self, tag, rows):
        self.tables[tag] = {r: self._table(tag, r, rows[r]) for r in ("cal", "val")}
        return gt.lineage(self.load_registry("K-REG1"), self.tables,
                          {w: self._p_d2a(w) for w in self.tables})

    def orc(self, tag, rows):
        p, out = self.r.proc(tag), {}
        for role in ("cal", "val"):
            out[role] = gt.oracle_with_reference(p["T"], p["E"], p["pi"],
                                                 self.r.sample(tag, role, rows[role], 0))
        return gt.orc_gate(out, self.o_record(tag).get("maps_sha256"))

    def cf(self, tag, k, sets):
        j = int(k)
        cf = self.r.chart_fidelity(tag, j, sets["val"]["md"]["a"],
                                   self.r.ids(tag, "val", cfg.ROWS["val"], 0))
        import k4b_data

        n = k4b_data.PANEL
        ext = gt.extension_certificate(self.r.proc(tag)["raw"], sets["val"]["canon"][:n],
                                       self.r.extension(tag, j, "val", n))
        return {"fidelity": cf["fidelity"], "resultant": cf["resultant"], **ext}

    def kc_r(self, tag, k, carrier, head):
        import hwbm_known as known

        j = int(k)
        kc = known.kc_r(self.r._model(tag, j), head["basis"], carrier.B1,
                        {"inputs": self.r._inputs[(tag, j, "val")]}, self.r.policy)
        if not all(v["pass"] for v in kc.values()):
            raise C1GateFailure("FAIL_TECHNICAL/KNOWN_CASE", f"KC-R {tag}/{j}: {kc}")
        return {n: v["value"] for n, v in kc.items()}

    # ------------------------------------------------------------------ E2 gates
    def h2f(self, tag, n):
        self.tables.setdefault("E2", {})[tag] = {"test": self._table(tag, "test", n)}
        tabs = self.tables["E2"]
        return gt.lineage(self.load_registry("K-REG2"), tabs,
                          {w: self._p_d2a(w) for w in tabs})

    def t_pre(self, tag, k, tst, rows_val):
        p = self.r.proc(tag)
        canon = self.r.sample(tag, "val", rows_val, 0)[:512]

        def fn(c):
            q, _ = gt.oracle_with_reference(p["T"], p["E"], p["pi"], c)
            return np.concatenate((q, self.r.model_rows(tag, k, "tpre", c)["a"]), axis=1)

        ref = gt.orc.predictive_rows(tst["orc"]["b32"], p["T"], p["E"])
        return gt.t_pre_gate({"test": (tst["orc"]["q"], ref)},
                             self.o_record(tag).get("maps_sha256"), fn, canon)

    # ------------------------------------------------------------------ REL
    def rel(self):
        import os

        return gt.rel_gate(self.ctx.release, self.ctx.worker_session, self.reg_sha("K-REG2"),
                           os.environ.get("WORKER_SESSION"))

    def table(self) -> dict:
        return {"G0": self.g0, "H1": self.h1, "H2": self.h2, "ORC": self.orc, "CF": self.cf,
                "CR": gt.cr_gate, "KC-R": self.kc_r,
                "SUP": lambda tag, *a: gt.sup_e1(self.r.proc(tag), cfg.world_key(tag), *a),
                "H2F": self.h2f, "T-PRE": self.t_pre, "REL": self.rel}

