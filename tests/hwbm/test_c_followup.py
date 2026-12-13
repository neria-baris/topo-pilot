"""Job 0274 follow-up tests: CFID (ruling OQ-3), the seam functionals against the verified seam map
(ruling OQ-1), eta non-convergence mapped by its caller (ruling OQ-6) and the G0 stale-lock
attestation. All registered constants come from hwbm_config."""

from __future__ import annotations  # noqa: I001

import hashlib
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate


# ------------------------------------------------------------------ CFID (OQ-3, threshold 0.80)
def _chart(phi, ang, noise=0.0, seed=0):
    ang = ang + noise * np.random.default_rng(seed).normal(size=len(phi))
    return np.column_stack((2.0 * np.cos(ang), 2.0 * np.sin(ang)))


def _phi(n=2000, seed=1):
    return np.random.default_rng(seed).uniform(0, 2 * np.pi, n)


def test_cfid_threshold_is_the_registered_080():
    assert hb("hwbm_config").CFID_MIN == 0.80


@pytest.mark.parametrize("sign,offset", [(1, 0.0), (1, 0.9), (-1, 0.0), (-1, -2.2)])
def test_cfid_gauge_recovers_rotation_and_reflection(sign, offset):
    car, cfg = hb("hwbm_carrier"), hb("hwbm_config")
    phi = _phi()
    sup = np.ones(len(phi), bool)
    # chart angle psi with sign*psi + offset = phi  =>  psi = sign * (phi - offset)
    c = _chart(phi, sign * (phi - offset))
    g = car.fit_gauge(c, phi, sup)
    assert g["sign"] == sign
    assert car.chart_agreement(c, phi, sup, g) == pytest.approx(1.0, abs=1e-9)
    assert car.chart_agreement(c, phi, sup, g) >= cfg.CFID_MIN
    # the reflection is genuinely needed: the wrong sign agrees far less
    wrong = {"sign": -sign, "offset": g["offset"]}
    assert car.chart_agreement(c, phi, sup, wrong) < cfg.CFID_MIN


def test_cfid_gauge_fitted_on_cal_applied_to_val():
    car, cfg = hb("hwbm_carrier"), hb("hwbm_config")
    phi_cal, phi_val = _phi(2000, 2), _phi(1500, 3)
    ones = lambda n: np.ones(n, bool)  # noqa: E731
    g = car.fit_gauge(_chart(phi_cal, -(phi_cal - 0.4), 0.3, 4), phi_cal, ones(2000))
    val = _chart(phi_val, -(phi_val - 0.4), 0.3, 5)
    a = car.chart_agreement(val, phi_val, ones(1500), g)
    assert a == pytest.approx(np.exp(-0.3**2 / 2), abs=0.03)  # E cos(noise) for N(0, 0.3^2)
    assert a >= cfg.CFID_MIN


def test_cfid_fails_below_threshold_and_for_unrelated_chart():
    car, cfg = hb("hwbm_carrier"), hb("hwbm_config")
    phi = _phi(3000, 6)
    sup = np.ones(3000, bool)
    # noise sd 1.2: A is about exp(-0.72) = 0.49 even with the best gauge
    c = _chart(phi, phi, 1.2, 7)
    a = car.chart_agreement(c, phi, sup, car.fit_gauge(c, phi, sup))
    assert 0.40 < a < cfg.CFID_MIN
    # an angle unrelated to phi: no gauge helps
    c = _chart(phi, np.random.default_rng(8).uniform(0, 2 * np.pi, 3000))
    assert car.chart_agreement(c, phi, sup, car.fit_gauge(c, phi, sup)) < 0.2


def test_cfid_uses_supported_rows_only_and_does_not_mutate():
    car = hb("hwbm_carrier")
    phi = _phi(1000, 9)
    c = _chart(phi, phi)
    sup = np.arange(1000) % 2 == 0
    c_bad = c.copy()
    c_bad[~sup] = c_bad[~sup][:, ::-1] * -1  # garbage on unsupported rows
    snap = c_bad.copy()
    g = car.fit_gauge(c_bad, phi, sup)
    assert car.chart_agreement(c_bad, phi, sup, g) == pytest.approx(1.0, abs=1e-9)
    assert np.array_equal(c_bad, snap)


# --------------------------------------------------- seam map (OQ-1: label j // 6, hidden x=11<->0)
def test_seam_map_label_and_hidden_cell_relation():
    # the observed symbol j has circular label j // 6; a hidden cell x covers the centre labels
    # x // 2, so the hidden seam 11 <-> 0 is the observed label seam 5 <-> 0
    assert [j // 6 for j in (0, 5, 6, 35)] == [0, 0, 1, 5]
    assert 11 // 2 == 5 and 0 // 2 == 0


def _canon_from_labels(labels):
    return np.asarray([[6 * int(l) + 2 for l in row] for row in labels], dtype=np.uint8)


def test_tier1_group7_seam_recency_matches_brute_force():
    o = hb("hwbm_oracle")
    mid = [2, 3] * 16  # label change 2<->3: not the seam
    up = list(mid[:20]) + [5, 0] + [1] * 10  # 5 -> 0 at positions 20, 21 (crossing at 21)
    down = [0, 5] + [3] * 30  # 0 -> 5 at position 1
    last = [1] * 30 + [5, 0]  # crossing at the final position: recency 0
    jump = [1] * 10 + [5, 1] + [1] * 20  # 5 -> 1 is not a seam crossing
    rows = [mid, up, down, last, jump]
    got = o.tier1_phase_free(_canon_from_labels(rows))[7][:, 0]
    exp = []
    for r in rows:
        cross = [t for t in range(1, 32) if {r[t - 1], r[t]} == {0, 5}]
        exp.append(31 - cross[-1] if cross else 32)
    assert got.tolist() == exp == [32, 10, 30, 0, 32]


def _shift_kernel(dx, dy=0):
    T = np.zeros((144, 144))
    for x in range(12):
        for y in range(12):
            T[x * 12 + y, ((x + dx) % 12) * 12 + (y + dy) % 12] = 1.0
    return T


@pytest.mark.parametrize("dx,x0,crossings,age", [
    (1, 8, 3, 3),    # 11 -> 0 at t = 4, 16, 28; last crossing 3 steps before the end
    (1, 0, 2, 7),    # t = 12, 24
    (1, 2, 2, 9),    # x passes 5 -> 6 (labels 2 -> 3) but only 11 -> 0 counts: t = 10, 22
    (-1, 3, 3, 3),   # 0 -> 11 counts as well: t = 4, 16, 28
])
def test_tier2_seam_crossings_brute_force_on_deterministic_cylinder(dx, x0, crossings, age):
    o = hb("hwbm_oracle")
    T = _shift_kernel(dx)
    E = np.full((144, 36), 1 / 36)  # uninformative emissions: the belief is the prior propagated
    pi = np.zeros(144)
    pi[x0 * 12 + 4] = 1.0
    out = o.tier2_functionals(T, E, pi, np.zeros((1, 32), dtype=np.uint8))
    # brute force along the single hidden path
    x, n, since = x0, 0, 0
    for _ in range(31):
        nx = (x + dx) % 12
        if abs(nx - x) == 11:
            n, since = n + 1, 0
        else:
            since += 1
        x = nx
    assert n == crossings
    assert out["expected_seam_crossings"][0] == pytest.approx(crossings, abs=1e-9)
    assert out["time_since_crossing"][0] == pytest.approx(since, abs=1e-9)
    assert since == age


def test_tier2_axial_moves_never_cross_the_seam():
    o = hb("hwbm_oracle")
    T = _shift_kernel(0, 1)  # axial drift only
    pi = np.zeros(144)
    pi[5 * 12 + 0] = 1.0
    out = o.tier2_functionals(T, np.full((144, 36), 1 / 36), pi, np.zeros((1, 32), dtype=np.uint8))
    assert out["expected_seam_crossings"][0] == 0.0


# ---------------------------------- eta non-convergence is FAIL_TECHNICAL/NUMERICAL (OQ-6)
def _rowset_inputs(n=40, seed=3):
    car, orc = hb("hwbm_carrier"), hb("hwbm_oracle")
    rng = np.random.default_rng(seed)
    phi = rng.uniform(0, 2 * np.pi, n)
    E = np.linalg.qr(rng.normal(size=(16, 6)))[0]
    a = (np.cos(phi)[:, None] * E[:, 0] + np.sin(phi)[:, None] * E[:, 1]
         + 0.3 * (np.cos(2 * phi)[:, None] * E[:, 2] + np.sin(2 * phi)[:, None] * E[:, 3])
         + 0.2 * (np.cos(3 * phi)[:, None] * E[:, 4] + np.sin(3 * phi)[:, None] * E[:, 5])
         + 0.01 * rng.normal(size=(n, 16)))
    carrier = car.fit_carrier(a, phi, np.ones(n, bool))
    canon = rng.integers(0, 36, size=(n, 32)).astype(np.uint8)
    mu = 0.5 * np.exp(1j * rng.uniform(0, 2 * np.pi, (n, 1))) * (0.5 + 0.1 * np.arange(1, 7))[None]
    orc_rows = {"mu": mu, "pi_b": np.full((n, 12), 1 / 12), "kappa": np.abs(mu[:, 0])}
    return car, orc, orc_rows, {"tier": 2}, canon, {"a": a}, carrier, np.ones(n)


def test_model_rowset_maps_eta_nonconvergence_to_numerical_failure(monkeypatch):
    car, orc, orc_rows, t2, canon, md, carrier, sig = _rowset_inputs()
    ok = car.model_rowset(orc_rows, t2, canon, md, carrier, sig)  # converges as is
    assert ok["eta"].shape == (40, 2)
    real = orc.max_ent_eta

    def stuck(mu1c, *a, **k):
        eta, conv, it = real(mu1c, *a, **k)
        conv = conv.copy()
        conv[3] = False
        return eta, conv, it

    monkeypatch.setattr(orc, "max_ent_eta", stuck)
    with raises_gate("FAIL_TECHNICAL/NUMERICAL"):
        car.model_rowset(orc_rows, t2, canon, md, carrier, sig)


def test_oracle_rowset_caller_maps_eta_nonconvergence(monkeypatch):
    inf, orc, dry = hb("hwbm_inference"), hb("hwbm_oracle"), hb("hwbm_dry")
    proc = dry.kernel()
    canon = np.random.default_rng(5).integers(0, 36, size=(6, 32)).astype(np.uint8)
    assert inf.oracle_rowset(proc, canon)["eta"].shape == (6, 2)
    real = orc.max_ent_eta
    monkeypatch.setattr(orc, "max_ent_eta", lambda m, *a, **k: (lambda e, c, i: (e, c & False, i))(*real(m, *a, **k)))
    with raises_gate("FAIL_TECHNICAL/NUMERICAL"):
        inf.oracle_rowset(proc, canon)


# --------------------------------------------- G0 stale-lock attestation archives, never deletes
def test_stale_lock_attestation_archives_to_logs_and_never_deletes(tmp_path):
    reg = hb("hwbm_registry")
    store = tmp_path / "parent-store"
    store.mkdir()
    body = b'{"session": "dead-worker-session"}\n'
    (store / "RUN.lock").write_bytes(body)
    dest = reg.archive_stale_lock(store, "RUN.lock", "coordinator", "job 0264 finished")
    assert not (store / "RUN.lock").exists()
    assert dest.parent == store / "logs" and dest.read_bytes() == body  # bytes survive
    side = dest.parent / (dest.name + ".attest.json")
    note = side.read_text(encoding="utf-8")
    assert hashlib.sha256(body).hexdigest() in note and "coordinator" in note and "\r" not in note


def test_stale_lock_attestation_never_overwrites_an_earlier_archive(tmp_path):
    reg = hb("hwbm_registry")
    store = tmp_path / "s"
    store.mkdir()
    dests = []
    for i in range(3):
        (store / "RUN.lock").write_text(f"lock {i}", encoding="utf-8")
        dests.append(reg.archive_stale_lock(store, "RUN.lock", "coordinator", "stale"))
    assert len({str(d) for d in dests}) == 3
    assert [d.read_text(encoding="utf-8") for d in dests] == ["lock 0", "lock 1", "lock 2"]


def test_stale_lock_attestation_without_a_lock_fails_closed(tmp_path):
    reg = hb("hwbm_registry")
    with raises_gate("INCONCLUSIVE/AUTHORITY"):
        reg.archive_stale_lock(tmp_path, "RUN.lock", "coordinator", "none present")
    assert not (tmp_path / "logs").exists()
