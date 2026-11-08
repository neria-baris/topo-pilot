"""HWBM real-root env (job 0278; design D sections 2, 8, 12; API_CONTRACT.md section 17).

Binds the callables the stage drivers (hwbm_jobs) take through `env` to the registered parent
store `hwsg-store` (three worlds, nine step-5000 checkpoints, frozen production charts), reusing
the hwsg_jobs E1/E2 patterns and the existing library code: hwsg_oracle.build_process_g and
identity, hwsc_gates TRAIN-record binding, k4b_driver/k4b_config checkpoint meta checks,
k4b_charts.require_frozen/extend/c0_val_gate, hwsb_eval.b1 (learning criterion, unchanged),
c2_model.activations3/readout_basis/patched_logits, hwbm_registry.build_registry.

Nothing is read at import or at env construction. Checkpoints (state.pt) are loaded only when a
stage asks for a model (`_model`, `_checkpoint`); the registry never opens them. Every parent-store
file is opened through hwsg_config.guard/read_json/read_bytes, which refuse blinded paths.
"""

from __future__ import annotations  # noqa: I001

import contextlib
import json
import shutil
import types
from pathlib import Path

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_inference as inf
import hwbm_readonly as ro
import hwbm_registry as reg
import hwbm_release as rl
import hwsc_config
import hwsc_data
import hwsg_bind
import hwsg_config as gc
import hwsg_handoff
import hwsg_oracle
import hwsg_registry
import numpy as np
import stage_records
from c1_records import C1GateFailure

from topo_pilot.contracts import SeedTree

WORLDS = ("w*", "lo", "mid")
STEP = 5000
KINDS = {"kc_r": ("E1",), "intervention": ("E1", "E2")}  # logit kind -> stages (F-7: VAL in E1)
CHART_FILES = ("PRODUCTION_FROZEN.json",)


@contextlib.contextmanager
def process_code_g():
    """hwsg_bind.process_code_g (six-field process of the hwsg worlds) on hwsc_data only, for the
    sequence-ID code of one draw; no other hwsg world binding is applied."""
    saved = hwsc_data.process_code
    hwsc_data.process_code = hwsg_bind.process_code_g
    try:
        yield
    finally:
        hwsc_data.process_code = saved


class HwbmPolicy:
    """The c2_model policy interface (`require(kind)`), keyed on the stage instead of the C2 gate
    order: KC-R logits only in E1, intervention logits in E1 (VAL, sealed) and E2 (TEST)."""

    def __init__(self, stage: str):
        self.stage = stage

    def require(self, kind) -> None:
        if self.stage not in KINDS.get(kind, ()):
            raise C1GateFailure("FAIL_TECHNICAL", f"{kind} logits refused in stage {self.stage}")

    require_write = require


def scope_key(tag: str) -> tuple:
    """(scope, world key) of the parent lineage: w* is the hwsc-v1 world, lo and mid are hwsg."""
    if tag == "w*":
        return str(hwsc_config.SCOPE), str(hwsc_config.KEY)
    return str(gc.SCOPE), str(gc.world(tag).key)


def checkpoint_expectation(tag: str, j: int, record: dict) -> dict:
    """Expected checkpoint meta of a parent TRAIN record (hwsc_gates.expected_meta_c with the
    parent scope and world key; step 5000 only)."""
    scope, key = scope_key(tag)
    return {"artifact_id": record["checkpoint_ids"][str(STEP)], "artifact_type": "Checkpoint",
            "run_key": [scope, key, int(j)], "step": STEP, "status": "complete",
            "init_seed_key": f"init/{scope}/{key}/{j}",
            "init_seed": SeedTree(int(j)).seed("init", scope, key, int(j)),
            "payload_sha256": record["checksums"][str(STEP)]}


class RealEnv:
    def __init__(self, ctx, root=None):
        self.ctx, self.root = ctx, Path(gc.ROOT if root is None else root)
        self.parent = self.root / "hwsg-store"
        self.policy = HwbmPolicy(ctx.stage)
        self._proc, self._samples, self._models, self._cks = {}, {}, {}, {}
        self._charts, self._inputs, self._table, self._ext = {}, {}, None, {}
        self._built = {}
        self.sealed_extra, self.learn_values = {}, {}  # KR3 values (sealed); LRN captured

    # ------------------------------------------------------------------ paths and records
    def wdir(self, tag) -> Path:
        """Parent store directory of a world: hwsc-store itself for w*, hwsg-store/worlds/<key>."""
        return self.root / "hwsc-store" if tag == "w*" else gc.world_dir(self.parent, tag)

    def masters(self, tag) -> tuple:
        return tuple(hwsc_config.MASTERS if tag == "w*" else gc.world(tag).masters)

    def train_record(self, tag, j) -> tuple:
        wd, rel = self.wdir(tag), f"stages/TRAIN/{j}/TRAIN_RECORD.json"
        return gc.read_json(wd / rel), rel

    # ------------------------------------------------------------------ process, data
    def proc(self, tag) -> dict:
        if tag not in self._proc:
            st = ro.readonly_store(self.wdir(tag))  # content-address check, no write (job 0280)
            if tag == "w*":
                raw = ro.check_process(hwsc_data.build_process_c, st)
                p = 1 - 4 * float(hwsc_config.NEIGHBOUR)
            else:
                raw = ro.check_process(hwsg_oracle.build_process_g, st, tag)
                p = float(gc.world(tag).p_float)
            self._proc[tag] = {"T": np.asarray(raw["T"]), "E": np.asarray(raw["E_canon_shared"]),
                               "pi": np.asarray(raw["pi"]), "p": p, "raw": raw}
        return self._proc[tag]

    def _draw(self, tag, role, n, block):
        key = (tag, role, int(n), int(block))
        if key not in self._samples:
            p = self.proc(tag)
            with process_code_g():
                self._samples[key] = reg.sample_role(p["T"], p["E"], p["pi"], tag, role, n, block)
        return self._samples[key]

    def sample(self, tag, role, n, block):
        return self._draw(tag, role, n, block)[0]

    def ids(self, tag, role, n, block):
        return self._draw(tag, role, n, block)[1]

    # ------------------------------------------------------------------ identity (H1)
    def identity(self, tag) -> bool:
        wd, p = self.wdir(tag), self.proc(tag)
        st, same = ro.readonly_store(wd), True
        if tag == "w*":
            ident = hwsc_data.process_identity(st, p["raw"])
        else:
            ident = hwsg_oracle.identity(st, p["raw"], tag)
            want = hwsg_handoff.load(tag, self.parent)["process_identities"]
            norm = lambda o: json.loads(json.dumps(o, default=str))  # noqa: E731
            same = (norm(ident["ids"]) == norm(want.get("ids"))
                    and ident["arrays_sha256"] == want.get("arrays_sha256"))
        self.check_checkpoints(tag)
        self.production_charts(tag)
        return bool(ident["ok"] and same)

    def check_checkpoints(self, tag) -> dict:
        """Meta (id, step 5000, payload_sha256 = parent TRAIN_RECORD) before any state.pt load;
        reads TRAIN_RECORD.json and <artifacts>/Checkpoint/<id>/meta.json only."""
        import hwsc_gates
        import k4b_config
        import k4b_driver

        wd, out = self.wdir(tag), {}
        for j in self.masters(tag):
            rec, rel = self.train_record(tag, j)
            bound = hwsc_gates._stage_complete_sha(wd, f"TRAIN_{j}", rel)
            if rec.get("status") != "COMPLETE" or bound != stage_records.sha256(wd / rel):
                raise C1GateFailure("FAIL_TECHNICAL/IDENTITY", f"TRAIN record {j} not bound")
            exp = checkpoint_expectation(tag, j, rec)
            r = k4b_config.check_checkpoint_meta(
                k4b_driver.checkpoint_meta(wd / "artifacts", exp["artifact_id"]), exp)
            if r["status"] != "PASS":
                raise C1GateFailure("FAIL_TECHNICAL/IDENTITY",
                                    json.dumps(r["mismatches"], default=str)[:2000])
            out[j] = exp["artifact_id"]
        return out

    # ------------------------------------------------------------------ models (state.pt)
    def _checkpoint(self, tag, j):
        if (tag, j) not in self._cks:
            from topo_pilot.contracts import Checkpoint

            ids = self.check_checkpoints(tag)
            st = ro.readonly_store(self.wdir(tag))
            self._cks[(tag, j)] = st.load(Checkpoint, ids[j], consumer="experiment")
        return self._cks[(tag, j)]

    def _model(self, tag, j):
        import c1_model
        import torch

        if (tag, j) not in self._models:
            self._models[(tag, j)] = c1_model.load_model64(self._checkpoint(tag, j))[0]
            if torch.get_num_threads() != 1:
                raise C1GateFailure("FAIL_TECHNICAL/IDENTITY", "torch threads != 1")
        return self._models[(tag, j)]

    # ------------------------------------------------------------------ charts
    def production_charts(self, tag) -> dict:
        """Frozen production charts of the parent world, re-hashed by require_frozen; no refit."""
        import chart
        import k4b_charts

        if tag not in self._charts:
            wd = self.wdir(tag)
            k4b_charts.require_frozen(wd)
            d, prod = wd / "stages" / "S4a", {}
            for j in self.masters(tag):
                with np.load(gc.guard(d / f"CHART_{j}.npz"), allow_pickle=False) as z:
                    c, g = chart.chart_from_arrays({k: z[k] for k in z.files})
                prod[j] = {"chart": c, "gauge": g}
            self._charts[tag] = prod
        return self._charts[tag]

    def chart_cfg(self) -> dict:
        import k4b_config

        return k4b_config.chart_cfg(gc.k4b_view())

    def model_rows(self, tag, k, role, canon) -> dict:
        """a = resid_post_3 at position 32; phi, supported = production chart extension."""
        import c2_model
        import k4b_charts
        import k4b_data

        j, p = int(k), self.proc(tag)
        inputs = k4b_data.model_inputs(canon, p["raw"]["perm"][j])
        self._inputs[(tag, j, role)] = inputs
        a = c2_model.activations3(self._model(tag, j), inputs)["resid_post_3"]
        pr = self.production_charts(tag)[j]
        ext = k4b_charts.extend(pr["chart"], pr["gauge"], a, self.chart_cfg())
        self._ext[(tag, j, role)] = ext
        return {"a": a, "phi": np.asarray(ext.phase, dtype=np.float64),
                "supported": np.asarray(ext.supported, dtype=bool)}

    def extension(self, tag, k, role, n) -> types.SimpleNamespace:
        """The production-chart extension of the first n rows of the latest `role` draw."""
        e = self._ext[(tag, int(k), role)]
        return types.SimpleNamespace(phase=e.phase[:n], supported=e.supported[:n])

    def head(self, tag, k) -> dict:
        import c2_model

        b = c2_model.readout_basis(self._model(tag, int(k)))
        return {"WU": b["WU"], "gamma": b["gamma"], "beta": b["beta"], "eps": b["ln_eps"],
                "basis": b}

    def logits(self, tag, k, rep) -> np.ndarray:
        """Patched logits at (resid_post_3, 32) on the rows of the latest draw of the stage's
        role (test in E2, val in E1); the row count must match."""
        import c2_model

        role = "test" if self.ctx.stage == "E2" else "val"
        inputs = self._inputs[(tag, int(k), role)]
        if len(inputs) != len(rep):
            raise ValueError(f"patch rows {len(rep)} != draw rows {len(inputs)}")
        return c2_model.patched_logits(self._model(tag, int(k)), inputs, "resid_post_3", rep,
                                       self.policy, "intervention")

    # ------------------------------------------------------------------ gates
    def learning(self, tag, k) -> str:
        """hwsb_eval.b1 unchanged on the VAL draw (float32 model predictive vs the oracle)."""
        import hwsb_eval

        j, p = int(k), self.proc(tag)
        canon = self.sample(tag, "val", cfg.ROWS["val"], 0)
        q = hwsb_eval.oracle_predictives(p["raw"], canon)
        pred = hwsb_eval.model_predictive(self._checkpoint(tag, j), canon, p["raw"]["perm"][j])
        r = hwsb_eval.b1(q, pred)
        if r["status"] == "INCONCLUSIVE" or not np.isfinite(float(r["captured"])):
            raise C1GateFailure("FAIL_TECHNICAL/NUMERICAL", f"LRN {tag}/{j}: G_C {r['G_C']}")
        self.learn_values[(tag, j)] = {"captured": float(r["captured"])}
        return r["status"]

    def _cf_dir(self, tag) -> Path:
        """Per-world hwbm chart workspace: the frozen parent chart files, copied and re-hashed by
        require_frozen, plus this study's own construction ledger (never the parent's)."""
        import k4b_charts

        parent, out = self.wdir(tag), self.ctx.store / "worlds" / scope_key(tag)[1]
        s4a = out / "stages" / "S4a"
        if not (out / k4b_charts.FROZEN).is_file():
            s4a.mkdir(parents=True, exist_ok=True)
            rec = k4b_charts.require_frozen(parent)
            for name in (CHART_FILES[0], *rec["files"]):
                shutil.copyfile(gc.guard(parent / "stages" / "S4a" / name), s4a / name)
        k4b_charts.require_frozen(out)
        return out

    def chart_fidelity(self, tag, k, val_a, val_ids) -> dict:
        """CF: k4b_charts.c0_val_gate on the VAL landmark rows, one direct chart per model."""
        import k4b_charts
        import k4b_data

        j, n = int(k), k4b_data.PANEL
        res = k4b_charts.c0_val_gate([j], self.production_charts(tag), {j: val_a[:n]},
                                     np.asarray(val_ids)[:n], self._cf_dir(tag), self.chart_cfg())
        if res["status"] != "PASS":
            raise C1GateFailure(res["status"], json.dumps(res["per_model"], default=str)[:2000])
        return res["per_model"][j]

    # ------------------------------------------------------------------ O gates, eps, registry
    def o_gates(self, tag) -> dict:
        f = self.ctx.store / "stages" / "O" / "oracle_stats.json"
        g = json.loads(f.read_text("utf-8"))[tag]["gates"]
        return {"O-2": g["O-2"], "O-3": g["O-3"], "O-4": g["O-4"],
                "O-5": {int(k): v for k, v in g["O-5"].items()}, "O-6": g["O-6"]}

    def eps_for(self, name) -> float:
        if self._table is None:
            rel = getattr(self.ctx, "release", None) or {}
            self._table = inf.load_certified(self.ctx.store, rel.get("jb1_suffix", ""))
        return inf.eps_for(name, {"table": self._table})

    def registry(self, version) -> dict:
        out = self.ctx.store / f"registry{self.ctx.attempt_suffix}"
        extra = None
        if version == "K-REG2":
            n = cfg.ROWS
            # hwsc_registry_build reads tab["digest"]/tab["seq_ids"]: tables, not (canon, ids)
            extra = {f"{t}:{r}": hwsg_registry._table((self.sample(t, r, n[r], 0),
                                                       self.ids(t, r, n[r], 0)))
                     for t in WORLDS for r in ("oracle_fit", "oracle_feas", "cal", "val")}
        man = reg.build_registry(version, out, gc.ROOT, gc.SCRATCH, gc.TAGS, extra)
        f = out / f"{version}.json"
        if f.is_file():
            self._built[version] = {"version": version, "sha256": rl.sha256_file(f),
                                    "path": f.relative_to(self.ctx.store).as_posix()}
        return man

    def registry_ref(self, version) -> dict:
        """Path (relative to the store) and sha256 of the manifest built in this stage."""
        if version not in self._built:
            raise C1GateFailure("INCONCLUSIVE/REGISTRY_INCOMPLETE", f"{version} not built here")
        return self._built[version]


def real_env(ctx, root=None) -> dict:
    from hwbm_real_gates import RealGates

    r = RealEnv(ctx, root)
    return {"worlds": WORLDS, "models": {t: list(r.masters(t)) for t in WORLDS},
            "proc": r.proc, "sample": r.sample, "ids": r.ids, "identity": r.identity,
            "learning": r.learning, "model_rows": r.model_rows, "head": r.head,
            "logits": r.logits, "eps_for": r.eps_for, "registry": r.registry,
            "registry_ref": r.registry_ref, "sealed_extra": lambda: dict(r.sealed_extra),
            "learning_values": lambda t, k: r.learn_values.get((t, int(k)), {}),
            "o_gates": r.o_gates, "gates": RealGates(r).table(), "real": r}

