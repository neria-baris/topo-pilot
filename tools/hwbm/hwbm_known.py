"""HWBM known cases: deterministic synthetic fixtures KS1-KS10, KI1-KI6, KP1 and the real-activation
KC-R (API_CONTRACT.md section 14; design D section 11). Every builder takes an explicit rng.

KS cases run the production pipeline functions (probes, estimands, inference, decide) on planted
rows; KI/KP cases run the LayerNorm, intervention and placebo functions on a planted model
(a real LayerNorm and unembed). No real roots are read.
"""

from __future__ import annotations  # noqa: I001

import copy
import dataclasses

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_carrier as car
import hwbm_decide as dec
import hwbm_estimands as est
import hwbm_inference as inf
import hwbm_intervention as iv
import hwbm_ln as ln
import hwbm_oracle as orc
import hwbm_placebo as pl
import hwbm_probes as prb
import k4b_scores
import numpy as np
from c1_records import C1GateFailure

KC_FAIL = "FAIL_TECHNICAL/KNOWN_CASE"
M = cfg.M_MARGIN
GATES = {"CFID": True, "SUP": True, "max_placebo": 0.0}
O_GATES = {"O-2": True, "O-3": True, "O-4": True, "O-5": {2: True, 3: True}, "O-6": "high-coverage"}


@dataclasses.dataclass
class KnownCase:
    name: str
    rows: dict
    expected: str
    statistics: dict
    tolerance: dict


class PlantedModel:
    """Toy final stage with the c2_model interface: ln_final then a bias-free unembed."""

    def __init__(self, W_U, gamma, beta, eps, B1, a0):
        self.W_U, self.gamma, self.beta, self.eps = (np.asarray(x, dtype=np.float64) for x in
                                                     (W_U, gamma, beta, eps))
        self.B1, self.a0 = np.asarray(B1, dtype=np.float64), np.asarray(a0, dtype=np.float64)

    def activations3(self, inputs) -> dict:
        a = np.asarray(inputs, dtype=np.float64)
        return {"resid_post_2": a, "resid_post_3": a,
                "ln_final_out": ln.ln_out(a, self.gamma, self.beta, self.eps)}

    def patched_logits(self, inputs, site, rep) -> np.ndarray:
        rep = np.asarray(rep, dtype=np.float64)
        u = rep if site == "ln_final_out" else ln.ln_out(rep, self.gamma, self.beta, self.eps)
        return u @ self.W_U.T


class PlantedChart:
    def __init__(self, B1, a0):
        self.pin, self.a0 = np.linalg.pinv(np.asarray(B1)), np.asarray(a0)

    def extend(self, rows) -> np.ndarray:
        c = (np.asarray(rows) - self.a0) @ self.pin.T
        return np.mod(np.arctan2(c[:, 1], c[:, 0]), 2 * np.pi)


# ------------------------------------------------------------------------------------- KS rows
def _capped_eta(mu1) -> np.ndarray:
    """eta Newton of the capped moment; non-convergence is a technical failure (D section 4)."""
    eta, conv, _ = orc.max_ent_eta(orc.cap_moment(mu1))
    if not np.all(conv):
        raise C1GateFailure("FAIL_TECHNICAL/NUMERICAL", "eta Newton did not converge")
    return eta


def _beliefs(rng, n, zeta=0.0, kmax=4.0):
    ang = rng.uniform(0, 2 * np.pi, n)
    rad = rng.uniform(0.1, kmax, n)
    eta = np.column_stack((rad * np.cos(ang), rad * np.sin(ang)))
    z = zeta * rng.normal(size=(n, 2))
    th = orc.THETA
    lg = eta @ orc.U.T + z[:, :1] * np.cos(2 * th) + z[:, 1:] * np.sin(2 * th)
    pi = np.exp(lg - lg.max(1, keepdims=True))
    pi /= pi.sum(1, keepdims=True)
    mu = orc.fourier_moments(pi, 3)
    eta_c = _capped_eta(mu[:, 0])
    return {"pi": pi, "mu1": mu[:, 0], "mu2": mu[:, 1], "mu3": mu[:, 2], "eta": eta_c}


def _rows(rng, n, code, zeta=0.0, conf=False, kmax=4.0, extra=None):
    b = _beliefs(rng, n, zeta, kmax)
    kap = np.abs(b["mu1"])
    z = rng.normal(size=n)
    if conf:
        z = 0.5 * (kap - kap.mean()) / kap.std() + np.sqrt(0.75) * z  # corr(z, kappa) = 0.5
    t1 = {g: rng.normal(size=(n, 2)) for g in (1, 2, 4, 5, 6, 7)}
    t1[3] = z[:, None]
    A = np.array([[1.0, 0.3], [-0.2, 0.7]])
    ang = np.angle(b["mu1"])
    if code == "angle":
        c = np.column_stack((np.cos(ang), np.sin(ang))) * (1 + 0.01 * rng.normal(size=(n, 1)))
    elif code == "moment":
        c = np.column_stack((b["mu1"].real, b["mu1"].imag)) @ A.T
    elif code == "eta":
        c = b["eta"] @ A.T
    elif code == "conf":
        c = (2.0 + 0.5 * z)[:, None] * np.column_stack((np.cos(ang), np.sin(ang)))
    c = c + 1e-3 * rng.normal(size=(n, 2))
    perp = rng.normal(size=(n, 3)) * 0.5
    d = {**b, "c": c, "a_perp": perp, "n_coord": rng.normal(size=(n, 2)) * 0.5, "tier1": t1,
         "tier2": {"t": rng.normal(size=n)}, "kappa": kap}
    if extra:
        d.update(extra(d, rng))
    return d


def _targets(d):
    mk = lambda z: np.column_stack((z.real, z.imag))  # noqa: E731
    return {"mu1": mk(d["mu1"]), "eta": d["eta"], "kappa": d["kappa"][:, None], "pi": d["pi"],
            "mu2": mk(d["mu2"]), "mu3": mk(d["mu3"])}


def _cx(d, D):
    z, mh, r = car.moment_estimate(D, d["c"], d["zmed"])
    t1 = dict(d["tier1"])
    t1[8] = orc.harmonic_basis(mh, 3)
    eta_c = _capped_eta(d["mu1"])
    cx = {"c": d["c"], "r": r, "a_perp": d["a_perp"], "n_coord": d["n_coord"], "tier1": t1,
          "tier2": d["tier2"], "mu1": d["mu1"],
          "maxent_mk": {k: orc.maxent_moments(eta_c, k)[:, k - 1] for k in (2, 3)}}
    return cx


def run_pipeline(cal: dict, tst: dict, rng, B: int = 200, *, eps=None, interv=None,
                 gates=None, o_gates=None) -> dict:
    """Production functions on rows -> {"stats", "theta", "V", "classification"}; eps [28]
    (NUM-CERT), interv (intervention row arrays) and the gate flags are optional."""
    D = car.fit_D(cal["c"], cal["mu1"])
    Dn = car.fit_D_eta(cal["c"], cal["eta"])
    zmed = float(np.median(np.abs(cal["c"] @ D.T @ np.array([1, 1j]))))
    cal, tst = dict(cal, zmed=zmed), dict(tst, zmed=zmed)
    sc, st = prb.predictor_sets(_cx(cal, D))[0], prb.predictor_sets(_cx(tst, D))[0]
    tc, tt = _targets(cal), _targets(tst)
    tc["r"] = np.linalg.norm(sc["c"] @ D.T, axis=1)[:, None]
    tt["r"] = np.linalg.norm(st["c"] @ D.T, axis=1)[:, None]
    V = {k: est.variance_norm(v) for k, v in tc.items()}
    plan, maps = prb.make_plan(len(tc["mu1"])), {}
    for s in est.ESTIMANDS.values():
        if s.base and s.kind == "increment" and s.name != "dE" and V[s.target] >= est.V_MIN:
            for sn in (s.base, s.full):
                if (s.target, sn) not in maps:
                    maps[(s.target, sn)] = prb.select_and_fit(sc[sn], tc[s.target], plan)
    rows = est.row_arrays({"maps": maps, "D": D, "D_eta": Dn, "V": V},
                          {"sets": st, "c": tst["c"], "targets": tt, "interv": interv})
    n = len(tst["c"])
    hat = est.theta_from_rows(rows, V, None)
    boot = inf.bootstrap_theta(lambda idx: est.theta_from_rows(rows, V, idx), n, B, rng)
    bd = inf.simultaneous_bounds(hat, boot, np.zeros_like(hat) if eps is None else eps,
                                 alpha=0.05)
    stats = {nm: {"estimate": float(hat[i]), "lower": float(bd["lower"][i]),
                  "upper": float(bd["upper"][i])} for i, nm in enumerate(est.STAT_ORDER)}
    cls = dec.classify_model(stats, GATES if gates is None else gates,
                             O_GATES if o_gates is None else o_gates, {"M": M})
    return {"stats": stats, "theta": hat, "V": V, "classification": cls, "boot": boot,
            "n": n, "flag": bd["flag"]}


def _labels(out: dict) -> set:
    f, cl, lab = out["classification"]["flags"], out["classification"], set()
    for k, name in (("moment_compatible", "MOMENT_COMPATIBLE"),
                    ("precision_parameter_compatible", "PRECISION_PARAMETER_COMPATIBLE"),
                    ("angle_only_within_margin", "ANGLE_ONLY_WITHIN_MARGIN"),
                    ("confound_associated_radius", "CONFOUND_ASSOCIATED_RADIUS"),
                    ("few_harmonics", "FEW_HARMONICS"),
                    ("certainty_elsewhere", "CERTAINTY_ELSEWHERE")):
        if f[k]:
            lab.add(name)
    if not f["specific"]:
        lab.add("SPECIFICITY_NOT_ESTABLISHED")
    lab.update(f"GROUP_{g}" for g in cl["groups"])
    if cl["harmonics_where"]:
        lab.add(f"WHERE_{cl['harmonics_where'].upper()}")
    return lab


# (builder kwargs, required labels, forbidden labels)
_KS = {
    "KS1": (dict(code="angle"), {"ANGLE_ONLY_WITHIN_MARGIN"}, {"MOMENT_COMPATIBLE"}),
    "KS2": (dict(code="moment"), {"MOMENT_COMPATIBLE"}, {"PRECISION_PARAMETER_COMPATIBLE"}),
    "KS3": (dict(code="eta", kmax=5.0), {"PRECISION_PARAMETER_COMPATIBLE"}, {"MOMENT_COMPATIBLE"}),
    "KS4": (dict(code="moment", zeta=1.0, extra="mu2"), {"FEW_HARMONICS", "WHERE_NEARBY"}, set()),
    "KS5": (dict(code="conf", conf=True), {"CONFOUND_ASSOCIATED_RADIUS", "GROUP_3"},
            {"MOMENT_COMPATIBLE"}),
    "KS6": (dict(code="angle", extra="perp"), {"ANGLE_ONLY_WITHIN_MARGIN", "CERTAINTY_ELSEWHERE"},
            set()),
    "KS7": (dict(code="moment", zeta=1.0), set(), {"FEW_HARMONICS"}),
    "KS8": (dict(code="moment", kmax=0.0), set(),
            {"ANGLE_ONLY_WITHIN_MARGIN", "MOMENT_COMPATIBLE"}),
    "KS9": (dict(code="moment"), {"UNDERPOWERED"}, set()),
    "KS10": (dict(code="moment", extra="t2"), {"SPECIFICITY_NOT_ESTABLISHED"}, set()),
}


def _extra(kind):
    if kind == "mu2":  # nearby coordinates carry the second-harmonic excess of the belief
        return lambda d, rng: {"n_coord": np.column_stack((d["mu2"].real, d["mu2"].imag)) * 4.0}
    if kind == "perp":  # certainty lives in the complement only
        return lambda d, rng: {"a_perp": np.column_stack(
            (d["kappa"], rng.normal(size=len(d["kappa"]))))}
    if kind == "t2":  # radius driven by a Tier-2 functional that tracks kappa
        return lambda d, rng: {"tier2": {"t": d["kappa"] + 0.0 * rng.normal(size=len(d["kappa"]))}}
    return None


def make_ks(case: str, rng: np.random.Generator, n: int) -> KnownCase:
    kw, need, bad = _KS[case]
    kw = dict(kw)
    kw["extra"] = _extra(kw.get("extra"))
    if case == "KS8":  # symmetric beliefs: all moments at numerical zero
        kw.pop("kmax")
        kw["extra"] = lambda d, r: {"mu1": d["mu1"] * 1e-14, "kappa": d["kappa"] * 1e-14,
                                    "c": d["c"] * 1e-14}
    rows = {"cal": _rows(rng, n, **kw), "tst": _rows(rng, n, **kw)}
    return KnownCase(case, rows, "+".join(sorted(need)) or "NONE",
                     {"need": need, "forbid": bad}, {"B": 200})


# ------------------------------------------------------------------------------------ KI / KP
def _ki_model(rng, d=24, zero_head=False, flip=False, eps=1.0, zero_beta=False):
    B1 = np.linalg.qr(rng.normal(size=(d, 2)))[0] * 2.0
    gamma = rng.uniform(0.8, 1.2, d)
    WU = np.zeros((36, d)) if zero_head else rng.normal(size=(36, d)) * (-1.0 if flip else 1.0)
    beta = np.zeros(d) if zero_beta else rng.normal(size=d) * 0.1
    return PlantedModel(WU, gamma, beta, eps, B1, np.zeros(d))


def _ki_rows(rng, m, n, perp_scale):
    c = rng.normal(size=(n, 2)) * 1.5
    perp = rng.normal(size=(n, m.B1.shape[0])) * perp_scale
    perp -= (perp @ np.linalg.pinv(m.B1).T) @ m.B1.T
    return c, c @ m.B1.T + perp


def make_ki(case: str, rng: np.random.Generator, n: int) -> KnownCase:
    return KnownCase(case, {"seed_rows": n, "rng_state": rng.bit_generator.state}, case,
                     {"case": case}, {"closed_form": 1e-9, "zero": 1e-12})


def make_kp() -> KnownCase:
    return KnownCase("KP1", {}, "FALLBACK_AND_RANK_CHECK", {}, {"dose": cfg.DOSE})


def _check(name, ok, observed):
    return {"observed": observed, "expected": name, "pass": bool(ok)}


def _run_ki(kc: KnownCase) -> dict:
    rng = np.random.default_rng(1000 + sum(map(ord, kc.name)))
    n, case, dose = int(kc.rows["seed_rows"]), kc.name, cfg.DOSE
    lin = case in ("KI1", "KI4")  # near-linear LayerNorm (large eps), pure carrier readout
    eps = {"KI5": 1e-3, "KI2d": 1e-6}.get(case, 100.0 if lin else 1.0)
    m = _ki_model(rng, zero_head=case == "KI2a", flip=case == "KI4", eps=eps, zero_beta=lin)
    c, a = _ki_rows(rng, m, n, {"KI5": 0.2, "KI2d": 1.5}.get(case, 0.0 if lin else 3.0))
    if case in ("KI2b", "KI2c", "KI2d", "KI3"):
        m = PlantedModel(ln.annihilating_head(m.W_U, m.gamma, m.B1), m.gamma, m.beta, m.eps,
                         m.B1, m.a0)

    def PL(site, rep):  # noqa: N802
        return m.patched_logits(None, site, rep)

    ap, am = iv.dose_states(a, m.a0, m.B1, c, dose)
    pp, pm = ln.softmax(PL("resid_post_3", ap)), ln.softmax(PL("resid_post_3", am))
    if case == "KI6":
        a_same, _ = iv.dose_states(a, m.a0, m.B1, c, 0.0)
        return _check("bitwise natural", np.array_equal(PL("resid_post_3", a_same),
                                                        PL("resid_post_3", a)), "dose 0 logits")
    zq = rng.normal(size=(n, 36)) * 2
    mask = np.ones(n, bool)
    A = iv.a_rad(pp, pm, ln.softmax((1 + dose) * zq), ln.softmax((1 - dose) * zq), mask)
    tol = kc.tolerance
    if case == "KI2a":
        return _check("|A_rad| <= 1e-12", abs(A) <= tol["zero"], A)
    if case in ("KI2b", "KI2d", "KI5"):
        rel = ln.relative_agreement(PL("resid_post_3", ap), ln.ln_mediated_logits(
            m.W_U, a, ap, m.gamma, m.beta, m.eps))
        if case == "KI2d":
            sg = ln.sigma(ap, m.eps) / ln.sigma(a, m.eps)
            ok = rel <= 1e-9 and np.ptp(sg) >= 0.05 * np.mean(sg) and abs(A) > 1e-6
            return _check("closed form, A_rad nonzero", ok, {"rel": rel, "A_rad": A})
        if case == "KI5":
            cfn = ln.closed_form_logits(ap, m.W_U, m.gamma, m.beta, m.eps)
            return _check("attenuation equals closed form",
                          ln.relative_agreement(PL("resid_post_3", ap), cfn) <= 1e-9, rel)
        return _check("LN-mediated closed form", rel <= tol["closed_form"], rel)
    if case == "KI2c":
        u = ln.ln_out(a, m.gamma, m.beta, m.eps)
        J = np.eye(a.shape[1]) - 1.0 / a.shape[1]
        dl = ln.direct_ln_patch_delta(m.gamma, J, m.B1, c, ln.sigma(a, m.eps), dose)
        worst = float(np.abs(PL("ln_final_out", u + dl) - PL("ln_final_out", u - dl)).max())
        return _check("|A_rad| <= 1e-12", worst <= tol["zero"], worst)
    z = PL("resid_post_3", a)  # KI1 / KI3 / KI4
    ref = -z if case == "KI4" else z  # the oracle's concentration direction (unflipped head)
    qp, qm = ln.softmax((1 + dose) * ref), ln.softmax((1 - dose) * ref)
    d_eff, p0 = iv.a_rad(pp, pm, qp, qm, mask), ln.softmax(z)
    if case == "KI1":
        ok = (d_eff > cfg.A_RAD_MIN and iv.entropy_agreement(pp, p0, pm, mask) > cfg.ENT_MIN
              and iv.mode_retention(pp, p0, pm, mask) > cfg.MODE_MIN)
        return _check("RADIAL_CONCENTRATION_RESPONSE", ok, d_eff)
    if case == "KI4":
        return _check("A_rad < 0", d_eff < 0, d_eff)
    return _check("no radial specificity", d_eff < cfg.A_RAD_MIN, d_eff)  # KI3


def _run_kp() -> dict:
    B1 = np.eye(3)[:, :2]
    try:
        pl.placebo_frames(B1, cfg.MASTERS["placebo"], "KP", "m", 1)
        rank_ok = False
    except C1GateFailure:
        rank_ok = True
    rng = np.random.default_rng(7)
    B6 = np.linalg.qr(rng.normal(size=(6, 2)))[0]
    Q = pl.placebo_frames(B6, cfg.MASTERS["placebo"], "KP", "m", 2)[0]
    a = rng.normal(size=(3, 2)) @ B6.T  # (a - a0) inside span(B1): zero projection
    arms = pl.placebo_arms(a, np.zeros(6), B6, np.ones((3, 2)), Q, cfg.DOSE)
    rate = pl.fallback_rate(arms["fallback"][None])
    ok = rank_ok and arms["fallback"].all() and pl.placebo_degenerate(rate)
    return _check("fallback and rank check", ok, {"rank_check": rank_ok})


def run_known_case(kc: KnownCase) -> dict:
    n = kc.name
    if n.startswith("KS"):
        rng = np.random.default_rng(2000 + int(n[2:]))
        cal, tst = kc.rows["cal"], kc.rows["tst"]
        out = run_pipeline(cal, tst, rng, kc.tolerance["B"])
        lab = _labels(out)
        if n == "KS9":
            sev = {s: 0.2 for s in est.STAT_ORDER}
            r = inf.rung_rule({"representation": ["G_R"]}, sev, 3.0, {"G_R": 0.0}, {"G_R": 0.02}, M)
            lab = {"UNDERPOWERED"} if r["N_star"] is None else set()
        if n == "KS8":
            lab = lab | ({"ZERO_RULE"} if out["V"]["kappa"] < est.V_MIN else set())
        want = set(kc.expected.split("+")) - {"NONE"}  # the required outcome string (D 11)
        ok = kc.statistics["need"] <= lab and want <= lab and not (kc.statistics["forbid"] & lab)
        r = _check(kc.expected, ok, sorted(lab))
        if not ok:
            raise C1GateFailure(KC_FAIL, n)
        return r
    if n == "KP1":
        r = _run_kp()
    else:
        r = _run_ki(kc)
    r["expected"] = kc.expected
    if not r["pass"]:
        raise C1GateFailure(KC_FAIL, n)
    return r


def kc_r(model64, basis: dict, B1: np.ndarray, rows: dict, policy) -> dict:
    """KR1/KR2 (annihilating head patched at resid_post_3 / ln_final_out) on the real model."""
    import c2_model

    a = c2_model.activations3(model64, rows["inputs"])
    a3, u = a["resid_post_3"], a["ln_final_out"]
    Wp = ln.annihilating_head(basis["WU"], basis["gamma"], B1)
    edit = copy.deepcopy(model64)
    edit.unembed.weight.data = edit.unembed.weight.data.new_tensor(Wp)  # keeps float64
    a0 = a3.mean(axis=0)
    c = (a3 - a0) @ np.linalg.pinv(B1).T
    ap, _ = iv.dose_states(a3, a0, B1, c, cfg.DOSE)
    got = iv.patched_logits_at(edit, rows["inputs"], "resid_post_3", ap, policy, "kc_r")
    cf = ln.ln_mediated_logits(Wp, a3, ap, basis["gamma"], basis["beta"], basis["ln_eps"])
    kr1 = ln.relative_agreement(got, cf)
    J = np.eye(a3.shape[1]) - 1.0 / a3.shape[1]
    dl = ln.direct_ln_patch_delta(basis["gamma"], J, B1, c, ln.sigma(a3, basis["ln_eps"]), cfg.DOSE)
    at = lambda rep: iv.patched_logits_at(edit, rows["inputs"], "ln_final_out", rep, policy, "kc_r")  # noqa: E731
    kr2 = float(np.abs(at(u + dl) - at(u)).max())
    return {"KR1": {"pass": kr1 <= 1e-9, "value": kr1}, "KR2": {"pass": kr2 <= 1e-12, "value": kr2}}


def kr3(cal: dict, val: dict, rng: np.random.Generator, draws: int = 200) -> dict:
    """KR3: a carrier fitted on the SHA-phase decoy must not give a lower bound of the radius
    increment for kappa above M on VAL. cal/val: a, canon32, mu1, kappa. Only pass/fail leaves
    the caller unsealed; the value is returned for the sealed file."""
    phi = k4b_scores.sha_phase(cal["canon32"])
    carrier = car.fit_carrier(cal["a"], phi, np.ones(len(phi), bool))
    cc, cv = (car.carrier_coords(carrier, x["a"])["c"] for x in (cal, val))
    D = car.fit_D(cc, cal["mu1"])
    r = [np.linalg.norm(c @ D.T, axis=1)[:, None] for c in (cc, cv)]
    ph = [orc.harmonic_basis(k4b_scores.sha_phase(x["canon32"]), 1) for x in (cal, val)]
    plan, V = prb.make_plan(len(phi)), est.variance_norm(cal["kappa"][:, None])
    mb, mf = (prb.select_and_fit(np.hstack(x), cal["kappa"][:, None], plan)
              for x in ((ph[0],), (ph[0], r[0])))
    lb = est.row_loss(val["kappa"][:, None], prb.clip_unit(prb.predict(mb, ph[1])))
    pf = prb.predict(mf, np.hstack((ph[1], r[1])))
    lf = est.row_loss(val["kappa"][:, None], prb.clip_unit(pf))
    g = est.increment(lb, lf, V)
    bs = np.array([g[idx].mean() for idx in inf.index_stream(len(g), draws, rng)])
    lower = float(g.mean() - 1.645 * bs.std(ddof=1))
    return {"pass": lower <= M, "sealed_value": float(g.mean()), "sealed_lower": lower}
