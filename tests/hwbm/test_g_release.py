"""Job 0281 tests: release schema hwbm-release-v1, registry loading from release paths, stage
records that carry the built registry paths, and the Decimal reference rows. Stubbed or
synthetic only: no payload.npz or state.pt is opened, loaded or hashed."""

from __future__ import annotations  # noqa: I001

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate
from test_e_gates import _g0_release


def _release(tmp_path, **kw):
    return {**_g0_release(tmp_path), **kw}


# ------------------------------------------------------------------------- schema validator
def test_validator_accepts_a_complete_release_for_each_stage(tmp_path):
    rl, rel = hb("hwbm_release"), _release(tmp_path)
    for stage in ("E1", "E2", "REL"):
        assert rl.validate(rel, stage, "") is rel
    no_b = {k: v for k, v in rel.items() if not k.startswith("kreg2")}
    assert rl.validate(no_b, "E1")
    for stage in ("E2", "REL"):
        with raises_gate("INCONCLUSIVE/AUTHORITY"):
            rl.validate(no_b, stage)


@pytest.mark.parametrize("key", ["schema", "addenda", "freeze_path", "freeze_sha256",
                                 "protocol_sha256", "kreg1_path", "kreg1_sha256",
                                 "kreg1_certificate", "worker_session", "attempt_suffix"])
def test_validator_refuses_each_missing_key(tmp_path, key):
    rel = _release(tmp_path)
    del rel[key]
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        hb("hwbm_release").validate(rel, "E1")


def test_validator_refuses_bad_schema_addenda_paths_and_suffix(tmp_path):
    rl, rel = hb("hwbm_release"), _release(tmp_path)
    bad = [dict(rel, schema="hwbm-release-v0"), dict(rel, kreg1_path="/abs/K-REG1.json"),
           dict(rel, kreg1_path="../x/K-REG1.json"), dict(rel, kreg1_path="C:/x/K-REG1.json"),
           dict(rel, addenda={k: v for k, v in rel["addenda"].items() if k != "44"}),
           dict(rel, addenda=dict(rel["addenda"], **{"25": {"path": "p"}}))]
    for r in bad:
        with raises_gate("INCONCLUSIVE/AUTHORITY"):
            rl.validate(r, "E1")
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        rl.validate(rel, "E1", "GATES")  # running attempt suffix differs from the release


def test_g0_runs_the_validator_first(tmp_path):
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        hb("hwbm_gates").g0({"addenda": {}}, [], [])


# ------------------------------------------------------------------------- registry from release
def _write_registry(store, name, version, digests, seqs, cert="cert"):
    d = store / name
    d.mkdir(parents=True)
    npz = d / f"{version}_digests.npz"
    np.savez(npz, digests=np.array(digests, dtype="<U64"), seq_ids=np.array(seqs, dtype=np.int64))
    man = {"version": version, "status": "PASS", "certificate": cert,
           "digest_file_sha256": hashlib.sha256(npz.read_bytes()).hexdigest()}
    f = d / f"{version}.json"
    f.write_text(json.dumps(man), "utf-8")
    return f"{name}/{version}.json", hashlib.sha256(f.read_bytes()).hexdigest()


def test_registry_loads_exactly_the_release_path_whatever_the_directory_name(tmp_path):
    rl = hb("hwbm_release")
    path, sha = _write_registry(tmp_path, "registryGATES", "K-REG1", ["a" * 64, "b" * 64], [5, 6])
    rel = _release(tmp_path, kreg1_path=path, kreg1_sha256=sha, kreg1_certificate="cert")
    reg = rl.load_registry(tmp_path, rel, "kreg1")
    assert reg.contains(np.array(["a" * 64, "c" * 64], dtype="<U64")).tolist() == [True, False]
    assert reg.seq_ids == {5, 6}
    for bad in (dict(rel, kreg1_sha256="0" * 64), dict(rel, kreg1_certificate="other"),
                dict(rel, kreg1_path="registry/K-REG1.json")):  # nothing reconstructed
        with raises_gate("INCONCLUSIVE/AUTHORITY"):
            rl.load_registry(tmp_path, bad, "kreg1")
    p2, s2 = _write_registry(tmp_path, "registryB", "K-REG2", ["d" * 64], [9])
    rel2 = dict(rel, kreg2_path=p2, kreg2_sha256=s2)
    assert rl.load_registry(tmp_path, rel2, "kreg2").seq_ids == {9}
    d = tmp_path / "registryGATES" / "K-REG1_digests.npz"
    d.write_bytes(d.read_bytes() + b"x")  # digest file no longer re-hashes
    with raises_gate("INCONCLUSIVE/REGISTRY_INCOMPLETE"):
        rl.load_registry(tmp_path, rel, "kreg1")


def test_real_env_records_the_built_registry_path_and_hash(tmp_path, monkeypatch):
    real, reg = hb("hwbm_real"), hb("hwbm_registry")
    ctx = type("C", (), {"store": tmp_path / "hwbm-store", "stage": "ID_REG1",
                         "attempt_suffix": "GATES"})()
    env = real.RealEnv(ctx, root=tmp_path)

    def build(version, out, *a):
        out.mkdir(parents=True)
        (out / f"{version}.json").write_text("{}", "utf-8")
        return {"status": "PASS"}

    monkeypatch.setattr(reg, "build_registry", build)
    with raises_gate("INCONCLUSIVE/REGISTRY_INCOMPLETE"):
        env.registry_ref("K-REG1")
    env.registry("K-REG1")
    ref = env.registry_ref("K-REG1")
    assert ref["path"] == "registryGATES/K-REG1.json" and ref["version"] == "K-REG1"
    assert ref["sha256"] == hashlib.sha256(b"{}").hexdigest()


def test_stage_record_carries_the_registry_reference(tmp_path):
    dry, jobs = hb("hwbm_dry"), hb("hwbm_jobs")
    env = dry.dry_env(1)
    env["registry_ref"] = lambda v: {"version": v, "path": f"registry/{v}.json", "sha256": "ab"}
    rec = jobs.run_stage(dry._ctx("0281-t", "ID_REG1", tmp_path / "s"), env)
    assert rec["registry"] == {"version": "K-REG1", "path": "registry/K-REG1.json", "sha256": "ab"}
    kc = jobs.run_stage(dry._ctx("0281-t", "KC", tmp_path / "s2"), dry.dry_env(1))
    assert kc["registry"] is None


# ------------------------------------------------------------------------- Decimal reference rows
def test_decimal_reference_rows_agree_with_the_float_oracle_within_2e_12():
    gt, k = hb("hwbm_gates"), hb("hwbm_dry").kernel()
    canon = np.random.default_rng(5).integers(0, 36, size=(6, 32)).astype(np.uint8)
    q = hb("hwbm_oracle").oracle_rows(k["T"], k["E"], k["pi"], canon)["q"]
    ref = gt.decimal_reference_q(k["T"], k["E"], k["pi"], canon, 3)
    assert ref.shape == (3, 36)
    assert np.max(np.abs(q[:3] - ref) / np.maximum(np.abs(ref), 1e-300)) < 2e-12
    out = gt.orc_gate({"cal": (q, ref)}, gt.maps_sha256())["cal"]
    assert out["ref_rows"] == 3 and out["ref_rel_err"] < 2e-12
    bent = ref.copy()
    bent[1, 4] *= 1 + 5e-12  # 5e-12 relative: above the registered tolerance
    with raises_gate("FAIL_TECHNICAL/ORACLE"):
        gt.orc_gate({"cal": (q, bent)}, gt.maps_sha256())


def test_decimal_reference_is_the_eighty_digit_c1_reference():
    import inspect

    src = inspect.getsource(hb("c1_oracle").decimal_reference)
    assert "trapping_context(80)" in src  # 80 >= 40 digits, trapping
    assert "Decimal(float(x))" in inspect.getsource(hb("c1_oracle")._decimal_TE)
