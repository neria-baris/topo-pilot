"""Author B: sealing and release ordering (contract sections 12, 19, 21)."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "hwbm"))

import hwbm_config  # noqa: E402,F401
import hwbm_inference as inf  # noqa: E402

from c1_records import C1GateFailure  # noqa: E402

PAYLOAD = {
    "protocol_sha256": "a" * 64,
    "means": {"E1": 0.031, "G_RC": 0.012},
    "signed_effects": {"A_rad": -0.4},
    "model_comparisons": {"m1_vs_m2": 0.002},
}


def test_write_sealed_creates_once_and_returns_sha(tmp_path):
    sha = inf.write_sealed_hwbm(tmp_path, PAYLOAD)
    f = tmp_path / "SEALED_VALIDATION.json"
    assert f.is_file()
    assert sha == hashlib.sha256(f.read_bytes()).hexdigest()
    assert len(sha) == 64 and sha == sha.lower()


def test_write_sealed_second_call_refused_and_file_unchanged(tmp_path):
    inf.write_sealed_hwbm(tmp_path, PAYLOAD)
    before = (tmp_path / "SEALED_VALIDATION.json").read_bytes()
    other = dict(PAYLOAD, means={"E1": 9.0})
    with pytest.raises(FileExistsError):
        inf.write_sealed_hwbm(tmp_path, other)
    assert (tmp_path / "SEALED_VALIDATION.json").read_bytes() == before


def test_write_sealed_format_sorted_keys_no_bom_lf(tmp_path):
    inf.write_sealed_hwbm(tmp_path, PAYLOAD)
    raw = (tmp_path / "SEALED_VALIDATION.json").read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf") and b"\r" not in raw
    obj = json.loads(raw.decode("utf-8"))
    assert obj["means"] == PAYLOAD["means"] and obj["signed_effects"] == PAYLOAD["signed_effects"]
    assert list(obj) == sorted(obj)
    assert obj["protocol_sha256"]


def test_write_sealed_does_not_mutate_payload(tmp_path):
    snap = json.dumps(PAYLOAD, sort_keys=True)
    inf.write_sealed_hwbm(tmp_path, PAYLOAD)
    assert json.dumps(PAYLOAD, sort_keys=True) == snap


def test_open_sealed_refused_before_endpoint(tmp_path):
    inf.write_sealed_hwbm(tmp_path, PAYLOAD)
    with pytest.raises(C1GateFailure) as e:
        inf.open_sealed(tmp_path, False)
    assert e.value.status == "INVALID"
    assert not (tmp_path / "SEALED_OPENED.json").exists()


def test_open_sealed_after_endpoint_creates_marker_once(tmp_path):
    sealed_sha = inf.write_sealed_hwbm(tmp_path, PAYLOAD)
    res = inf.open_sealed(tmp_path, True)
    assert set(res) >= {"sealed_sha256", "opened_sha256"}
    assert res["sealed_sha256"] == sealed_sha
    m = tmp_path / "SEALED_OPENED.json"
    assert m.is_file() and res["opened_sha256"] == hashlib.sha256(m.read_bytes()).hexdigest()
    with pytest.raises((FileExistsError, C1GateFailure)):
        inf.open_sealed(tmp_path, True)


def test_open_sealed_ordering_write_before_open(tmp_path):
    """Opening cannot precede the sealed write: nothing sealed means nothing to open."""
    with pytest.raises((C1GateFailure, FileNotFoundError)):
        inf.open_sealed(tmp_path, True)
    assert not (tmp_path / "SEALED_OPENED.json").exists()


def test_check_unsealed_refuses_sealed_keys_and_passes_clean_report():
    import k4b_stats

    clean = {"se_V": {"E1": 0.01}, "c_alpha_V": 3.0, "N_star": 8192, "rung": {"representation": 8192}}
    k4b_stats.check_unsealed(clean)
    for key in k4b_stats.SEALED_KEYS:
        with pytest.raises(C1GateFailure):
            k4b_stats.check_unsealed({"nested": [{key: 1.0}]})


def test_p1_record_unsealed_has_no_estimate():
    import k4b_stats

    rng = np.random.default_rng(0)
    boot = rng.normal(size=(500, 3))
    rep = inf.centred_val_report(boot, np.array([0.5, 0.6, 0.7]))
    assert set(rep) == {"se_V", "c_alpha_V", "zero_se"}
    flat = json.dumps(rep, default=lambda o: np.asarray(o).tolist())
    for est in ("0.5", "0.6", "0.7"):
        assert f":{est}" not in flat.replace(" ", "")
    k4b_stats.check_unsealed(rep)


def test_centred_report_invariant_to_estimate():
    """The report depends on the bootstrap dispersion only, so it cannot leak theta_hat."""
    rng = np.random.default_rng(1)
    boot = rng.normal(size=(400, 2))
    a = inf.centred_val_report(boot, np.array([0.0, 0.0]))
    b = inf.centred_val_report(boot + 5.0, np.array([5.0, 5.0]))
    assert np.allclose(np.asarray(a["se_V"]), np.asarray(b["se_V"]))
    assert float(a["c_alpha_V"]) == pytest.approx(float(b["c_alpha_V"]))


