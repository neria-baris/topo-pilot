"""Job 0278 tests: the real-root env wiring and the frozen inventory. No protected payload
(payload.npz, state.pt) is opened, loaded or hashed: parent-store files are replaced by tmp-path
fixtures or stubs, and every model, chart and checkpoint load is monkeypatched."""

from __future__ import annotations  # noqa: I001

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate

TABLE = Path(__file__).resolve().parents[2] / "tools" / "hwbm" / "registry_inventory.json"


class FakeCtx:
    def __init__(self, store, stage="E1", suffix=""):
        self.store, self.stage, self.attempt_suffix = Path(store), stage, suffix


class FakeLog:
    def __init__(self):
        self.rows = []

    def add(self, gate, status="PASS", outcome=None, world=None, model=None, scope="all",
            values=None, inputs=None):
        self.rows.append((gate, status, outcome, world, model, values))


def make(tmp_path, stage="E1"):
    real = hb("hwbm_real")
    return real.RealEnv(FakeCtx(tmp_path / "hwbm-store", stage), root=tmp_path)


# ------------------------------------------------------------------------- inventory table
def test_inventory_table_shape_and_expected_names():
    tab = json.loads(TABLE.read_bytes().decode("utf-8"))
    assert {"root", "scratch", "scratch_prefixes"} <= set(tab)
    assert "hwbm-store" in tab["root"] and "hwsg-store" in tab["root"]
    assert "agent-handoff" in tab["root"] and "topo-pilot-hwbm" in tab["root"]
    assert tab["root"] == sorted(set(tab["root"])) and tab["scratch"] == sorted(set(tab["scratch"]))
    names = tab["root"] + tab["scratch"] + tab["scratch_prefixes"]
    cfg = hb("hwbm_config")
    assert not [n for n in names if cfg.hwsus_forbidden(n) or n.lower().startswith("hwsus")]
    assert {"hwbm-dry-", "hwbm-run-", "test_hwbm-"} <= set(tab["scratch_prefixes"])
    assert "num_cert" not in TABLE.read_text("utf-8")


def test_inventory_table_is_accepted_for_its_own_listing_and_rejects_an_unknown_folder(tmp_path):
    reg = hb("hwbm_registry")
    tab = json.loads(TABLE.read_bytes().decode("utf-8"))
    root, scratch = tmp_path / "root", tmp_path / "scratch"
    for n in tab["root"]:
        (root / n).mkdir(parents=True)
    for n in tab["scratch"][:20] + ["hwbm-dry-0279", "test_hwbm-x"]:
        (scratch / n).mkdir(parents=True)
    out = reg.inventory_check(root, scratch, TABLE)
    assert out["sha256"] == hashlib.sha256(TABLE.read_bytes()).hexdigest()
    (scratch / "fresh-unlisted").mkdir()
    with raises_gate("INCONCLUSIVE/REGISTRY_INCOMPLETE"):
        reg.inventory_check(root, scratch, TABLE)
    (scratch / "fresh-unlisted").rmdir()
    (root / "hwsus-store").mkdir()
    with raises_gate("INCONCLUSIVE/REGISTRY_INCOMPLETE"):
        reg.inventory_check(root, scratch, TABLE)


def test_inventory_table_names_no_payload_or_summary_path():
    text = TABLE.read_text("utf-8").lower()
    for bad in ("payload.npz", "state.pt", "00_read_me_first", "research_summary"):
        assert bad not in text


# ------------------------------------------------------------------------- env construction
def test_real_env_has_every_key_the_dry_env_has_and_reads_nothing(tmp_path, monkeypatch):
    real, dry = hb("hwbm_real"), hb("hwbm_dry")
    import builtins

    def no_open(*a, **k):
        raise AssertionError("file opened while building the env")

    monkeypatch.setattr(builtins, "open", no_open)
    env = real.real_env(FakeCtx(tmp_path / "hwbm-store"), root=tmp_path / "absent")
    monkeypatch.undo()
    need = {k for k in dry.dry_env() if k not in ("rows", "n_oracle", "B", "B_val", "B_end",
                                                  "n_test", "suite")}
    assert need <= set(env)
    assert env["worlds"] == ("w*", "lo", "mid")
    assert all(len(v) == 3 for v in env["models"].values())
    assert "model_gates" in env


def test_dry_real_env_entry_point_returns_the_real_env(tmp_path):
    env = hb("hwbm_dry").real_env(FakeCtx(tmp_path / "s"))
    assert isinstance(env["real"], hb("hwbm_real").RealEnv)


def test_world_models_are_the_nine_registered_seeds(tmp_path):
    env = hb("hwbm_real").real_env(FakeCtx(tmp_path))
    seeds = sorted(s for v in env["models"].values() for s in v)
    cfgm = hb("hwbm_config")
    assert seeds == sorted(m.seed for m in cfgm.model_table())


# ------------------------------------------------------------------------- policy
def test_policy_gates_logit_kinds_by_stage():
    real = hb("hwbm_real")
    real.HwbmPolicy("E1").require("kc_r")
    real.HwbmPolicy("E2").require("intervention")
    for stage, kind in (("E1", "intervention"), ("E2", "kc_r"), ("O", "kc_r"), ("E2", "other")):
        with raises_gate("FAIL_TECHNICAL"):
            real.HwbmPolicy(stage).require(kind)


# ------------------------------------------------------------------------- checkpoints
def test_checkpoint_expectation_uses_hwsg_scope_world_key_and_parent_checksum():
    real, gc = hb("hwbm_real"), hb("hwsg_config")
    from topo_pilot.contracts import SeedTree

    d = gc.world("lo")
    j = d.masters[0]
    e = real.checkpoint_expectation("lo", j, {"checkpoint_ids": {"5000": "cid"},
                                              "checksums": {"5000": "abc"}})
    assert e["artifact_id"] == "cid" and e["payload_sha256"] == "abc" and e["step"] == 5000
    assert e["run_key"] == [gc.SCOPE, d.key, j]
    assert e["init_seed_key"] == f"init/{gc.SCOPE}/{d.key}/{j}"
    assert e["init_seed"] == SeedTree(j).seed("init", gc.SCOPE, d.key, j)


def _parent_world(tmp_path, tag="lo", bound=True):
    gc, hc = hb("hwsg_config"), hb("hwsc_config")
    d = gc.world(tag) if tag != "w*" else None
    wd = tmp_path / "hwsg-store" / "worlds" / d.key if d else tmp_path / "hwsc-store"
    entries = []
    for j in (d.masters if d else hc.MASTERS):
        rel = f"stages/TRAIN/{j}/TRAIN_RECORD.json"
        f = wd / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps({"status": "COMPLETE", "checkpoint_ids": {"5000": f"id{j}"},
                                 "checksums": {"5000": f"sha{j}"}}), "utf-8")
        sha = hashlib.sha256(f.read_bytes()).hexdigest() if bound else "0" * 64
        entries.append({"event": "STAGE_COMPLETE", "stage": f"TRAIN_{j}", "files": {rel: sha}})
    (wd / "STAGES.jsonl").write_text("".join(json.dumps(e) + "\n" for e in entries), "utf-8")
    return d or hc


def test_check_checkpoints_binds_train_records_then_meta(tmp_path, monkeypatch):
    k4b_config, k4b_driver = hb("k4b_config"), hb("k4b_driver")
    d = _parent_world(tmp_path)
    seen = []
    monkeypatch.setattr(k4b_driver, "checkpoint_meta", lambda root, cid: seen.append(cid) or {})
    monkeypatch.setattr(k4b_config, "check_checkpoint_meta",
                        lambda meta, exp: {"status": "PASS", "mismatches": []})
    ids = make(tmp_path).check_checkpoints("lo")
    assert ids == {j: f"id{j}" for j in d.masters} and seen == [f"id{j}" for j in d.masters]


def test_w_star_is_the_hwsc_store_with_its_own_scope_key_and_masters(tmp_path, monkeypatch):
    real, hc = hb("hwsc_config"), None
    k4b_config, k4b_driver, rl = hb("k4b_config"), hb("k4b_driver"), hb("hwbm_real")
    env, hc = make(tmp_path), real
    assert env.wdir("w*") == tmp_path / "hwsc-store"
    assert env.wdir("lo") == tmp_path / "hwsg-store" / "worlds" / hb("hwsg_config").world("lo").key
    assert env.masters("w*") == (620301, 620302, 620303)
    assert rl.scope_key("w*") == (hc.SCOPE, hc.KEY) and rl.scope_key("lo")[0] == hb("hwsg_config").SCOPE
    _parent_world(tmp_path, "w*")
    monkeypatch.setattr(k4b_driver, "checkpoint_meta", lambda root, cid: {})
    monkeypatch.setattr(k4b_config, "check_checkpoint_meta",
                        lambda meta, exp: {"status": "PASS", "mismatches": []})
    assert env.check_checkpoints("w*") == {j: f"id{j}" for j in (620301, 620302, 620303)}


def test_check_checkpoints_refuses_unbound_record_and_meta_mismatch(tmp_path, monkeypatch):
    k4b_config, k4b_driver = hb("k4b_config"), hb("k4b_driver")
    _parent_world(tmp_path, bound=False)
    monkeypatch.setattr(k4b_driver, "checkpoint_meta", lambda root, cid: {})
    with raises_gate("FAIL_TECHNICAL/IDENTITY"):
        make(tmp_path).check_checkpoints("lo")
    _parent_world(tmp_path, bound=True)
    monkeypatch.setattr(k4b_config, "check_checkpoint_meta",
                        lambda meta, exp: {"status": "FAIL", "mismatches": ["payload_sha256"]})
    with raises_gate("FAIL_TECHNICAL/IDENTITY"):
        make(tmp_path).check_checkpoints("lo")


# ------------------------------------------------------------------------- data, rows, logits
def _planted(env, monkeypatch):
    dry = hb("hwbm_dry")
    k = dry.kernel()
    raw = {"T": k["T"], "E_canon_shared": k["E"], "pi": k["pi"], "perm": {1: np.arange(6)}}
    hwsg_oracle = hb("hwsg_oracle")
    monkeypatch.setattr(hwsg_oracle, "build_process_g", lambda store, tag: raw)
    monkeypatch.setattr(hwsg_oracle, "store_for", lambda wd: None)
    monkeypatch.setattr(hb("hwsc_data"), "build_process_c", lambda store: raw)
    return raw


def test_proc_sample_and_ids_use_the_registered_role_stream(tmp_path, monkeypatch):
    env, reg = make(tmp_path), hb("hwbm_registry")
    _planted(env, monkeypatch)
    p = env.proc("lo")
    assert set(p) >= {"T", "E", "pi", "p", "raw"} and p["p"] == pytest.approx(5 / 6)
    assert env.proc("w*")["p"] == pytest.approx(0.2)  # w* builds through the hwsc builder
    canon = env.sample("lo", "cal", 64, 0)
    ids = env.ids("lo", "cal", 64, 0)
    with hb("hwbm_real").process_code_g():
        c2, i2 = reg.sample_role(p["T"], p["E"], p["pi"], "lo", "cal", 64, 0)
    assert np.array_equal(canon, c2) and np.array_equal(ids, i2) and np.all(np.diff(ids) > 0)
    assert env.sample("lo", "cal", 64, 0) is canon  # cached, one draw per (world, role, n)
    assert not np.array_equal(canon, env.sample("lo", "val", 64, 0))


def test_model_rows_uses_resid_post_3_and_the_production_chart_extension(tmp_path, monkeypatch):
    env = make(tmp_path)
    raw = _planted(env, monkeypatch)
    c2_model, k4b_charts, k4b_data = hb("c2_model"), hb("k4b_charts"), hb("k4b_data")
    canon = env.sample("lo", "cal", 16, 0)
    a = np.random.default_rng(0).normal(size=(16, 128))
    monkeypatch.setattr(k4b_data, "model_inputs", lambda c, perm: ("inputs", len(c)))
    monkeypatch.setattr(env, "_model", lambda tag, j: "model")
    monkeypatch.setattr(c2_model, "activations3", lambda m, x: {"resid_post_3": a,
                                                                "ln_final_out": a * 0})
    monkeypatch.setattr(env, "production_charts", lambda tag: {7: {"chart": "c", "gauge": "g"}})
    seen = {}

    class Ext:
        phase = np.linspace(0, 6, 16)
        supported = np.arange(16) % 2 == 0

    def ext(chart, gauge, q, cfg):
        seen.update(chart=chart, gauge=gauge, q=q)
        return Ext

    monkeypatch.setattr(k4b_charts, "extend", ext)
    monkeypatch.setattr(env, "chart_cfg", lambda: {})
    raw["perm"][7] = np.arange(6)
    r = env.model_rows("lo", 7, "cal", canon)
    assert r["a"] is a and np.array_equal(r["supported"], Ext.supported)
    assert seen == {"chart": "c", "gauge": "g", "q": a}
    assert env._inputs[("lo", 7, "cal")] == ("inputs", 16)


def test_logits_patch_at_resid_post_3_on_the_stage_role_rows(tmp_path, monkeypatch):
    c2_model = hb("c2_model")
    calls = []
    monkeypatch.setattr(c2_model, "patched_logits",
                        lambda m, x, site, rep, pol, kind: calls.append((x, site, kind, pol))
                        or np.zeros((len(rep), 36)))
    for stage, role in (("E2", "test"), ("E1", "val")):
        env = make(tmp_path, stage)
        monkeypatch.setattr(env, "_model", lambda tag, j: "m")
        env._inputs[("lo", 3, role)] = np.zeros((5, 33))
        out = env.logits("lo", 3, np.zeros((5, 128)))
        assert out.shape == (5, 36)
        with pytest.raises(ValueError):
            env.logits("lo", 3, np.zeros((4, 128)))
    assert calls[0][1:3] == ("resid_post_3", "intervention") and calls[0][3].stage == "E2"
    # the policy, not the caller, refuses an intervention outside E2
    monkeypatch.undo()
    with raises_gate("FAIL_TECHNICAL"):
        make(tmp_path, "E1").policy.require("intervention")


def test_head_carries_the_readout_basis_and_ln_epsilon(tmp_path, monkeypatch):
    env, c2_model = make(tmp_path), hb("c2_model")
    basis = {"WU": np.eye(3), "gamma": np.ones(3), "beta": np.zeros(3), "ln_eps": 1e-5}
    monkeypatch.setattr(c2_model, "readout_basis", lambda m: basis)
    monkeypatch.setattr(env, "_model", lambda tag, j: "m")
    h = env.head("lo", 2)
    assert h["eps"] == 1e-5 and h["basis"] is basis and h["WU"] is basis["WU"]


# ------------------------------------------------------------------------- gates and hooks
def _cf_setup(env, monkeypatch, status):
    k4b_charts = hb("k4b_charts")
    seen = {}

    def gate(models, prod, val_X, ids, out, cfg, **kw):
        seen.update(models=models, n=len(val_X[models[0]]), ids=len(ids), out=out)
        return {"status": status, "per_model": {models[0]: {"fidelity": 0.97, "resultant": 0.01}}}

    monkeypatch.setattr(k4b_charts, "c0_val_gate", gate)
    monkeypatch.setattr(env, "production_charts", lambda tag: {})
    monkeypatch.setattr(env, "_cf_dir", lambda tag: Path("cf"))
    monkeypatch.setattr(env, "chart_cfg", lambda: {})
    return seen


def test_chart_fidelity_runs_c0_val_gate_on_landmark_rows_one_model(tmp_path, monkeypatch):
    env, k4b_data = make(tmp_path), hb("k4b_data")
    seen = _cf_setup(env, monkeypatch, "PASS")
    n = k4b_data.PANEL + 10
    r = env.chart_fidelity("lo", 5, np.zeros((n, 128)), np.arange(n))
    assert r["fidelity"] == 0.97
    assert seen["models"] == [5] and seen["n"] == k4b_data.PANEL and seen["ids"] == k4b_data.PANEL


def test_chart_fidelity_failure_is_chart_unavailable(tmp_path, monkeypatch):
    env = make(tmp_path)
    _cf_setup(env, monkeypatch, "INCONCLUSIVE/CHART_UNAVAILABLE")
    with raises_gate("INCONCLUSIVE/CHART_UNAVAILABLE"):
        env.chart_fidelity("lo", 5, np.zeros((600, 128)), np.arange(600))


def _hook_env(tmp_path, monkeypatch, kc):
    env, known = make(tmp_path), hb("hwbm_known")
    monkeypatch.setattr(env, "chart_fidelity",
                        lambda *a: {"fidelity": 1.0, "resultant": 0.0})
    monkeypatch.setattr(env, "ids", lambda *a: np.arange(3))
    monkeypatch.setattr(env, "_model", lambda tag, j: "m")
    monkeypatch.setattr(known, "kc_r", lambda *a: kc)
    env._inputs[("lo", 4, "val")] = "val-inputs"
    car = type("C", (), {"cond_B1": 3.0, "sigma_ratio_B1": 0.5, "B1": np.eye(2)})()
    sets = {"val": {"md": {"a": np.zeros((3, 128))}}}
    return env, car, sets


def test_model_gates_logs_cf_cr_and_kc_r(tmp_path, monkeypatch):
    kc = {"KR1": {"pass": True, "value": 1e-12}, "KR2": {"pass": True, "value": 0.0}}
    env, car, sets = _hook_env(tmp_path, monkeypatch, kc)
    log = FakeLog()
    env.model_gates(log, "lo", 4, sets, car, {"basis": {}})
    assert [r[0] for r in log.rows] == ["CF", "CR", "KC-R"] and log.rows[2][1] == "PASS"


def test_model_gates_kc_r_failure_is_known_case_failure(tmp_path, monkeypatch):
    kc = {"KR1": {"pass": False, "value": 1e-3}, "KR2": {"pass": True, "value": 0.0}}
    env, car, sets = _hook_env(tmp_path, monkeypatch, kc)
    log = FakeLog()
    with raises_gate("FAIL_TECHNICAL/KNOWN_CASE"):
        env.model_gates(log, "lo", 4, sets, car, {"basis": {}})
    assert log.rows[-1][:3] == ("KC-R", "FAIL", "FAIL_TECHNICAL/KNOWN_CASE")


def test_stage_e1_calls_the_model_gates_hook_once_per_learned_model(tmp_path):
    dry, jobs = hb("hwbm_dry"), hb("hwbm_jobs")
    env, calls = dry.dry_env(1), []
    env["model_gates"] = lambda log, tag, k, sets, carrier, head: calls.append(
        (tag, k, sorted(sets), type(carrier).__name__, sorted(head)[:2]))
    store = tmp_path / "hwbm-store"
    assert not jobs.run_stage(dry._ctx("0278-t", "O", store, n=dry.N["test"]), env).get("failed")
    env["o_gates"] = lambda tag: dry._o_gates_from(store)
    jobs.run_stage(dry._ctx("0278-t", "E1", store, n=dry.N["test"]), env)
    assert [(c[0], c[1]) for c in calls] == [("w*", 0), ("w*", 1)]
    assert all(c[2] == ["cal", "val"] and c[3] == "Carrier" for c in calls)


# ------------------------------------------------------------------------- o gates, eps, registry
def test_o_gates_read_the_stage_o_record_with_integer_harmonic_keys(tmp_path):
    env = make(tmp_path)
    f = env.ctx.store / "stages" / "O" / "oracle_stats.json"
    f.parent.mkdir(parents=True)
    g = {"O-2": True, "O-3": False, "O-4": True, "O-5": {"2": True, "3": False}, "O-6": "x"}
    f.write_text(json.dumps({"lo": {"gates": g, "stats": {}}}), "utf-8")
    out = env.o_gates("lo")
    assert out["O-5"] == {2: True, 3: False} and out["O-3"] is False and out["O-6"] == "x"


def test_eps_for_needs_the_certified_table_and_never_invents_a_bound(tmp_path, monkeypatch):
    inf = hb("hwbm_inference")
    monkeypatch.setattr(inf, "NUM_CERT_PATH", tmp_path / "num_cert.json")
    with raises_gate("INCONCLUSIVE/NUMERICAL"):
        make(tmp_path).eps_for("G_R")
    (tmp_path / "num_cert.json").write_text(json.dumps({"eps": {"G_R": 1e-9}}), "utf-8")
    env = make(tmp_path)
    assert env.eps_for("G_R") == 1e-9
    with raises_gate("INCONCLUSIVE/NUMERICAL"):
        env.eps_for("not_a_statistic")


def test_registry_passes_root_scratch_all_hwsg_worlds_and_reg2_role_tables(tmp_path, monkeypatch):
    env, reg, gc = make(tmp_path), hb("hwbm_registry"), hb("hwsg_config")
    _planted(env, monkeypatch)
    got = []
    monkeypatch.setattr(reg, "build_registry", lambda *a, **k: got.append(a) or {"status": "PASS"})
    monkeypatch.setattr(hb("hwbm_config"), "ROWS", {"oracle_fit": 8, "oracle_feas": 8, "cal": 8,
                                                    "val": 4, "test_unit": 8})
    assert env.registry("K-REG1") == {"status": "PASS"}
    assert env.registry("K-REG2") == {"status": "PASS"}
    (v1, out1, root, scratch, worlds, extra1), (v2, _, _, _, _, extra2) = got
    assert (v1, root, scratch, worlds, extra1) == ("K-REG1", gc.ROOT, gc.SCRATCH, gc.TAGS, None)
    assert out1 == env.ctx.store / "registry"
    assert sorted(extra2) == sorted(f"{t}:{r}" for t in ("w*", "lo", "mid")
                                    for r in ("oracle_fit", "oracle_feas", "cal", "val"))
    canon, ids = extra2["lo:val"]
    assert canon.shape == (4, 32) and len(ids) == 4
