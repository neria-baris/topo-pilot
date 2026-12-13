"""Job 0293 tests: NUM-CERT attempt suffix (OQ-4) and family-scoped numerical failure (OQ-5)."""

from __future__ import annotations  # noqa: I001

import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_a_common import hb, raises_gate

CERT = {"eps": {"G_R": 1e-9}, "omitted_nonfinite": []}


def _ctx(store, stage, suffix="", n=None):
    jobs = hb("hwbm_jobs")
    return jobs.StageContext("j293", stage, store, {"N": n, "accept": True, "protocol_sha256": "dry"},
                             "dry-session", True, suffix, None, f"j293-{stage}{suffix}", 1e9)


# ------------------------------------------------------------------------------------ OQ-4
@pytest.mark.parametrize("suffix", ["", "GATES"])
def test_jb1_writer_and_loader_use_the_attempt_directory(tmp_path, suffix):
    jobs, inf = hb("hwbm_jobs"), hb("hwbm_inference")
    store = tmp_path / "st"
    store.mkdir()
    rec = jobs.run_stage(_ctx(store, "JB1", suffix),
                         {"suite": lambda w: 0, "num_cert": lambda: CERT})
    assert not rec.get("failed"), rec
    d = store / "stages" / ("JB1_GATES" if suffix else "JB1")
    assert (d / "num_cert.json").is_file()
    assert inf.load_certified(store, suffix)["eps"] == CERT["eps"]
    other = "GATES" if not suffix else ""
    with raises_gate("INCONCLUSIVE/NUMERICAL"):  # the other attempt's directory has no record
        inf.load_certified(store, other)


def test_loader_checks_the_record_of_its_own_attempt(tmp_path):
    jobs, inf = hb("hwbm_jobs"), hb("hwbm_inference")
    store = tmp_path / "st"
    store.mkdir()
    for suffix in ("", "GATES"):
        jobs.run_stage(_ctx(store, "JB1", suffix), {"suite": lambda w: 0, "num_cert": lambda: CERT})
    f = store / "stages" / "JB1_GATES" / "num_cert.json"
    f.write_text(json.dumps({"eps": {"G_R": 5.0}}), "utf-8")
    with raises_gate("INCONCLUSIVE/NUMERICAL"):
        inf.load_certified(store, "GATES")
    assert inf.load_certified(store)["eps"]["G_R"] == 1e-9  # the first attempt is intact
    assert hashlib.sha256(f.read_bytes()).hexdigest() != json.loads(
        (store / "stages" / "JB1_GATES" / "STAGE_COMPLETE.json").read_text("utf-8"))[
        "num_cert_sha256"]


# ------------------------------------------------------------------------------------ OQ-5
def test_a_missing_statistic_is_nobound_but_a_missing_table_is_not():
    inf = hb("hwbm_inference")
    with pytest.raises(inf.NoBound) as ei:
        inf.eps_for("A_rad", {"table": {"eps": {}}})
    assert ei.value.status == "INCONCLUSIVE/NUMERICAL"
    with pytest.raises(inf.NoBound):
        inf.eps_for("A_rad", {"table": {"eps": {"A_rad": float("nan")}}})
    with raises_gate("INCONCLUSIVE/NUMERICAL") as g:  # noqa: F841
        inf.eps_for("A_rad", {"table": None})
    try:
        inf.eps_for("A_rad", {"table": None})
    except Exception as exc:  # noqa: BLE001
        assert not isinstance(exc, inf.NoBound)


def test_scoped_eps_makes_the_whole_family_infinite_and_leaves_the_rest():
    jobs, inf, est = hb("hwbm_jobs"), hb("hwbm_inference"), hb("hwbm_estimands")

    def eps_for(name):
        if name == "G_R":
            raise inf.NoBound("INCONCLUSIVE/NUMERICAL", "x")
        return 1e-9

    eps, bad = jobs._scoped_eps({"eps_for": eps_for}, list(est.STAT_ORDER))
    fam = est.ESTIMANDS["G_R"].family
    assert bad == [fam]
    for n in est.STAT_ORDER:
        assert (eps[n] == float("inf")) == (est.ESTIMANDS[n].family == fam)
    with pytest.raises(inf.C1GateFailure):  # an absent table is not family-scoped
        jobs._scoped_eps({"eps_for": lambda n: inf.eps_for(n, {"table": None})}, ["G_R"])


def _env(missing):
    dry, inf = hb("hwbm_dry"), hb("hwbm_inference")
    env = dry.dry_env(1)

    def eps_for(name):
        if name in missing:
            raise inf.NoBound("INCONCLUSIVE/NUMERICAL", f"no bound {name}")
        return 0.0

    env["eps_for"] = eps_for
    return env


def test_e1_numerical_family_is_marked_and_other_families_continue(tmp_path):
    jobs, est = hb("hwbm_jobs"), hb("hwbm_estimands")
    store = tmp_path / "st"
    store.mkdir()
    fam = est.ESTIMANDS["G_perp_R"].family
    rec = jobs.run_stage(_ctx(store, "E1"), _env({"G_perp_R"}))
    assert not rec.get("failed"), rec
    d = jobs.stage_dir(_ctx(store, "E1"))
    p1 = json.loads((d / "p1.json").read_text("utf-8"))
    assert p1["numerical_families"] == [fam]
    assert p1["N_f"][fam] == "INCONCLUSIVE/NUMERICAL"
    assert all(v != "INCONCLUSIVE/NUMERICAL" for k, v in p1["N_f"].items() if k != fam)
    assert len(p1["N_f"]) > 1
    lines = [json.loads(x) for x in (d / "gates.jsonl").read_text("utf-8").splitlines()]
    nc = [x for x in lines if x["gate"] == "NUM-CERT"]
    assert nc and nc[0]["scope"] == "family" and nc[0]["outcome"] == "INCONCLUSIVE/NUMERICAL"


def test_e1_without_any_table_still_stops_the_stage(tmp_path):
    jobs, inf = hb("hwbm_jobs"), hb("hwbm_inference")
    env = hb("hwbm_dry").dry_env(1)
    env["eps_for"] = lambda name: inf.eps_for(name, {"table": None})
    store = tmp_path / "st"
    store.mkdir()
    rec = jobs.run_stage(_ctx(store, "E1"), env)
    assert rec["failed"] and rec["status"] == "INCONCLUSIVE/NUMERICAL" and rec["scope"] == "all"


def test_stage_o_with_a_missing_oracle_bound_stops_all_worlds(tmp_path):
    jobs = hb("hwbm_jobs")
    store = tmp_path / "st"
    store.mkdir()
    rec = jobs.run_stage(_ctx(store, "O"), _env({"Omega_2"}))
    assert rec["failed"] and rec["status"] == "INCONCLUSIVE/NUMERICAL"


def test_e2_numerical_family_loses_its_claims_and_the_rest_continue(tmp_path):
    jobs, est = hb("hwbm_jobs"), hb("hwbm_estimands")
    store = tmp_path / "st"
    store.mkdir()
    env = _env({"A_rad"})
    assert not jobs.run_stage(_ctx(store, "E1"), env).get("failed")
    fam = est.ESTIMANDS["A_rad"].family
    # job 0309 F-9: E2 enforces E1's ladder; the tiny dry VAL cannot power it, so the ladder is
    # handed over with only the numerical family failed
    env["p1"] = lambda: {"N_f": {f: 8192 for f in est.FAMILIES} | {fam: "INCONCLUSIVE/NUMERICAL"}}
    env["o_gates"] = lambda tag: {"O-2": True, "O-3": True, "O-4": True, "O-5": {2: True, 3: True},
                                  "O-6": "high-coverage"}
    rec = jobs.run_stage(_ctx(store, "E2", n=env["n_test"]), env)
    assert not rec.get("failed"), rec
    d = jobs.stage_dir(_ctx(store, "E2"))
    outs = [json.loads(f.read_text("utf-8")) for f in sorted(d.glob("outcome_*.json"))]
    assert outs
    for out in outs:
        assert out["numerical_families"] == [fam]
        assert out["flags"]["radial_concentration_response"] is False
        assert out["flags"]["moment_compatible"] is True  # the representation family continues
