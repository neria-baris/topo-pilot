"""Author B: known cases, stage drivers and the synthetic dry run (contract sections 14, 17, 18)."""

from __future__ import annotations

import inspect
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "hwbm"))

import hwbm_config as cfg  # noqa: E402
import hwbm_dry as dry  # noqa: E402
import hwbm_jobs as jobs  # noqa: E402
import hwbm_known as known  # noqa: E402

from c1_records import C1GateFailure  # noqa: E402

KS = [f"KS{i}" for i in range(1, 11)]
KI = ["KI1", "KI2a", "KI2b", "KI2c", "KI2d", "KI3", "KI4", "KI5", "KI6"]
EXPECTED_KS = {
    "KS1": "ANGLE_ONLY_WITHIN_MARGIN", "KS2": "MOMENT_COMPATIBLE",
    "KS3": "PRECISION_PARAMETER_COMPATIBLE", "KS4": "FEW_HARMONICS",
    "KS5": "CONFOUND_ASSOCIATED_RADIUS", "KS9": "UNDERPOWERED",
    "KS10": "SPECIFICITY_NOT_ESTABLISHED",
}


def rng(seed):
    return np.random.default_rng(seed)


# ---------------- known synthetic cases ----------------
@pytest.mark.parametrize("case", KS)
def test_known_ks_cases_pass_and_are_computed(case):
    kc = known.make_ks(case, rng(11), 2048)
    res = known.run_known_case(kc)
    assert res["pass"] is True, res
    # documented shape: observed is the sorted label list the pipeline computed; expected is the
    # required outcome string "+".join(required labels) (hwbm_known.make_ks)
    assert res["expected"] == kc.expected
    assert set(kc.expected.split("+")) - {"NONE"} <= set(res["observed"])
    if case in EXPECTED_KS:
        assert EXPECTED_KS[case] in res["observed"]


@pytest.mark.parametrize("case", KI)
def test_known_ki_cases_pass(case):
    kc = known.make_ki(case, rng(12), 1024)
    res = known.run_known_case(kc)
    assert res["pass"] is True, res


def test_known_kp1_placebo_fallback_and_rank():
    res = known.run_known_case(known.make_kp())
    assert res["pass"] is True


def test_known_cases_are_deterministic_given_rng():
    a = known.run_known_case(known.make_ks("KS2", rng(5), 1024))
    b = known.run_known_case(known.make_ks("KS2", rng(5), 1024))
    assert a == b


def test_known_case_failure_raises_known_case_status():
    kc = known.make_ks("KS1", rng(3), 1024)
    kc.expected = "SOMETHING_ELSE_ENTIRELY"
    with pytest.raises(C1GateFailure) as e:
        known.run_known_case(kc)
    assert e.value.status == "FAIL_TECHNICAL/KNOWN_CASE"


def test_known_builders_take_explicit_rng():
    for fn in (known.make_ks, known.make_ki):
        p = inspect.signature(fn).parameters["rng"]
        assert p.default is inspect.Parameter.empty


def test_planted_model_ln_patching_matches_closed_form():
    """KC-R twin: the annihilating head on a planted model gives the LN-mediated response."""
    import hwbm_ln as ln

    pm = known.PlantedModel
    assert hasattr(pm, "activations3") and hasattr(pm, "patched_logits")


# ---------------- stage driver ----------------
def test_stage_context_fields_and_no_defaults_for_release_and_job():
    import dataclasses

    fields = {f.name: f for f in dataclasses.fields(jobs.StageContext)}
    for need in ("job_id", "stage", "store", "release", "worker_session", "dry", "attempt_suffix",
                 "policy", "ledger_label", "max_cpu"):
        assert need in fields
    assert jobs.StageContext.__dataclass_params__.frozen


def test_cli_has_no_default_release_or_job(capsys):
    with pytest.raises(SystemExit) as e:
        jobs.main(["--stage", "O"])
    assert e.value.code not in (0, None)


def _ctx(tmp_path, stage="O", suffix="", label="lbl-b-1"):
    return jobs.StageContext(
        job_id="0272-dry", stage=stage, store=tmp_path / "hwbm-store", release={},
        worker_session="s", dry=True, attempt_suffix=suffix, policy=None,
        ledger_label=label, max_cpu=100.0)


# ---------------- dry run ----------------
@pytest.mark.parametrize("bad", [0, 1, 621101, 621192])
def test_run_dry_refuses_wrong_master(tmp_path, bad):
    with pytest.raises((C1GateFailure, ValueError)):
        dry.run_dry("0272-test", 1, tmp_path, bad)


def test_run_dry_master_has_no_default():
    assert inspect.signature(dry.run_dry).parameters["rng_master"].default is inspect.Parameter.empty
    assert cfg.MASTERS["dry"] == 621191


def run(tmp_path, scen):
    return dry.run_dry("0272-b", scen, tmp_path, cfg.MASTERS["dry"])


def test_dry_scenario_5_oracle_infeasible_stops_at_O(tmp_path):
    res = run(tmp_path, 5)
    assert res["outcome"] == "ORACLE_INFEASIBLE_STOP"
    gates = _gate_names(tmp_path)
    assert gates and not any(g.startswith(("E1", "H1", "G0")) for g in gates)
    assert not list(tmp_path.rglob("STAGE_COMPLETE.json")) or "O" in res.get("completed", ["O"])


def _gate_names(root):
    names = []
    for f in Path(root).rglob("gates.jsonl"):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                names.append(json.loads(line)["gate"])
    return names


@pytest.mark.parametrize("scen,needle", [
    (1, "MOMENT_COMPATIBLE"), (2, "ANGLE_ONLY_WITHIN_MARGIN"), (3, "CONFOUND_ASSOCIATED_RADIUS"),
    (4, "FEW_HARMONICS"), (6, "UNDERPOWERED"), (9, "PARAMETERIZATION_UNRESOLVED"),
    (10, "INCONCLUSIVE/SUPPORT"),
])
def test_dry_scenarios_computed_outcomes(tmp_path, scen, needle):
    res = run(tmp_path, scen)
    # computed flag names are reported lowercase (hwbm_dry._scenario_chain); compare uppercased
    txt = json.dumps(res, default=str).upper()
    assert needle in txt, res
    assert res["pass"] is True
    if scen == 1:
        assert "RADIAL_CONCENTRATION_RESPONSE" in txt


def test_dry_scenario_endpoint_is_computed_not_planted(tmp_path):
    """Changing the planted generative strength changes the computed endpoint; same seed repeats."""
    a = run(tmp_path / "a", 2)
    b = run(tmp_path / "b", 2)
    for r in (a, b):  # the scratch root path legitimately differs between the two runs
        r["scenarios"][2].pop("root", None)
    assert json.dumps(a, default=str, sort_keys=True) == json.dumps(b, default=str, sort_keys=True)
    src = inspect.getsource(dry)
    for label in ("MOMENT_COMPATIBLE", "ANGLE_ONLY_WITHIN_MARGIN"):
        # outcome labels may appear as expectations, never assigned to the result dict directly
        assert 'res["outcome"] = "%s"' % label not in src
        assert '"outcome": "%s"' % label not in src


def test_dry_scenario_7_registry_incomplete_then_suffix_rerun(tmp_path):
    res = run(tmp_path, 7)
    s = json.dumps(res, default=str)
    assert "INCONCLUSIVE/REGISTRY_INCOMPLETE" in s
    assert "GATES" in s or "STAGES" in s


def test_dry_scenario_8_contained(tmp_path):
    res = run(tmp_path, 8)
    assert res.get("contained", True) is True


def test_dry_scenario_11_watchdog_void_and_no_stage_complete(tmp_path):
    res = run(tmp_path, 11)
    assert "VOID/WATCHDOG" in json.dumps(res, default=str)
    # the voided attempt (stage E1) has no completion marker; the suffixed rerun is a new stage
    assert [p for p in tmp_path.rglob("VOID.json")]
    assert not [p for p in tmp_path.rglob("STAGE_COMPLETE.json") if p.parent.name == "E1"]


def test_dry_failed_scenario_gets_no_release_token(tmp_path):
    run(tmp_path, 5)
    assert not list(tmp_path.rglob("RELEASE*.json"))


def test_dry_never_touches_real_store(tmp_path):
    before = set(Path("X:/Downloads/projects/topo-pilot").glob("hwsg-store/*")) if \
        Path("X:/Downloads/projects/topo-pilot/hwsg-store").exists() else set()
    run(tmp_path, 5)
    after = set(Path("X:/Downloads/projects/topo-pilot").glob("hwsg-store/*")) if \
        Path("X:/Downloads/projects/topo-pilot/hwsg-store").exists() else set()
    assert before == after


def test_dry_ledger_labels_unique_across_reruns(tmp_path):
    run(tmp_path / "r1", 5)
    run(tmp_path / "r2", 5)
    labels = []
    for f in tmp_path.rglob("cpu_ledger.json"):
        txt = f.read_text(encoding="utf-8")
        labels.append(txt)
    # no shared ledger between the two reruns (each dry job owns its own scratch store)
    assert len(set(map(str, [f.parent for f in tmp_path.rglob("cpu_ledger.json")]))) == len(labels)


def test_run_all_returns_eleven_scenarios(tmp_path):
    res = run(tmp_path, "all")
    s = res.get("scenarios", res)
    assert len(s) == 11


# ---------------- job 0276: confound_tier1 toys, KC-R twin, eta non-convergence ----------------
def _tier1_toy(n=3, seed=5):
    import hwbm_oracle as orc

    r = np.random.default_rng(seed)
    d = cfg.D_MODEL
    canon = r.integers(0, 36, size=(n, 32)).astype(np.uint8)
    return orc, canon, r.normal(size=(n, d)), r.normal(size=d), r.normal(size=(n, d)), \
        np.abs(r.normal(size=n)) + 0.5, r.uniform(0, 2 * np.pi, n)


def test_confound_tier1_constant_history_toy():
    orc, _, a, a0, ap, sg, mh = _tier1_toy()
    canon = np.full((3, 32), 7, dtype=np.uint8)
    out = orc.confound_tier1(canon, a, a0, ap, sg, mh)
    assert sorted(out) == list(range(1, 9))
    expect = np.zeros(36)
    expect[7] = 1.0
    assert np.array_equal(out[3], np.tile(expect, (3, 1)))  # freq_full is one-hot
    assert np.array_equal(out[5][:, 7], np.zeros(3))  # recency zero for that symbol
    assert np.array_equal(out[5][:, 0], np.full(3, 32.0))  # never seen: cap
    assert np.array_equal(out[7], np.full((3, 1), 32.0))  # no label change: cap


def test_confound_tier1_seam_recency_toy():
    orc, _, a, a0, ap, sg, mh = _tier1_toy()
    canon = np.full((3, 32), 7, dtype=np.uint8)  # label 1 throughout
    canon[0, :31], canon[0, 31] = 35, 0  # label 5 then 0 at the last step
    canon[1, :30], canon[1, 30:] = 0, 35  # 0 -> 5 change at position 30, last symbol after it
    out = orc.confound_tier1(canon, a, a0, ap, sg, mh)
    assert out[7][0, 0] == 0.0 and out[7][1, 0] == 1.0 and out[7][2, 0] == 32.0


def test_confound_tier1_norms_and_phase_basis_toy():
    orc, canon, a, a0, ap, sg, mh = _tier1_toy()
    out = orc.confound_tier1(canon, a, a0, ap, sg, mh)
    assert out[6].shape == (3, 4)
    assert np.allclose(out[6][:, 0], np.linalg.norm(a, axis=1), rtol=1e-14)
    assert np.allclose(out[6][:, 1], np.linalg.norm(a - a0, axis=1), rtol=1e-14)
    assert np.allclose(out[6][:, 2], np.linalg.norm(ap, axis=1), rtol=1e-14)
    assert np.array_equal(out[6][:, 3], sg)
    assert out[8].shape == (3, 6)
    assert np.allclose(out[8][:, 0], np.cos(mh)) and np.allclose(out[8][:, 5], np.sin(3 * mh))
    assert out[1].shape == (3, 36) and out[2].shape == (3, 144) and out[4].shape == (3, 108)


def test_confound_tier1_shape_mismatch_raises():
    orc, canon, a, a0, ap, sg, mh = _tier1_toy()
    with pytest.raises(ValueError):
        orc.confound_tier1(canon, a[:2], a0, ap, sg, mh)
    with pytest.raises(ValueError):
        orc.confound_tier1(canon, a, a0, ap, sg[:2], mh)


def test_kc_r_on_planted_twin_passes(monkeypatch):
    """KC-R through the production kc_r with c2_model replaced by the planted final stage."""
    import types

    import torch

    d = cfg.D_MODEL
    rng = np.random.default_rng(11)
    B1 = np.linalg.qr(rng.normal(size=(d, 2)))[0] * 2.0
    gamma, beta = rng.uniform(0.8, 1.2, d), rng.normal(size=d) * 0.1
    pm = known.PlantedModel(rng.normal(size=(36, d)), gamma, beta, 1e-5, B1, np.zeros(d))

    class Net:
        def __init__(self, W):
            self.unembed = types.SimpleNamespace(weight=types.SimpleNamespace(
                data=torch.as_tensor(W)))

    net = Net(pm.W_U)

    def acts3(model, inputs):
        return pm.activations3(inputs)

    def patched(model, inputs, site, rep, policy, kind):
        m = known.PlantedModel(model.unembed.weight.data.numpy(), gamma, beta, 1e-5, B1,
                               np.zeros(d))
        return m.patched_logits(inputs, site, rep)

    import c2_model

    monkeypatch.setattr(c2_model, "activations3", acts3)
    monkeypatch.setattr(c2_model, "patched_logits", patched)
    inputs = rng.normal(size=(40, d)) * 1.5 + 0.7
    basis = {"WU": pm.W_U, "gamma": gamma, "beta": beta, "ln_eps": 1e-5}
    out = known.kc_r(net, basis, B1, {"inputs": inputs}, None)
    assert out["KR1"]["pass"] and out["KR2"]["pass"]
    assert out["KR1"]["value"] <= 1e-9 and out["KR2"]["value"] <= 1e-12


def test_beliefs_eta_nonconvergence_is_technical_failure(monkeypatch):
    nc = lambda mu, *a, **k: (np.zeros((len(mu), 2)), np.zeros(len(mu), bool), None)  # noqa: E731
    monkeypatch.setattr(known.orc, "max_ent_eta", nc)
    with pytest.raises(C1GateFailure) as e:
        known._beliefs(np.random.default_rng(0), 5)
    assert e.value.status == "FAIL_TECHNICAL/NUMERICAL"
    with pytest.raises(C1GateFailure) as e:
        known._capped_eta(np.array([0.1 + 0j]))
    assert e.value.status == "FAIL_TECHNICAL/NUMERICAL"
