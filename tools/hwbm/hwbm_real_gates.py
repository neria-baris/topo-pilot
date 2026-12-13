"""Real-root adapters of the HWBM gate chain (job 0280): bind the pure gate functions of hwbm_gates
to the RealEnv of hwbm_real and expose them as `env["gates"]`. Nothing is read at construction;
parent-store files are read only when a gate runs, through the guarded readers of hwbm_real."""

from __future__ import annotations  # noqa: I001

import json

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_gates as gt
import hwbm_registry as reg
import hwbm_release as rl
import numpy as np
from c1_records import C1GateFailure

from topo_pilot.contracts import SeedTree

PARENTS = ("hwsc-store", "hwsu-store", "hwsd-store", "hwsg-store")


class RealGates:
    def __init__(self, env):
        self.r, self.ctx = env, env.ctx
        self._refs = {}  # world tag -> extension-certificate references cache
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

    def load_registry(self, which):
        """The registry named by the release (`kreg1` / `kreg2`): path and sha256 from the
        release, nothing reconstructed from the store or the attempt suffix."""
        return rl.load_registry(self.ctx.store, self.ctx.release, which)

    # ------------------------------------------------------------------ E1 gates
    def g0(self):
        toks = [str(v) for v in (*cfg.MASTERS.values(), *range(640201, 640221),
                                 *range(649941, 649961))]
        hits = reg.namespace_search(cfg.REPO, toks, ("tools/hwbm", "tests/hwbm"))
        return gt.g0(self.ctx.release, [self.r.root / s for s in PARENTS], hits,
                     self.ctx.attempt_suffix)

    def h1(self, tag):
        if not self.r.identity(tag):
            raise C1GateFailure("FAIL_TECHNICAL/IDENTITY", f"H1 {tag}")
        return {"checkpoints": len(self.r.masters(tag))}

    def h2(self, tag, rows):
        self.tables[tag] = {r: self._table(tag, r, rows[r]) for r in ("cal", "val")}
        try:
            return gt.lineage(self.load_registry("kreg1"), self.tables,
                              {w: self._p_d2a(w) for w in self.tables})
        except BaseException:
            self.tables.pop(tag, None)  # F-5: a failed world must not fail the later ones (8.1)
            raise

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
        canon = sets["val"]["canon"]  # every VAL row, as in K4b
        ext = gt.extension_certificate(self.r.proc(tag)["raw"], canon,
                                       self.r.extension(tag, j, "val", len(canon)),
                                       cache=self._refs.setdefault(tag, {}))
        return {"fidelity": cf["fidelity"], "resultant": cf["resultant"], **ext}

    def kc_r(self, tag, k, carrier, head, sets=None):
        """KR1, KR2 on the real model; KR3 (design 11) on the CAL/VAL row sets: pass/fail in the
        gate line, the decoy increment and its lower bound only in the sealed file."""
        import hwbm_known as known

        j = int(k)
        kc = known.kc_r(self.r._model(tag, j), head["basis"], carrier.B1,
                        {"inputs": self.r._inputs[(tag, j, "val")]}, self.r.policy)
        if not all(v["pass"] for v in kc.values()):
            raise C1GateFailure("FAIL_TECHNICAL/KNOWN_CASE", f"KC-R {tag}/{j}: {kc}")
        out = {n: v["value"] for n, v in kc.items()}
        if sets is not None:
            # registered stream: master `valprec` (621104), purpose "kr3", this world and model
            rng = SeedTree(cfg.MASTERS["valprec"]).generator("kr3", cfg.SCOPE,
                                                             cfg.world_key(tag), str(j))
            r3 = known.kr3(*({**sets[x], "canon32": sets[x]["canon"]} for x in ("cal", "val")),
                           rng)
            self.r.sealed_extra[f"KR3:{tag}:{j}:mean"] = r3["sealed_value"]
            self.r.sealed_extra[f"KR3:{tag}:{j}:lower"] = r3["sealed_lower"]
            if not r3["pass"]:
                raise C1GateFailure("FAIL_TECHNICAL/KNOWN_CASE",
                                    f"KC-R {tag}/{j}: KR3 decoy carrier gives a lower bound > M")
            out["KR3"] = True
        return out

    # ------------------------------------------------------------------ E2 gates
    def h2f(self, tag, n):
        rl.validate(self.ctx.release, "E2", self.ctx.attempt_suffix)
        self.tables.setdefault("E2", {})[tag] = {"test": self._table(tag, "test", n)}
        tabs = self.tables["E2"]
        try:
            return gt.lineage(self.load_registry("kreg2"), tabs,
                              {w: self._p_d2a(w) for w in tabs})
        except BaseException:
            tabs.pop(tag, None)  # J-3: a failed world must not fail the later ones (8.1)
            raise

    def t_pre(self, tag, k, tst, rows_val):
        p = self.r.proc(tag)
        canon = self.r.sample(tag, "val", rows_val, 0)[:512]

        def fn(c):
            q, _ = gt.oracle_with_reference(p["T"], p["E"], p["pi"], c)
            return np.concatenate((q, self.r.model_rows(tag, k, "tpre", c)["a"]), axis=1)

        ref = gt.decimal_reference_q(p["T"], p["E"], p["pi"], tst["canon"])
        return gt.t_pre_gate({"test": (tst["orc"]["q"], ref)},
                             self.o_record(tag).get("maps_sha256"), fn, canon)

    # ------------------------------------------------------------------ REL
    def rel(self):
        import os

        return gt.rel_gate(self.ctx.release, self.ctx.worker_session,
                           self.r.registry_ref("K-REG2"), self.ctx.store,
                           os.environ.get("WORKER_SESSION"))

    def table(self) -> dict:
        return {"G0": self.g0, "H1": self.h1, "H2": self.h2, "ORC": self.orc, "CF": self.cf,
                "CR": gt.cr_gate, "KC-R": self.kc_r,
                "SUP": lambda tag, *a: gt.sup_e1(self.r.proc(tag), cfg.world_key(tag), *a),
                "H2F": self.h2f, "T-PRE": self.t_pre, "REL": self.rel}

