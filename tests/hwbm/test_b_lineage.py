"""Author B: seeds, lineage, registry adapter, defaults audit (sections 0, 3, 15, 21)."""

from __future__ import annotations

import importlib
import inspect
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "hwbm"))

import hwbm_config as cfg  # noqa: E402
import hwbm_registry as reg  # noqa: E402

MODULES = (
    "hwbm_config hwbm_oracle hwbm_carrier hwbm_probes hwbm_placebo hwbm_ln hwbm_intervention "
    "hwbm_support hwbm_estimands hwbm_inference hwbm_decide hwbm_known hwbm_registry "
    "hwbm_meter hwbm_jobs hwbm_dry"
).split()
SEEDISH = {"seed", "rng", "master", "generator", "path", "out", "out_dir", "root", "scratch", "store"}


def public_functions():
    for name in MODULES:
        mod = importlib.import_module(name)
        for fname, fn in inspect.getmembers(mod, inspect.isfunction):
            if fn.__module__ == name and not fname.startswith("_"):
                yield name, fname, fn


# ---------------- seeds ----------------
def test_masters_registered_values():
    assert cfg.MASTERS["placebo"] == 621103
    assert cfg.MASTERS["endpoint"] == 621105
    assert cfg.MASTERS["hist"] == 621101 and cfg.MASTERS["dry"] == 621191
    assert len(set(cfg.MASTERS.values())) == len(cfg.MASTERS)


def test_seed_for_lookup_and_no_default():
    assert cfg.seed_for("placebo") == 621103 and cfg.seed_for("endpoint") == 621105
    with pytest.raises(ValueError):
        cfg.seed_for("nonexistent-role")
    assert inspect.signature(cfg.seed_for).parameters["role"].default is inspect.Parameter.empty


def test_hwsus_namespace_is_forbidden_and_disjoint():
    assert cfg.hwsus_forbidden("640205") is True
    assert cfg.hwsus_forbidden("649950") is True
    assert cfg.hwsus_forbidden("RES-HWSUS-X") is True
    assert cfg.hwsus_forbidden("hwsus-store") is True
    assert cfg.hwsus_forbidden("621101") is False
    assert not any(cfg.hwsus_forbidden(str(v)) for v in cfg.MASTERS.values())


def test_reservations_and_scopes():
    assert cfg.RESERVATIONS == ("RES-HWBM-ORACLE", "RES-HWBM-MODEL")
    assert cfg.SCOPE == "hwbm-v1" and cfg.DRY_SCOPE == "hwbm-dry-v1"


def test_world_key_and_out_of_scope_worlds():
    assert cfg.world_key("w*") == "W12-q1-s1.75-p0.2"
    for tag in ("lo", "mid"):
        assert isinstance(cfg.world_key(tag), str)
    for tag in ("hi", "w0"):
        with pytest.raises(ValueError):
            cfg.world_key(tag)


def test_model_table_nine_models():
    t = cfg.model_table()
    assert len(t) == 9
    tags = [m.world_tag for m in t]
    assert {x: tags.count(x) for x in set(tags)} == {"w*": 3, "lo": 3, "mid": 3}
    seeds = sorted(m.seed for m in t)
    assert seeds == [620301, 620302, 620303, 620611, 620612, 620613, 620621, 620622, 620623]
    assert all(m.step == 5000 for m in t)


def test_fail_validates_status_vocabulary():
    from c1_records import C1GateFailure

    with pytest.raises(C1GateFailure) as e:
        cfg.fail("FAIL_TECHNICAL/NUMERICAL", "boom")
    assert e.value.status == "FAIL_TECHNICAL/NUMERICAL" and e.value.reason == "boom"
    with pytest.raises(ValueError):
        cfg.fail("MADE_UP/STATUS", "x")


def test_endpoint_and_placebo_streams_are_distinct_and_reproducible():
    from topo_pilot.contracts.ids import SeedTree

    a = SeedTree(cfg.seed_for("endpoint")).generator("boot", cfg.SCOPE, "w").integers(0, 10**9, 4)
    b = SeedTree(cfg.seed_for("endpoint")).generator("boot", cfg.SCOPE, "w").integers(0, 10**9, 4)
    c = SeedTree(cfg.seed_for("placebo")).generator("boot", cfg.SCOPE, "w").integers(0, 10**9, 4)
    assert np.array_equal(a, b) and not np.array_equal(a, c)


# ---------------- defaults audit (both authors assert it) ----------------
def test_no_default_seed_rng_path_or_mutable_default():
    bad = []
    for mod, fname, fn in public_functions():
        for pname, p in inspect.signature(fn).parameters.items():
            if p.default is inspect.Parameter.empty:
                continue
            if pname in SEEDISH:
                bad.append(f"{mod}.{fname}({pname}) has a default")
            if isinstance(p.default, (list, dict, set, np.ndarray)):
                bad.append(f"{mod}.{fname}({pname}) mutable default")
    assert not bad, bad


def test_no_module_global_generators_or_seed_constants_in_signatures():
    for name in MODULES:
        mod = importlib.import_module(name)
        for k, v in vars(mod).items():
            assert not isinstance(v, np.random.Generator), f"{name}.{k}"


# ---------------- registry adapter ----------------
def test_own_draw_paths():
    p = "X:/Downloads/projects/topo-pilot/hwbm-store/worlds/lo/stages/{}/HIST_cal_0.npz"
    assert reg.own_draw(p.format("S3")) is True and reg.own_draw(p.format("S7")) is True
    assert reg.own_draw(p.format("S3").replace("hwbm-store", "hwsg-store")) is False
    assert reg.own_draw(p.format("S3").replace(".npz", ".json")) is False
    assert reg.own_draw(p.format("S4")) is False
    assert reg.own_draw(Path(p.format("S3"))) is True


def test_certificate_inv_drops_only_own_draws():
    own = "X:/r/hwbm-store/worlds/lo/stages/S3/HIST_cal_0.npz"
    other = "X:/r/hwbm-store/worlds/lo/stages/S4/HIST_other.npz"
    inv = {
        "hwbm-store": {"history_files": [own, other], "history_shapes": {own: [1, 2], other: [3, 4]}},
        "hwsg-store": {"history_files": [own], "history_shapes": {own: [1, 2]}},
    }
    out = reg.certificate_inv(inv)
    assert out["hwbm-store"]["history_files"] == [other]
    assert out["hwbm-store"]["history_shapes"] == {other: [3, 4]}
    assert out["hwsg-store"] == inv["hwsg-store"]
    assert inv["hwbm-store"]["history_files"] == [own, other]  # input not mutated


def test_inventory_table_fails_closed_on_unknown_store(tmp_path):
    from c1_records import C1GateFailure

    (tmp_path / "mystery-store").mkdir()
    with pytest.raises(C1GateFailure) as e:
        reg.inventory_table(tmp_path)
    assert e.value.status == "INCONCLUSIVE/REGISTRY_INCOMPLETE"


def test_inventory_table_refuses_present_hwsus_paths(tmp_path):
    from c1_records import C1GateFailure

    (tmp_path / "hwsus-store").mkdir()
    with pytest.raises(C1GateFailure) as e:
        reg.inventory_table(tmp_path)
    assert e.value.status == "INCONCLUSIVE/REGISTRY_INCOMPLETE"


def test_hwbm_sources_unresolved_store_is_registry_incomplete(tmp_path):
    from c1_records import C1GateFailure

    root, scratch = tmp_path / "root", tmp_path / "scratch"
    root.mkdir()
    scratch.mkdir()
    try:
        out = reg.hwbm_sources(root, scratch, ("w*", "lo", "mid"))
    except C1GateFailure as e:
        assert e.status == "INCONCLUSIVE/REGISTRY_INCOMPLETE"
        return
    # alternatively a mapping whose sources report the incomplete status when called
    assert isinstance(out, dict) and out
    statuses = []
    for fn in out.values():
        try:
            r = fn() if callable(fn) else fn
            statuses.append(r.get("status") if isinstance(r, dict) else None)
        except (C1GateFailure, TypeError) as e:
            statuses.append(getattr(e, "status", "ERR"))
    assert any(s not in (None, "PASS") for s in statuses), "empty root must not pass silently"


def test_build_registry_version_vocabulary(tmp_path):
    with pytest.raises(ValueError):
        reg.build_registry("NOT-A-VERSION", tmp_path / "o", tmp_path, tmp_path, ("w*",))


def test_registry_never_touches_hwsg_store_by_default():
    for _, fname, fn in inspect.getmembers(reg, inspect.isfunction):
        if fn.__module__ != "hwbm_registry":
            continue
        for pname, p in inspect.signature(fn).parameters.items():
            if pname in ("root", "scratch", "store", "out_dir"):
                assert p.default is inspect.Parameter.empty, f"{fname}({pname})"


def test_namespace_search_whole_tokens(tmp_path):
    (tmp_path / "tools").mkdir()
    (tmp_path / "src").mkdir()
    (tmp_path / "tests").mkdir()
    (tmp_path / "tools" / "a.py").write_text("x = 1\n# seed 621101 here\n", encoding="utf-8")
    (tmp_path / "tools" / "b.py").write_text("y = 1621101\nz = 6211019\n", encoding="utf-8")
    hits = reg.namespace_search(tmp_path, ["621101"], [])
    assert len(hits) == 1
    h = hits[0]
    assert h["token"] == "621101" and h["line"] == 2 and Path(str(h["path"])).name == "a.py"


def test_namespace_search_never_opens_excluded(tmp_path):
    (tmp_path / "tools").mkdir()
    ex = tmp_path / "tools" / "excluded"
    ex.mkdir()
    (ex / "bad.py").write_bytes(b"\xff\xfe\x00 621101 \xff")  # undecodable: opening would raise or hit
    (tmp_path / "tools" / "ok.py").write_text("pass\n", encoding="utf-8")
    assert reg.namespace_search(tmp_path, ["621101"], [str(ex)]) == []


def test_namespace_search_scope_is_tools_src_tests(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "n.md").write_text("640205\n", encoding="utf-8")
    assert reg.namespace_search(tmp_path, ["640205"], []) == []


def make_table(ids, seed):
    r = np.random.default_rng(seed)
    return (r.integers(0, 6, size=(len(ids), 32)).astype(np.uint8), np.asarray(ids, dtype=np.int64))


def flat_status(res):
    return res.get("status") if isinstance(res, dict) else None


def test_separation_collision_is_lineage_failure():
    from c1_records import C1GateFailure

    emptyreg = {"digests": [], "seq_ids": []}
    tables = {"lo": {"cal": make_table([1, 2, 3], 1), "val": make_table([3, 4, 5], 2)}}
    try:
        res = reg.separation(emptyreg, tables)
    except C1GateFailure as e:
        assert "LINEAGE" in e.status
        return
    assert "LINEAGE" in str(flat_status(res)) or _has_nonzero_collision(res)


def _has_nonzero_collision(res):
    if isinstance(res, dict):
        return any(
            (isinstance(v, int) and v > 0 and "coll" in k) or _has_nonzero_collision(v)
            for k, v in res.items()
        )
    return False


def test_separation_disjoint_not_lineage():
    from c1_records import C1GateFailure

    emptyreg = {"digests": [], "seq_ids": []}
    tables = {"lo": {"cal": make_table([1, 2, 3], 1), "val": make_table([4, 5, 6], 2)}}
    try:
        res = reg.separation(emptyreg, tables)
    except C1GateFailure as e:
        assert "LINEAGE" not in e.status
        return
    assert "LINEAGE" not in str(flat_status(res)) and not _has_nonzero_collision(res)


def test_separation_no_redraw_on_collision():
    """A collision is reported, never repaired: tables passed in are unchanged."""
    from c1_records import C1GateFailure

    t1, t2 = make_table([1, 2, 3], 1), make_table([3, 4, 5], 2)
    snap = (t1[0].copy(), t1[1].copy(), t2[0].copy(), t2[1].copy())
    try:
        reg.separation({"digests": [], "seq_ids": []}, {"lo": {"cal": t1, "val": t2}})
    except C1GateFailure:
        pass
    assert np.array_equal(t1[0], snap[0]) and np.array_equal(t1[1], snap[1])
    assert np.array_equal(t2[0], snap[2]) and np.array_equal(t2[1], snap[3])
