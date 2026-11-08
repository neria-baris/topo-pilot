"""Job 0292 tests: the pre-launch findings F-1, F-3 to F-8, F-10, F-11 (job 0291 review).
Temp repo, temp stores only; no real stage."""

from __future__ import annotations  # noqa: I001

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate

TASK, SESS = "AB" * 32, "sess-j-0292"


def _ctx(store, stage, suffix="", n=None, release=None):
    jobs = hb("hwbm_jobs")
    rel = {"N": n, "accept": True, "protocol_sha256": "dry"} if release is None else release
    return jobs.StageContext("j292", stage, store, rel, "dry-session", True, suffix, None,
                             f"j292-{stage}{suffix}", 1e9)


# --------------------------------------------------------------------------- F-3, F-4, F-11
def test_rewrite_argv_leaves_the_child_command_untouched():
    hm = hb("hwbm_meter")
    argv = ["--label", "x", "--max-cpu", "600", "--", "python", "j.py", "--max-cpu", "12",
            "--max-wall=3"]
    out = hm.rewrite_argv(argv, 5000.0)
    i = out.index("--")
    assert out[i:] == ["--", "python", "j.py", "--max-cpu", "12", "--max-wall=3"]
    assert out[:i] == ["--label", "x", "--max-cpu", "5000.0", "--max-wall", "inf"]
    assert argv[3] == "600"  # not mutated
    args = hm.effective_args(argv, 5000.0)
    assert args.max_cpu == 5000.0
    assert args.cmd == ["python", "j.py", "--max-cpu", "12", "--max-wall=3"]


def test_rewrite_argv_without_separator_still_drops_and_appends():
    hm = hb("hwbm_meter")
    assert hm.rewrite_argv(["--max-cpu=1", "--label", "x"], 3.0) == [
        "--label", "x", "--max-cpu", "3.0", "--max-wall", "inf"]


def test_prepare_store_creates_ledger_and_lock_idempotently(tmp_path):
    hm = hb("hwbm_meter")
    store = tmp_path / "new-store"
    out = hm.prepare_store(store, SESS)
    assert sorted(out["created"]) == ["RUN.lock", "cpu_ledger.json"]
    led = json.loads((store / "cpu_ledger.json").read_text("utf-8"))
    assert led == {"schema": "x4-oracle-profile-ledger-v1", "cumulative_cpu_s": 0.0,
                   "cumulative_measured_cpu_s": 0.0, "cumulative_tail_allowance_s": 0.0,
                   "entries": []}
    assert json.loads((store / "RUN.lock").read_text("utf-8")) == {"session": SESS}
    led["entries"].append({"label": "keep"})
    (store / "cpu_ledger.json").write_text(json.dumps(led), "utf-8")
    assert hm.prepare_store(store, SESS) == {"created": []}  # same session: nothing touched
    assert json.loads((store / "cpu_ledger.json").read_text("utf-8"))["entries"] == [
        {"label": "keep"}]


def test_prepare_store_never_overwrites_another_sessions_lock(tmp_path):
    hm = hb("hwbm_meter")
    store = tmp_path / "s"
    store.mkdir()
    (store / "RUN.lock").write_text(json.dumps({"session": "someone-else"}), "utf-8")
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        hm.prepare_store(store, SESS)
    assert json.loads((store / "RUN.lock").read_text("utf-8")) == {"session": "someone-else"}
    (store / "RUN.lock").write_text("not json", "utf-8")
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        hm.prepare_store(store, SESS)
    assert (store / "RUN.lock").read_text("utf-8") == "not json"


def test_prepared_store_passes_the_inherited_ledger_and_lock_checks(tmp_path):
    hm, meter = hb("hwbm_meter"), hb("meter")
    store = tmp_path / "s"
    hm.prepare_store(store, SESS)
    hm.bind("j292", TASK, store, SESS, 100.0)
    assert meter.load_ledger()["entries"] == []
    args = type("A", (), {"lock_owner": None, "mode": "run"})()
    assert meter.lock_refusal(args) is None


def test_child_env_creates_the_temp_folder(tmp_path):
    hm = hb("hwbm_meter")
    env = hm.child_env("j292", tmp_path / "hwbm-store", base={})
    tmp = Path(env["TEMP"])
    assert tmp.is_dir() and tmp.name == "tmp-j292" and tmp.parent == tmp_path / "hwbm-store"
    assert env["TMP"] == env["TMPDIR"] == env["TEMP"]
    hm.child_env("j292", tmp_path / "hwbm-store", base={})  # idempotent


# ------------------------------------------------------------------------------------- F-1
def test_suite_basetemp_is_outside_the_root_with_a_test_hwbm_component(tmp_path, monkeypatch):
    jobs, rec = hb("hwbm_jobs"), hb("hwbm_records")
    seen = []
    monkeypatch.setattr(jobs.subprocess, "call", lambda cmd, cwd=None: seen.append(cmd) or 0)
    store = tmp_path / "root" / "hwbm-store"
    store.mkdir(parents=True)
    ctx = _ctx(store, "JB1", suffix="GATES")
    log = rec.Gates(ctx, tmp_path)
    jobs._suite(ctx, {}, log, "JB1")
    bt = Path(seen[0][seen[0].index("--basetemp") + 1])
    assert bt == jobs.PF_BASETEMP_ROOT / "test_hwbm-j292GATES"
    assert not str(bt).replace("\\", "/").startswith(str(store.parent).replace("\\", "/"))
    assert str(bt).replace("\\", "/").startswith("X:/Downloads/hwbm-pytest/")
    assert "topo-scratch" not in str(bt)


# ------------------------------------------------------------------------------- F-5, F-6
@pytest.fixture(scope="module")
def jb1_store(tmp_path_factory):
    jobs, dry = hb("hwbm_jobs"), hb("hwbm_dry")
    store = tmp_path_factory.mktemp("jb1") / "hwbm-store"
    store.mkdir()
    rec = jobs.run_stage(_ctx(store, "JB1"), dry.dry_env(1))
    return store, rec


def test_jb1_writes_the_certified_table_into_the_store_only(jb1_store):
    store, rec = jb1_store
    est, so = hb("hwbm_estimands"), hb("hwbm_stage_o")
    assert not rec.get("failed"), rec
    f = store / "stages" / "JB1" / "num_cert.json"
    sha = hashlib.sha256(f.read_bytes()).hexdigest()
    assert rec["outputs"]["num_cert.json"] == sha and rec["num_cert_sha256"] == sha
    tab = json.loads(f.read_text("utf-8"))
    assert tab["schema"] == "hwbm-num-cert-v1" and "NUM-CERT" in rec["gates"]
    bare = set(est.STAT_ORDER) | set(so.O_NAMES)
    assert set(tab["eps"]) | set(tab["omitted_nonfinite"]) == bare  # bare names only, no world key
    assert all(0 < v < 1e-3 and np.isfinite(v) for v in tab["eps"].values())
    assert not (Path(hb("hwbm_config").REPO) / "tools" / "hwbm" / "num_cert.json").exists()


def test_load_certified_checks_the_sha_against_the_jb1_record(jb1_store, tmp_path):
    inf = hb("hwbm_inference")
    store, _ = jb1_store
    tab = inf.load_certified(store)
    assert inf.eps_for("G_R", {"table": tab}) == tab["eps"]["G_R"]
    assert inf.eps_for("Omega_2", {"table": tab}) == tab["eps"]["Omega_2"]
    bad = tmp_path / "copy"
    (bad / "stages").mkdir(parents=True)
    import shutil

    shutil.copytree(store / "stages" / "JB1", bad / "stages" / "JB1")
    (bad / "stages" / "JB1" / "num_cert.json").write_text(json.dumps({"eps": {"G_R": 9.0}}), "utf-8")
    with raises_gate("INCONCLUSIVE/NUMERICAL"):
        inf.load_certified(bad)
    with raises_gate("INCONCLUSIVE/NUMERICAL"):
        inf.eps_for("G_R", {"table": None})
    with raises_gate("INCONCLUSIVE/NUMERICAL"):
        inf.eps_for("W*:G_R", {"table": tab})  # a world-prefixed key is not a certified name


def test_stage_o_asks_for_bare_statistic_names(tmp_path):
    jobs, dry = hb("hwbm_jobs"), hb("hwbm_dry")
    env, asked = dry.dry_env(1), []
    env["eps_for"] = lambda name: asked.append(name) or 0.0
    store = tmp_path / "st"
    store.mkdir()
    rec = jobs.run_stage(_ctx(store, "O"), env)
    assert not rec.get("failed"), rec
    assert asked == list(jobs.O_NAMES) and all(":" not in a for a in asked)


# ---------------------------------------------------------------------------------------- F-7
def _fake_inventory(monkeypatch, root, extra_violation=True):
    k4b, hwsg = hb("k4b_registry"), hb("hwsg_registry")
    inv = k4b.inventory(root)

    def fake(root_, readers):
        viol = [{"name": "hwbm-store", "reason": "deep-scanned arrays"}] if extra_violation else []
        return {"inv": inv, "classes": k4b.classify(inv, {}), "violations": viol,
                "unlisted": ["hwbm-store"], "status": "INCONCLUSIVE/REGISTRY_INCOMPLETE"}

    monkeypatch.setattr(hwsg, "inventory_g", fake)


def _own_store(root):
    st = root / "hwbm-store"
    (st / "registry").mkdir(parents=True)
    np.savez(st / "registry" / "K-REG1_digests.npz", digests=np.array(["a" * 64]),
             seq_ids=np.arange(5))
    np.savez(st / "registry" / "K-REG1_digests.SUPERSEDED.npz", digests=np.array(["b" * 64]),
             seq_ids=np.arange(5))
    c = st / "worlds" / "lo" / "stages" / "S4a"
    c.mkdir(parents=True)
    np.savez(c / "CHART_0.npz", seq_ids=np.arange(3), centres=np.zeros(3))
    return st


def test_hwbm_store_is_the_own_store_in_the_registry_inventory(tmp_path, monkeypatch):
    reg = hb("hwbm_registry")
    root = tmp_path / "root"
    _own_store(root)
    _fake_inventory(monkeypatch, root)
    out = reg.inventory_own(root, {})
    assert out["status"] == "PASS" and out["violations"] == [] and "hwbm-store" not in out["unlisted"]
    assert out["classes"]["hwbm-store"]["class"] == "SCANNED"
    names = {Path(f).name for f in out["inv"]["hwbm-store"]["history_files"]
             + out["inv"]["hwbm-store"]["identity_refs"]}
    assert {"K-REG1_digests.npz", "CHART_0.npz"} <= names


def test_hwbm_store_unclassified_array_fails_closed(tmp_path, monkeypatch):
    reg = hb("hwbm_registry")
    root = tmp_path / "root"
    st = _own_store(root)
    (st / "stray").mkdir()
    np.savez(st / "stray" / "other.npz", seq_ids=np.arange(3))
    (st / "stray" / "bad.npz").write_bytes(b"not an npz")
    _fake_inventory(monkeypatch, root)
    out = reg.inventory_own(root, {})
    assert out["status"] == "INCONCLUSIVE/REGISTRY_INCOMPLETE"
    assert [v["name"] for v in out["violations"]] == ["hwbm-store"]
    assert out["classes"]["hwbm-store"]["class"] == "INCOMPLETE"
    assert reg.own_store_class(st / "registry" / "K-REG2_digests.npz") == "registry_digests"
    assert reg.own_store_class(st / "worlds" / "lo" / "stages" / "S3" / "HIST_0.npz") == "draw_table"
    assert reg.own_store_class(st / "stray" / "other.npz") is None
    assert reg.own_store_class(tmp_path / "other-store" / "K-REG1_digests.npz") is None


def test_other_stores_violations_are_kept(tmp_path, monkeypatch):
    reg, hwsg = hb("hwbm_registry"), hb("hwsg_registry")
    root = tmp_path / "root"
    _own_store(root)
    _fake_inventory(monkeypatch, root)
    real = hwsg.inventory_g

    def with_other(root_, readers):
        r = real(root_, readers)
        return dict(r, violations=r["violations"] + [{"name": "other-store", "reason": "x"}])

    monkeypatch.setattr(hwsg, "inventory_g", with_other)
    out = reg.inventory_own(root, {})
    assert [v["name"] for v in out["violations"]] == ["other-store"]
    assert out["status"] == "INCONCLUSIVE/REGISTRY_INCOMPLETE"


# ---------------------------------------------------------------------------------------- F-8
@pytest.mark.parametrize("stage,version", [("ID_REG1", "K-REG1"), ("REL", "K-REG2")])
@pytest.mark.parametrize("status", ["INCONCLUSIVE/REGISTRY_INCOMPLETE", "FAIL_TECHNICAL/LINEAGE",
                                    None])
def test_registry_status_other_than_pass_fails_the_stage(tmp_path, stage, version, status):
    jobs = hb("hwbm_jobs")
    env = {"worlds": ("w*",), "identity": lambda t: True,
           "registry": lambda v: {"status": status} if status else {}}
    store = tmp_path / "st"
    store.mkdir()
    rec = jobs.run_stage(_ctx(store, stage), env)
    d = jobs.stage_dir(_ctx(store, stage))
    assert rec["failed"] and (d / "FAILURE.json").is_file()
    assert not (d / "STAGE_COMPLETE.json").exists()
    assert rec["status"] == (status or "INCONCLUSIVE/REGISTRY_INCOMPLETE")
    assert version in rec["reason"]


@pytest.mark.parametrize("stage", ["ID_REG1", "REL"])
def test_registry_pass_completes_the_stage(tmp_path, stage):
    jobs = hb("hwbm_jobs")
    env = {"worlds": ("w*",), "identity": lambda t: True, "registry": lambda v: {"status": "PASS"}}
    store = tmp_path / "st"
    store.mkdir()
    rec = jobs.run_stage(_ctx(store, stage), env)
    assert not rec.get("failed") and rec["world_failures"] == []


# --------------------------------------------------------------------------------------- F-10
def _two_world_env(gates):
    dry = hb("hwbm_dry")
    env = dry.dry_env(1)
    env.update(worlds=("w*", "lo"), models={"w*": [0, 1], "lo": [0, 1]}, gates=gates)
    return env


def _fail_for(tag_bad, status):
    cf = hb("c1_records").C1GateFailure

    def gate(tag=None, *a, **k):
        if tag_bad is None or tag == tag_bad:
            raise cf(status, f"planted at {tag}")
        return {}

    return gate


def test_id_reg1_h1_failure_drops_only_that_world(tmp_path):
    jobs = hb("hwbm_jobs")
    env = {"worlds": ("w*", "lo"), "identity": lambda t: t != "lo",
           "registry": lambda v: {"status": "PASS"}}
    store = tmp_path / "st"
    store.mkdir()
    rec = jobs.run_stage(_ctx(store, "ID_REG1"), env)
    assert not rec.get("failed")
    assert [(f["world"], f["gate"], f["scope"]) for f in rec["world_failures"]] == [
        ("lo", "H1", "world:lo")]
    env["identity"] = lambda t: False
    rec2 = jobs.run_stage(_ctx(store, "ID_REG1", "X"), env)
    assert rec2["failed"] and rec2["status"] == "FAIL_TECHNICAL/IDENTITY"


def test_e1_world_scope_failure_continues_with_the_other_worlds(tmp_path):
    jobs = hb("hwbm_jobs")
    env = _two_world_env({"H2": _fail_for("lo", "FAIL_TECHNICAL/LINEAGE")})
    store = tmp_path / "st"
    store.mkdir()
    rec = jobs.run_stage(_ctx(store, "E1"), env)
    assert not rec.get("failed"), rec
    assert [(f["world"], f["gate"], f["status"], f["scope"]) for f in rec["world_failures"]] == [
        ("lo", "H2", "FAIL_TECHNICAL/LINEAGE", "world:lo")]
    d = jobs.stage_dir(_ctx(store, "E1"))
    p1 = json.loads((d / "p1.json").read_text("utf-8"))
    assert {n.split(":")[0] for n in p1["se_V"]} == {"w*"}
    lines = [json.loads(x) for x in (d / "gates.jsonl").read_text("utf-8").splitlines()]
    bad = [x for x in lines if x["gate"] == "H2" and x["status"] == "FAIL"]
    assert len(bad) == 1 and bad[0]["world"] == "lo" and bad[0]["scope"] == "world"
    assert (d / "world_failures.json").is_file()
    assert (d / "STAGE_COMPLETE.json").is_file() and not (d / "FAILURE.json").exists()


def test_e1_fails_only_when_no_world_is_left(tmp_path):
    jobs = hb("hwbm_jobs")
    cf = hb("c1_records").C1GateFailure

    def bad(tag, *a, **k):
        raise cf("FAIL_TECHNICAL/LINEAGE", f"planted at {tag}")

    store = tmp_path / "st"
    store.mkdir()
    rec = jobs.run_stage(_ctx(store, "E1"), _two_world_env({"H2": bad}))
    d = jobs.stage_dir(_ctx(store, "E1"))
    assert rec["failed"] and rec["status"] == "FAIL_TECHNICAL/LINEAGE"
    assert len(json.loads((d / "world_failures.json").read_text("utf-8"))) == 2
    assert not (d / "STAGE_COMPLETE.json").exists()


def test_e1_all_scope_gate_failure_still_stops_the_stage(tmp_path):
    jobs = hb("hwbm_jobs")
    store = tmp_path / "st"
    store.mkdir()
    for name, status in (("G0", "INCONCLUSIVE/AUTHORITY"), ("KC-R", "FAIL_TECHNICAL/KNOWN_CASE")):
        env = _two_world_env({name: _fail_for(None, status)})
        rec = jobs.run_stage(_ctx(store, "E1", name), env)
        assert rec["failed"] and rec["status"] == status and rec["scope"] == "all"


def test_e2_world_scope_failure_continues_with_the_other_worlds(tmp_path):
    jobs = hb("hwbm_jobs")
    gates = {"H2F": _fail_for("lo", "FAIL_TECHNICAL/LINEAGE")}
    env = _two_world_env(gates)
    store = tmp_path / "st"
    store.mkdir()
    assert not jobs.run_stage(_ctx(store, "E1"), env).get("failed")
    env["o_gates"] = lambda tag: {"O-2": True, "O-3": True, "O-4": True, "O-5": {2: True, 3: True},
                                  "O-6": "high-coverage"}
    ctx = _ctx(store, "E2", n=env["n_test"])
    rec = jobs.run_stage(ctx, env)
    assert not rec.get("failed"), rec
    assert [(f["world"], f["gate"], f["scope"]) for f in rec["world_failures"]] == [
        ("lo", "H2F", "world:lo")]
    outs = sorted(rec["outputs"])
    # job 0316 J-5: the dropped world is reported with failed records; only w* has real ones
    assert outs == ["outcome_lo_0.json", "outcome_lo_1.json", "outcome_wS_0.json",
                    "outcome_wS_1.json"]
    d = jobs.stage_dir(ctx)
    for o in outs:
        assert bool(json.loads((d / o).read_text("utf-8")).get("failed")) == o.startswith("outcome_lo")
