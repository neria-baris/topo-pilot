"""Job 0280 tests: the real gate chain, the CF extension certificate, the read-only content-address
check and the registry digest equivalence. Everything is stubbed or synthetic: no payload.npz or
state.pt is opened, loaded or hashed, and no parent store is touched."""

from __future__ import annotations  # noqa: I001

import dataclasses
import hashlib
import json
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate

TOOLS = Path(__file__).resolve().parents[2] / "tools" / "hwbm"
ALL = ("G0", "H1", "H2", "ORC", "CF", "CR", "KC-R", "SUP", "H2F", "T-PRE", "REL")


class FakeLog:
    def __init__(self):
        self.rows = []

    def add(self, gate, status="PASS", outcome=None, world=None, model=None, scope="all",
            values=None, inputs=None):
        self.rows.append((gate, status, outcome, world, model, scope, values))


def _stubs(calls, fail=None):
    def mk(n):
        def f(*a, **k):
            calls.append(n)
            if fail == n:
                raise hb("c1_records").C1GateFailure("FAIL_TECHNICAL/LINEAGE", "planted")
            return {"stub": 1}
        return f
    return {n: mk(n) for n in ALL}


# ------------------------------------------------------------------------- driver wiring
@pytest.fixture(scope="module")
def chain(tmp_path_factory):
    dry, jobs = hb("hwbm_dry"), hb("hwbm_jobs")
    store, calls, env = tmp_path_factory.mktemp("hwbm-store") / "s", [], dry.dry_env(1)
    env["gates"] = _stubs(calls)
    recs = {}
    for stage in ("O", "E1", "REL", "E2"):
        env["o_gates"] = lambda tag: dry._o_gates_from(store)
        recs[stage] = jobs.run_stage(dry._ctx("0280-t", stage, store, n=dry.N["test"]), env)
        assert not recs[stage].get("failed"), recs[stage]
    return store, calls, recs


def test_e1_runs_every_gate_in_the_registered_order(chain):
    _, calls, recs = chain
    assert recs["E1"]["gates"] == ["G0", "H1", "H2", "ORC",
                                   "LRN", "CF", "CR", "CFID", "KC-R", "SUP",
                                   "LRN", "CF", "CR", "CFID", "KC-R", "SUP", "P1"]  # 0309 F-6
    assert calls[:4] == ["G0", "H1", "H2", "ORC"] and calls.count("G0") == 1


def test_rel_and_e2_run_rel_h2f_and_t_pre_before_the_intervention_support(chain):
    _, calls, recs = chain
    assert recs["REL"]["gates"] == ["REL"]
    assert recs["E2"]["gates"] == ["H2F", "T-PRE", "SUP", "T-PRE", "SUP", "END"]
    assert calls[-3:] == ["H2F", "T-PRE", "T-PRE"]


def test_o_record_binds_the_oracle_maps(chain):
    rec = json.loads((chain[0] / "stages" / "O" / "oracle_stats.json").read_text("utf-8"))
    assert {v["maps_sha256"] for v in rec.values()} == {hb("hwbm_gates").maps_sha256()}


@pytest.mark.parametrize("stage", ["E1", "E2", "REL"])
def test_real_env_without_the_gates_is_fail_technical(tmp_path, stage, monkeypatch):
    dry, jobs = hb("hwbm_dry"), hb("hwbm_jobs")
    monkeypatch.setattr(jobs, "s0_gate", lambda ctx, log: None)  # S0 is tested in test_i_s0
    ctx = dataclasses.replace(dry._ctx("0280-m", stage, tmp_path / "s", n=dry.N["test"]),
                              dry=False)
    out = jobs.run_stage(ctx, dry.dry_env(1))
    assert out["failed"] and out["status"] == "FAIL_TECHNICAL"
    assert not list((tmp_path / "s" / "stages" / stage).glob("STAGE_COMPLETE.json"))


def test_gate_failure_is_logged_and_stops_the_stage(tmp_path):
    dry, jobs = hb("hwbm_dry"), hb("hwbm_jobs")
    env = dry.dry_env(1)
    env["gates"] = _stubs([], fail="H2")
    out = jobs.run_stage(dry._ctx("0280-f", "E1", tmp_path / "s", n=dry.N["test"]), env)
    assert out["failed"] and out["gate"] == "H2" and out["status"] == "FAIL_TECHNICAL/LINEAGE"


def test_run_skips_a_missing_gate_in_dry_and_fails_in_real():
    gt = hb("hwbm_gates")
    log, ctx = FakeLog(), hb("hwbm_dry")._ctx("j", "E1", Path("x"))
    assert gt.run(ctx, {}, log, "G0") is None and not log.rows
    with raises_gate("FAIL_TECHNICAL"):
        gt.run(dataclasses.replace(ctx, dry=False), {"gates": {}}, log, "G0")
    assert log.rows[-1][:3] == ("G0", "FAIL", "FAIL_TECHNICAL")


def test_run_logs_a_declared_non_stopping_outcome_as_fail_and_continues():
    gt, log = hb("hwbm_gates"), FakeLog()
    ctx = hb("hwbm_dry")._ctx("j", "E1", Path("x"))
    gt.run(ctx, {"gates": {"SUP": lambda: {"_outcome": "INCONCLUSIVE/SUPPORT", "F_D": 0.1}}},
           log, "SUP", world="lo", model=3)
    assert log.rows[0][:5] == ("SUP", "FAIL", "INCONCLUSIVE/SUPPORT", "lo", 3)


# ------------------------------------------------------------------------- G0
def _g0_release(tmp_path):
    add = {}
    for n in ("25", "26", "43", "44", "47"):
        f = tmp_path / f"add{n}.md"
        f.write_bytes(f"addendum {n}".encode())
        add[n] = {"path": str(f), "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}
    fz = tmp_path / "FREEZE.json"
    fz.write_bytes(b"freeze")
    return {"schema": "hwbm-release-v1", "addenda": add, "freeze_path": str(fz),
            "freeze_sha256": hashlib.sha256(b"freeze").hexdigest(), "protocol_sha256": "cd" * 32,
            "kreg1_path": "registry/K-REG1.json", "kreg1_sha256": "11" * 32,
            "kreg1_certificate": "cert", "worker_session": "s1", "attempt_suffix": "",
            "kreg2_path": "registry/K-REG2.json", "kreg2_sha256": "aa" * 32,
            "accept": True, "N": 8192}


def test_g0_passes_and_refuses_each_authority_defect(tmp_path):
    gt = hb("hwbm_gates")
    rel, store = _g0_release(tmp_path), tmp_path / "hwsg-store"
    store.mkdir()
    (store / "OPERATION_ACTIVE.json").write_text('{"stage": "REG2", "state": "idle"}')
    assert gt.g0(rel, [store], [])["freeze_sha256"] == rel["freeze_sha256"]
    bad = json.loads(json.dumps(rel))
    bad["addenda"]["43"]["sha256"] = "0" * 64
    for release, stores, hits in ((bad, [store], []), ({**rel, "freeze_sha256": ""}, [store], []),
                                  ({**rel, "addenda": {}}, [store], []), (rel, [store], ["h"])):
        with raises_gate("INCONCLUSIVE/AUTHORITY"):
            gt.g0(release, stores, hits)
    (store / "OPERATION_ACTIVE.json").write_text('{"state": "running"}')
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        gt.g0(rel, [store], [])
    (store / "OPERATION_ACTIVE.json").unlink()
    (store / "RUN.lock").write_text("x")
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        gt.g0(rel, [store], [])


# ------------------------------------------------------------------------- H2, H2F
class Reg:
    def __init__(self, digests=(), seqs=()):
        self.d, self.seq_ids = set(digests), set(seqs)
        self.sealed_ranges, self.predicates = {}, ["sealed_d2a"]

    def contains(self, d):
        return np.array([x in self.d for x in np.asarray(d).astype(str)], dtype=bool)


def _tab(seed, n, lo, hi=36):
    canon = np.random.default_rng(seed).integers(5, hi, size=(n, 32)).astype(np.uint8)
    return canon, np.arange(lo, lo + n, dtype=np.int64)


def test_lineage_passes_disjoint_tables_and_refuses_collision_and_risk():
    gt = hb("hwbm_gates")
    cal, val = _tab(1, 20, 100), _tab(2, 20, 200)
    out = gt.lineage(Reg(), {"lo": {"cal": cal, "val": val}}, {"lo": 1e-9})
    assert out["collisions"] == 0 and out["risk"] == {"lo": str(Fraction(40) * Fraction(1e-9))}
    for tabs, reg in (({"cal": cal, "val": (cal[0], val[1])}, Reg()),  # shared history
                      ({"cal": cal, "val": val}, Reg(seqs=[105])),  # sequence ID in the registry
                      ({"cal": cal, "val": (val[0], cal[1])}, Reg())):  # shared sequence IDs
        with raises_gate("FAIL_TECHNICAL/LINEAGE"):
            gt.lineage(reg, {"lo": tabs}, {"lo": 1e-9})
    with raises_gate("FAIL_TECHNICAL/LINEAGE"):  # 40 rows * 0.5 > 1/100
        gt.lineage(Reg(), {"lo": {"cal": cal, "val": val}}, {"lo": 0.5})
    low = (np.zeros((3, 32), dtype=np.uint8), np.arange(900, 903))  # sealed D-2a alphabet rows
    with raises_gate("FAIL_TECHNICAL/LINEAGE"):
        gt.lineage(Reg(), {"lo": {"cal": cal, "val": low}}, {"lo": 1e-9})


def test_canon_ids_tables_and_hist_form_give_the_same_registry_digests():
    reg, hr, kd = hb("hwbm_registry"), hb("hwsg_registry"), hb("k4b_data")
    canon, ids = _tab(7, 50, 1000)
    hist = kd.history_table(canon, ids, "cal", 0)
    tup = hr._table((canon, ids))
    assert np.array_equal(tup["digest"], hist["digest"]) and tup["digest"].dtype == "<U64"
    assert np.array_equal(tup["seq_ids"], hist["seq_ids"])
    assert reg._digest_set((canon, ids)) == reg._digest_set(hist)
    shuf = np.random.default_rng(3).permutation(50)  # HIST sorts by ID; the set is order-free
    assert reg._digest_set((canon[shuf], ids[shuf])) == reg._digest_set(hist)
    regd = Reg(hist["digest"][:2])
    a = hb("hwsc_data").separation_c(regd, {"cal": tup})
    b = hb("hwsc_data").separation_c(regd, {"cal": hist})
    assert a["collisions"] == b["collisions"] == {"cal_R": 2}


# ------------------------------------------------------------------------- ORC, T-PRE
def test_orc_gate_binds_maps_and_checks_sums_and_reference_rows():
    gt, dry = hb("hwbm_gates"), hb("hwbm_dry")
    k = dry.kernel()
    canon = np.random.default_rng(0).integers(0, 36, size=(30, 32)).astype(np.uint8)
    q, ref = gt.oracle_with_reference(k["T"], k["E"], k["pi"], canon)
    assert gt.orc_gate({"cal": (q, ref)}, gt.maps_sha256())["cal"]["row_sum_err"] < 1e-12
    with raises_gate("FAIL_TECHNICAL/ORACLE"):
        gt.orc_gate({"cal": (q, ref)}, "0" * 64)
    with raises_gate("FAIL_TECHNICAL/ORACLE"):
        gt.orc_gate({"cal": (q, ref)}, None)
    with raises_gate("FAIL_TECHNICAL/ORACLE"):
        gt.orc_gate({"cal": (q * 1.001, ref)}, gt.maps_sha256())
    with raises_gate("FAIL_TECHNICAL/ORACLE"):
        gt.orc_gate({"cal": (q, ref * 1.0000001)}, gt.maps_sha256())


def test_t_pre_gate_needs_bitwise_determinism_on_the_512_val_rows():
    gt, dry = hb("hwbm_gates"), hb("hwbm_dry")
    k = dry.kernel()
    canon = np.random.default_rng(1).integers(0, 36, size=(512, 32)).astype(np.uint8)
    q, ref = gt.oracle_with_reference(k["T"], k["E"], k["pi"], canon)
    ok = lambda c: np.asarray(c, dtype=np.float64) * 2.0  # noqa: E731
    out = gt.t_pre_gate({"test": (q, ref)}, gt.maps_sha256(), ok, canon)
    assert out["determinism_rows"] == 512
    state = {"n": 0}

    def drift(c):
        state["n"] += 1
        return np.asarray(c, dtype=np.float64) + state["n"] * 1e-300 * 0 + (state["n"] - 1) * 1e-12

    with raises_gate("FAIL_TECHNICAL/DETERMINISM"):
        gt.t_pre_gate({"test": (q, ref)}, gt.maps_sha256(), drift, canon)
    with raises_gate("FAIL_TECHNICAL/ORACLE"):
        gt.t_pre_gate({"test": (q, ref)}, "bad", ok, canon)


# ------------------------------------------------------------------------- CF extension certificate
class _Scores:
    @staticmethod
    def oracle_moments(*a):
        return {32: 0, 4: 0}

    @staticmethod
    def endpoint_arrays(phase, sup, m32, m4):
        return {}


def _cert(bmax):
    class C:
        @staticmethod
        def references(*a):
            return []

        @staticmethod
        def envelopes():
            return {}

        @staticmethod
        def endpoint_bounds(*a):
            return {"max": {"minus": Fraction(1, 10**6), "plus": bmax, "norm": Fraction(0)}}
    return C


def test_extension_certificate_passes_at_the_cap_and_is_chart_unavailable_above_it():
    gt = hb("hwbm_gates")
    raw = {"T": 0, "E_canon_shared": 0, "pi": 0, "features": 0, "coords": 0}
    ext = type("E", (), {"phase": np.zeros(3), "supported": np.ones(3, bool)})()
    ok = gt.extension_certificate(raw, np.zeros((3, 32)), ext, _Scores, _cert(Fraction(1, 10**4)))
    assert ok["extension_max_B"] == 1e-4
    with raises_gate("INCONCLUSIVE/CHART_UNAVAILABLE"):
        gt.extension_certificate(raw, np.zeros((3, 32)), ext, _Scores, _cert(Fraction(11, 10**5)))


def test_cr_gate_rechecks_rank_ratio_and_identities():
    gt, car = hb("hwbm_gates"), hb("hwbm_carrier")
    rng = np.random.default_rng(0)
    phi = rng.uniform(0, 2 * np.pi, 400)
    a = np.outer(np.cos(phi), rng.normal(size=128)) + np.outer(np.sin(phi), rng.normal(size=128))
    carrier = car.fit_carrier(a + 0.01 * rng.normal(size=a.shape), phi, np.ones(400, bool))
    assert gt.cr_gate(carrier, a)["cond_B1"] == carrier.cond_B1
    with raises_gate("INCONCLUSIVE/CARRIER_UNIDENTIFIABLE"):
        gt.cr_gate(dataclasses.replace(carrier, cond_B1=1e9), a)


# ------------------------------------------------------------------------- SUP (E1), REL
def test_sup_e1_reports_a_failing_dose_arm_as_support_outcome_without_stopping(monkeypatch):
    gt, sup = hb("hwbm_gates"), hb("hwbm_support")
    iv, pl = hb("hwbm_intervention"), hb("hwbm_placebo")
    monkeypatch.setattr(sup, "fit_support", lambda a, w: "fit")
    monkeypatch.setattr(iv, "oracle_reference", lambda *a: "ref")
    monkeypatch.setattr(pl, "placebo_frames", lambda *a: [])
    g = {"F_D": 0.04, "cap": 0.06, "dose_ok": False, "placebo_unsupported": ["pl1_plus"],
         "status": "INCONCLUSIVE/SUPPORT"}
    monkeypatch.setattr(sup, "e1_support", lambda *a: g)
    z = np.zeros((4, 32), dtype=np.uint8)
    cal = {"a": 0, "canon": z}
    val = {"orc": {"b32": 0}, "a": 0, "c": 0, "canon": z, "kappa": 0}
    car = type("C", (), {"B1": 0})()
    out = gt.sup_e1({"T": 0, "E": 0}, "k", 3, cal, val, car)
    assert out["_outcome"] == "INCONCLUSIVE/SUPPORT" and out["placebo_unsupported"] == 1
    monkeypatch.setattr(sup, "e1_support", lambda *a: dict(g, status="PASS", dose_ok=True))
    assert "_outcome" not in gt.sup_e1({"T": 0, "E": 0}, "k", 3, cal, val, car)


def test_rel_gate_validates_release_a_and_checks_the_built_manifest_against_its_record():
    gt = hb("hwbm_gates")
    d = Path(tempfile.mkdtemp())
    rel = {k: v for k, v in _g0_release(d).items() if not k.startswith("kreg2")}  # release A
    (d / "registry").mkdir()
    f = d / "registry" / "K-REG2.json"
    f.write_bytes(b"{}")
    built = {"version": "K-REG2", "path": "registry/K-REG2.json",
             "sha256": hashlib.sha256(b"{}").hexdigest()}
    out = gt.rel_gate(rel, "s1", built, d)
    assert out == {"n_star": 8192, "kreg2_path": built["path"], "kreg2_sha256": built["sha256"]}
    bad = (dict(rel, accept=False), dict(rel, N=4096), dict(rel, worker_session=""),
           {k: v for k, v in rel.items() if k != "kreg1_path"})
    for r in bad:
        with raises_gate("INCONCLUSIVE/AUTHORITY"):
            gt.rel_gate(r, "s1", built, d)
    for b2, ses, live in ((dict(built, sha256="0" * 64), "s1", None),
                          (dict(built, path="registry/none.json"), "s1", None),
                          (dict(built, version="K-REG1"), "s1", None),
                          (built, "", None), (built, "s1", "other")):
        with raises_gate("INCONCLUSIVE/AUTHORITY"):
            gt.rel_gate(rel, ses, b2, d, live)
    f.write_bytes(b"{ }")  # the manifest changed after REL recorded it
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        gt.rel_gate(rel, "s1", built, d)


def test_ref_rows_is_a_registered_config_constant_used_by_the_decimal_reference():
    import inspect

    assert hb("hwbm_config").REF_ROWS == 64
    assert "cfg.REF_ROWS" in inspect.getsource(hb("hwbm_gates").decimal_reference_q)


def test_extension_certificate_covers_all_rows_and_shares_references_across_models():
    gt = hb("hwbm_gates")
    raw = {"T": 0, "E_canon_shared": 0, "pi": 0, "features": 0, "coords": 0}
    ext = type("E", (), {"phase": np.zeros(700), "supported": np.ones(700, bool)})()
    calls, cache = [], {}

    class Refs(_Scores):
        @staticmethod
        def oracle_moments(*a):
            calls.append("m")
            return {32: 0, 4: 0}

    out = [gt.extension_certificate(raw, np.zeros((700, 32)), ext, Refs, _cert(Fraction(1, 10**6)),
                                    cache) for _ in range(3)]
    assert calls == ["m"] and out[0]["extension_rows"] == 700  # references built once per world
    assert out[2]["extension_cpu_s"] >= 0
