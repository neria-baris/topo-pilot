"""Job 0309 F-3: the K-REG2 role tables reach the real hwsc_registry_build `extra` loop."""

from __future__ import annotations  # noqa: I001

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb
from test_d_real_env import _planted, make


def _ok(**kw):
    return dict({"status": "PASS", "digests": set(), "seq_ids": set(), "files": [], "other": [],
                 "non_history": [], "non_c2_format": [], "present": True, "known_gaps": []}, **kw)


def test_real_build_extra_loop_accepts_what_realenv_registry_passes(tmp_path, monkeypatch):
    env, reg, build = make(tmp_path), hb("hwbm_registry"), hb("hwsc_registry_build")
    _planted(env, monkeypatch)
    monkeypatch.setattr(hb("hwbm_config"), "ROWS", {"oracle_fit": 8, "oracle_feas": 8, "cal": 8,
                                                    "val": 4, "test_unit": 8})
    got = []
    monkeypatch.setattr(reg, "build_registry", lambda *a, **k: got.append(a[5]) or {"status": "PASS"})
    env.registry("K-REG2")
    extra = got[0]
    nd = {t: (lambda: _ok()) for t in ("c2", "c2sup", "c2scratch", "hws", "x6zc", "c2nd", "hwsb",
                                       "dry", "own")}
    src = {"token_sources": lambda: {"problems": [], "lineage": [], "a": None, "b": [], "c": [],
                                     "k": None, "d": [], "e": {"sources": [], "predicates": {},
                                                               "sealed_ranges": {}, "ranges": {}}},
           "x6_source": lambda: {"status": "PASS", "digest_sha256": "0" * 64},
           "scratch": lambda ok: _ok(),
           "inventory": lambda readers: {"inv": {}, "classes": {}, "violations": [],
                                         "status": "PASS", "unlisted": []},
           "coverage": lambda s, q: {"ok": True, "missing": []}, **nd}
    monkeypatch.setattr(hb("c2_registry"), "_x6_manifest", lambda x6, out: {"digest_sha256": "0" * 64})
    monkeypatch.setattr(hb("c2_registry"), "_ok_readers", lambda s, ok: {})
    monkeypatch.setattr(hb("k4b_registry"), "source_f", lambda *a: [])
    monkeypatch.setattr(hb("k4b_registry"), "revalidate_coverage", lambda *a, **k: {"ok": True})
    monkeypatch.setattr(hb("k4b_registry"), "validate_handoff_json", lambda p: {})
    monkeypatch.setattr(hb("k4b_registry"), "summary", lambda k: {})
    monkeypatch.setattr(hb("c1_data"), "build_registry",
                        lambda t: {"missing": [], "digests": set(), "entries": []})
    man = build.build("K-REG2", tmp_path / "out", root=tmp_path, scratch=tmp_path,
                      handoff={"store_inventory": {}}, own_expected={}, extra=extra, sources=src)
    want = set()
    for tab in extra.values():
        want |= set(np.asarray(tab["digest"]).astype(str).tolist())
    assert man["n_digests"] == len(want) > 0
