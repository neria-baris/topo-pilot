"""Job 0309 F-1: the hwsg-store registry source on a planted store (no real data)."""

from __future__ import annotations  # noqa: I001

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb

W = "worlds/" + hb("hwsg_config").world(hb("hwsg_config").TAGS[0]).key


def _put(store, rel, **arrs):
    p = Path(store) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.suffix == ".pt":
        p.write_bytes(b"not read")
    else:
        np.savez(p, **arrs) if p.suffix == ".npz" else np.save(p, np.arange(3))
    return p


def _hist(n=3, off=0):
    canon = ((np.arange(n * 32).reshape(n, 32) + off) % 7).astype(np.uint8)
    return canon


def _store(tmp_path, monkeypatch):
    hs, hr = hb("hwbm_hwsg_source"), hb("hwsg_registry")
    st = tmp_path / "hwsg-store"
    calls = []

    def own(store, worlds):
        calls.append((Path(store), tuple(worlds)))
        return hr._close(hr._new())

    monkeypatch.setattr(hr, "source_own", own)
    c = _hist(3)
    _put(st, f"{W}/stages/S3/HIST_cal_b0.npz", canon32=c, seq_ids=np.arange(3))
    _put(st, f"{W}/stages/S7/HIST_test_b0.npz", canon32=_hist(2, 1), seq_ids=np.arange(5, 7))
    _put(st, "superseded/0239-a1/" + W + "/stages/S3/HIST_val_b0.npz", canon32=_hist(2, 3),
         seq_ids=np.arange(9, 11))
    _put(st, "registry/K-REG2_digests.npz", digests=np.array(["a" * 64, "b" * 64]),
         seq_ids=np.array([100, 101]))
    _put(st, "registry/K-REG1_digests.npz", digests=np.array(["c" * 64]))
    _put(st, "superseded/0256-a1/registry/K-REG2_digests.npz", digests=np.array(["d" * 64]),
         seq_ids=np.array([7]))
    for rel in (f"{W}/artifacts/Checkpoint/ab12/payload.npz", f"{W}/artifacts/Checkpoint/ab12/state.pt",
                f"{W}/artifacts/WorldSpec/ab12/payload.npz", f"{W}/stages/S4/ORACLE_cal.npz",
                f"{W}/stages/S4a/ACTS_cal_b0.npz", f"{W}/stages/S4a/CHART_620621.npz",
                f"{W}/stages/S4a/DECODER_620621.npz", f"{W}/stages/S4a/INIT_CHART_1.npz",
                f"{W}/stages/S8/RATIO_DRAWS.npz", "kc/artifacts/EmissionSpec/ab/payload.npz",
                "registry/runs/K-REG2/run_00000.npy",
                "superseded/0239-a1/registry/rehearsal/runs/REHEARSAL/run_00001.npy",
                "superseded/0239-a1/kc/artifacts/WorldSpec/ab/payload.npz"):
        _put(st, rel, x=np.arange(4))
    return hs, st, calls


def test_digests_covered_and_families_classified(tmp_path, monkeypatch):
    hs, st, calls = _store(tmp_path, monkeypatch)
    out = hs.source_hwsg_store(st)
    assert out["status"] == "PASS" and out["other"] == []
    gc = hb("hwsg_config")
    assert calls == [(st, tuple(gc.TAGS))]  # all three worlds' TRAIN sets
    sc = hb("scores")
    assert set(sc.history_digests(_hist(3))) <= out["digests"]  # S3 table
    assert set(sc.history_digests(_hist(2, 1))) <= out["digests"]  # S7 table
    assert set(sc.history_digests(_hist(2, 3))) <= out["digests"]  # superseded S3
    assert {"a" * 64, "b" * 64, "c" * 64, "d" * 64} <= out["digests"]
    assert {100, 101, 7, 5, 6, 9, 10} <= out["seq_ids"]  # HIST seq_ids too (G-6)
    assert len(out["non_history"]) == 13


def test_unassigned_array_fails_closed(tmp_path, monkeypatch):
    hs, st, _ = _store(tmp_path, monkeypatch)
    _put(st, f"{W}/stages/S5/mystery.npz", x=np.arange(3))
    _put(st, f"{W}/stages/S8/HIST_extra_b0.npz", canon32=_hist(2))  # HIST outside S3/S7
    out = hs.source_hwsg_store(st)
    assert out["status"] == "INCONCLUSIVE/REGISTRY_INCOMPLETE"
    assert {o["path"] for o in out["other"]} == {f"{W}/stages/S5/mystery.npz",
                                                  f"{W}/stages/S8/HIST_extra_b0.npz"}


def test_unreadable_or_missing_files_fail_closed(tmp_path, monkeypatch):
    hs, st, _ = _store(tmp_path, monkeypatch)
    (st / W / "stages/S3/HIST_cal_b0.npz").write_bytes(b"not an npz")
    (st / "registry/K-REG1_digests.npz").write_bytes(b"junk")
    out = hs.source_hwsg_store(st)
    bad = {o["path"] for o in out["other"]}
    assert out["status"] == "INCONCLUSIVE/REGISTRY_INCOMPLETE"
    assert bad == {f"{W}/stages/S3/HIST_cal_b0.npz", "registry/K-REG1_digests.npz"}
    (st / "registry/K-REG2_digests.npz").unlink()
    out = hs.source_hwsg_store(st)
    assert "registry/K-REG2_digests.npz" in {o["path"] for o in out["other"]}
    (st / "superseded/0256-a1/registry/K-REG2_digests.npz").write_bytes(b"x")
    assert hs.source_hwsg_store(st)["status"] == "INCONCLUSIVE/REGISTRY_INCOMPLETE"


def test_hwbm_sources_uses_the_new_source_and_certificate_helpers_hold(tmp_path, monkeypatch):
    reg, hs, hr = hb("hwbm_registry"), hb("hwbm_hwsg_source"), hb("hwsg_registry")
    seen = []
    monkeypatch.setattr(hs, "source_hwsg_store", lambda s: seen.append(Path(s)) or hr._new())
    monkeypatch.setattr(hr, "source_obligation", lambda s, *a: hr._new())
    monkeypatch.setattr(hr, "source_hwsc", lambda s, *a: hr._new())
    monkeypatch.setattr(hr, "source_scratch_g", lambda *a: hr._new())
    monkeypatch.setattr(reg, "source_archive", lambda a: hr._new())
    monkeypatch.setattr(hb("hwsc_registry"), "source_dry", lambda: hr._new())
    root = tmp_path / "root"
    root.mkdir()
    out = reg.hwbm_sources(root, tmp_path / "scratch", ())["dry"]()
    assert seen == [root / "hwsg-store"] and out["status"] == "PASS"
    # hwsg-store has no obligation file and is not among the stores _obligations reads, so the
    # certificate (inventory + readers + sources digests) does not depend on one
    (root / "hwsg-store").mkdir()
    assert hr._obligations(root) == {}


def test_kg4_arrays_and_foreign_world_observation_sets_fail_closed(tmp_path, monkeypatch):
    hs, st, _ = _store(tmp_path, monkeypatch)
    _put(st, "kg4/sequential/x.npz", x=np.arange(3))
    _put(st, "worlds/W-foreign/artifacts/ObservationSet/ab/payload.npz", x=np.arange(3))
    out = hs.source_hwsg_store(st)
    assert {o["path"] for o in out["other"]} == {
        "kg4/sequential/x.npz", "worlds/W-foreign/artifacts/ObservationSet/ab/payload.npz"}


def test_a_hist_file_without_seq_ids_goes_to_other(tmp_path, monkeypatch):
    hs, st, _ = _store(tmp_path, monkeypatch)
    _put(st, f"{W}/stages/S3/HIST_lgate_b0.npz", canon32=_hist(2, 5))
    out = hs.source_hwsg_store(st)
    assert [o["path"] for o in out["other"]] == [f"{W}/stages/S3/HIST_lgate_b0.npz"]
