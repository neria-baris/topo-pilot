"""HWBM inference: paired bootstrap, simultaneous bounds, the P1 ladder and sealing
(API_CONTRACT.md section 12; design D section 7).

The bootstrap follows the c1_means.bootstrap_means idiom (one rng.integers(0, n, n) per draw);
ratios are recomputed on every draw by the stat_fn the caller passes.
"""

from __future__ import annotations  # noqa: I001

import hashlib
import json
import math
import warnings
from collections.abc import Callable, Iterator
from pathlib import Path

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_estimands as est
import k4b_stats
import numpy as np
from c1_records import C1GateFailure

SEALED_FILE = "SEALED_VALIDATION.json"
OPENED_FILE = "SEALED_OPENED.json"
NUM_CERT_FILE = "num_cert.json"  # in <store>/stages/JB1/, written by J-B1 (never in the repo)
HWBM_SEALED_KEYS = ("means", "signed_effects", "model_comparisons", "estimate", "theta_hat")
Z80 = 0.8416212335729143  # Phi^-1(0.80)


def index_stream(n: int, draws: int, rng: np.random.Generator) -> Iterator[np.ndarray]:
    for _ in range(int(draws)):
        yield rng.integers(0, n, size=n)


def bootstrap_theta(stat_fn: Callable[[np.ndarray], np.ndarray], n: int, draws: int,
                    rng: np.random.Generator) -> np.ndarray:
    return np.vstack([np.asarray(stat_fn(idx), dtype=np.float64)
                      for idx in index_stream(n, draws, rng)])


def _q(x: np.ndarray, level: float) -> float:
    return float(np.quantile(x, level, method="inverted_cdf"))


def simultaneous_bounds(theta_hat: np.ndarray, boot: np.ndarray, eps: np.ndarray, *,
                        alpha: float) -> dict:
    """theta_hat_j +- (c_alpha se_j + eps_j); c_alpha = (1-alpha) quantile (inverted_cdf) of
    max_j |T_j^b| over the non-excluded coordinates; se_j < 1e-12 (or non-finite) coordinates are
    excluded, get theta_hat +- eps_j and flag SE_ZERO."""
    hat, boot, eps = (np.asarray(x, dtype=np.float64) for x in (theta_hat, boot, eps))
    with np.errstate(invalid="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        se = np.nanstd(boot, axis=0, ddof=1)
    use = np.isfinite(hat) & (se >= 1e-12)
    T = np.abs(boot[:, use] - hat[use]) / se[use]
    c = _q(np.nanmax(T, axis=1), 1.0 - alpha) if use.any() else 0.0
    half = np.where(use, c * np.where(use, se, 0.0), 0.0) + eps
    flag = [None if u else "SE_ZERO" for u in use]
    return {"se": se, "c_alpha": c, "lower": hat - half, "upper": hat + half, "flag": flag}


def centred_val_report(boot_val: np.ndarray, theta_hat_val: np.ndarray) -> dict:
    """Sealed-aware (D 7.3): se_V and the centred 95% max-statistic quantile only; the estimate
    never leaves this function."""
    boot = np.asarray(boot_val, dtype=np.float64)
    hat = np.asarray(theta_hat_val, dtype=np.float64)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        se = np.nanstd(boot, axis=0, ddof=1)
    use = np.isfinite(hat) & (se >= 1e-12)
    T = np.abs(boot[:, use] - hat[use]) / se[use]
    c = _q(np.nanmax(T, axis=1), 0.95) if use.any() else 0.0
    return {"se_V": se, "c_alpha_V": c, "zero_se": [int(i) for i in np.flatnonzero(~use)]}


def _se_n(se_V, N):
    return np.asarray(se_V, dtype=np.float64) * math.sqrt(4096.0 / N)


def projected_halfwidth(se_V, c_alpha_V, eps, N) -> np.ndarray:
    return c_alpha_V * _se_n(se_V, N) + np.asarray(eps, dtype=np.float64)


def projected_power(delta, eps, se_V, c_alpha_V, N) -> np.ndarray:
    """Phi((delta - eps)/se(N) - c_alpha_V); 0 if delta <= eps; 1 for se_V < 1e-12."""
    delta, eps, se = (np.asarray(x, dtype=np.float64) for x in (delta, eps, _se_n(se_V, N)))
    zero = se < 1e-12
    z = (delta - eps) / np.where(zero, 1.0, se) - c_alpha_V
    p = 0.5 * (1.0 + np.vectorize(math.erf)(z / math.sqrt(2.0)))
    return np.where(delta <= eps, 0.0, np.where(zero, 1.0, p))


def delta_for(name: str) -> float:
    """The D 7.3 delta of a statistic (increments 2M, dE M, others by name)."""
    if name in cfg.DELTA and name != "increment":
        return cfg.DELTA[name]
    return cfg.DELTA["increment"]


def rung_rule(families: dict, se_V: dict, c_alpha_V: float, eps: dict, delta: dict,
              M_margin: float, excluded=()) -> dict:
    """N_f = smallest rung at which every statistic of the family has power >= 0.80 and
    half-width <= M (increments, dE) or <= delta_j (others); N* = max N_f over qualified
    families, None if none qualifies. `excluded` (job 0309 F-8): names that carry no claim in
    their world (O gates, design 8.1) are left out of the family's power; a family with none left
    is NOT_APPLICABLE and does not enter N*."""
    per_stat, n_f, skip = {}, {}, set(excluded)
    for fam, names in families.items():
        names = [s for s in names if s not in skip]
        n_f[fam] = "UNDERPOWERED" if names else "NOT_APPLICABLE"
        for N in cfg.TEST_RUNGS:
            ok = True
            for s in names:
                pw = float(projected_power(delta[s], eps[s], se_V[s], c_alpha_V, N))
                hw = float(projected_halfwidth(se_V[s], c_alpha_V, eps[s], N))
                lim = M_margin if est.ESTIMANDS[s.split(":")[-1]].kind == "increment" else delta[s]
                good = pw >= cfg.POWER and hw <= lim
                per_stat.setdefault(s, {})[N] = {"power": pw, "halfwidth": hw, "pass": good}
                ok = ok and good
            if ok and n_f[fam] == "UNDERPOWERED":
                n_f[fam] = N
    done = [v for v in n_f.values() if isinstance(v, int)]
    return {"N_f": n_f, "N_star": max(done) if done else None, "per_stat": per_stat}


# ---------------------------------------------------------------------------------- sealing
def check_unsealed_hwbm(report) -> None:
    """Refuse any sealed key (k4b's and HWBM's) anywhere in an unsealed report."""
    k4b_stats.check_unsealed(report)
    if isinstance(report, dict):
        for k, v in report.items():
            if str(k) in HWBM_SEALED_KEYS:
                raise C1GateFailure("FAIL_TECHNICAL/SEALING", str(k))
            check_unsealed_hwbm(v)
    elif isinstance(report, (list, tuple)):
        for v in report:
            check_unsealed_hwbm(v)


def _num(x):
    if isinstance(x, dict):
        return {str(k): _num(v) for k, v in x.items()}
    return float(x)


def write_sealed_hwbm(out: Path, payload: dict) -> str:
    """Exclusive create of SEALED_VALIDATION.json (a second call raises FileExistsError)."""
    need = ("protocol_sha256", "means", "signed_effects", "model_comparisons")
    if any(k not in payload for k in need):
        raise ValueError(f"sealed payload needs {need}")
    body = {"protocol_sha256": str(payload["protocol_sha256"])}
    body.update({k: _num(payload[k]) for k in need[1:]})
    path = Path(out) / SEALED_FILE
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(body, sort_keys=True) + "\n")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def open_sealed(out: Path, endpoint_done: bool) -> dict:
    """Write SEALED_OPENED.json (exclusive) only after the endpoint result exists."""
    if endpoint_done is not True:
        raise C1GateFailure("INVALID", "sealed file opened before the endpoint was written")
    sealed = Path(out) / SEALED_FILE
    sha = hashlib.sha256(sealed.read_bytes()).hexdigest()
    path = Path(out) / OPENED_FILE
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps({"sealed_sha256": sha}, sort_keys=True) + "\n")
    return {"sealed_sha256": sha, "opened_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


# ------------------------------------------------------------------------------------ NUM-CERT
def load_num_cert(path: Path) -> dict:
    """The NUM-CERT table {"eps": {stat: bound}} written by J-B1; values are never invented."""
    p = Path(path)
    if not p.is_file():
        raise C1GateFailure("INCONCLUSIVE/NUMERICAL", f"NUM-CERT table {p.name} absent")
    return json.loads(p.read_text(encoding="utf-8"))


class NoBound(C1GateFailure):
    """One statistic has no certified (finite) bound: its family only is INCONCLUSIVE/NUMERICAL
    (D 8, 8.1). An absent or tampered table is the plain C1GateFailure and stops the stage."""


def load_p1(store: Path, suffix: str = "") -> dict:
    """E1's p1.json of the attempt <store>/stages/E1[_<suffix>]/, its sha256 checked against that
    attempt's STAGE_COMPLETE record (job 0309 F-9); any absence or mismatch stops E2."""
    d = Path(store) / "stages" / ("E1" + (f"_{suffix}" if suffix else ""))
    bad = "INCONCLUSIVE/AUTHORITY"
    try:
        rec = json.loads((d / "STAGE_COMPLETE.json").read_text(encoding="utf-8"))
        raw = (d / "p1.json").read_bytes()
    except (OSError, ValueError) as exc:
        raise C1GateFailure(bad, f"E1 record or p1.json unreadable: {exc!r}") from exc
    if (rec.get("outputs") or {}).get("p1.json") != hashlib.sha256(raw).hexdigest():
        raise C1GateFailure(bad, "p1.json differs from the E1 stage record")
    return json.loads(raw.decode("utf-8"))


def load_certified(store: Path, suffix: str = "") -> dict:
    """The J-B1 table <store>/stages/JB1[_<suffix>]/num_cert.json (the stage directory of the JB1
    attempt, hwbm_records.stage_dir), its sha256 checked against that attempt's STAGE_COMPLETE
    record (outputs and num_cert_sha256); any absence or mismatch is INCONCLUSIVE/NUMERICAL."""
    d = Path(store) / "stages" / ("JB1" + (f"_{suffix}" if suffix else ""))
    bad = "INCONCLUSIVE/NUMERICAL"
    try:
        rec = json.loads((d / "STAGE_COMPLETE.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise C1GateFailure(bad, f"JB1 stage record unreadable: {exc!r}") from exc
    f = d / NUM_CERT_FILE
    sha = hashlib.sha256(f.read_bytes()).hexdigest() if f.is_file() else None
    want = (rec.get("outputs") or {}).get(NUM_CERT_FILE)
    if sha is None or want != sha or rec.get("num_cert_sha256") != sha:
        raise C1GateFailure(bad, "NUM-CERT table absent or its sha256 differs from the JB1 record")
    return load_num_cert(f)


def eps_for(stat_name: str, ctx: dict) -> float:
    """Certified bound of a statistic; ctx = {"table": the loaded table} (see load_certified)."""
    table = ctx.get("table") if ctx else None
    if table is None:
        raise C1GateFailure("INCONCLUSIVE/NUMERICAL", "NUM-CERT table not loaded")
    eps = table.get("eps", {})
    if stat_name not in eps or not np.isfinite(eps[stat_name]):
        fam = est.ESTIMANDS[stat_name].family if stat_name in est.ESTIMANDS else "unknown"
        raise NoBound("INCONCLUSIVE/NUMERICAL", f"no certified bound for {stat_name} ({fam})")
    return float(eps[stat_name])


# ------------------------------------------------------------------------- stage O statistics
def oracle_rowset(p: dict, canon: np.ndarray) -> dict:
    """Oracle rows of one stage-O role plus the model-free Tier-1 groups (C*) and eta."""
    import hwbm_oracle as orc

    n = len(canon)
    r = orc.oracle_rows(p["T"], p["E"], p["pi"], canon)
    t1 = orc.tier1_phase_free(canon)
    t1[6], t1[8] = np.zeros((n, 1)), orc.harmonic_basis(r["psibar"], 3)
    eta, conv, _ = orc.max_ent_eta(orc.cap_moment(r["mu"][:, 0]))
    if not conv.all():
        raise C1GateFailure("FAIL_TECHNICAL/NUMERICAL", "eta Newton did not converge")
    return dict(r, canon=canon, tier1=t1, eta=eta)


def _o_targets(r: dict) -> dict:
    mk = lambda z: np.column_stack((z.real, z.imag))  # noqa: E731
    return {"mu1": mk(r["mu"][:, 0]), "mu2": mk(r["mu"][:, 1]), "mu3": mk(r["mu"][:, 2]),
            "kappa": r["kappa"][:, None], "eta": r["eta"]}


def _o_sets(r: dict) -> dict:
    import hwbm_oracle as orc
    import hwbm_probes as prb

    cx = {"c": r["mu"][:, :1].real, "r": r["kappa"], "a_perp": r["kappa"][:, None],
          "tier1": r["tier1"], "mu1": r["mu"][:, 0], "psibar": r["psibar"], "kappa": r["kappa"],
          "maxent_mk": {k: orc.maxent_moments(r["eta"], k)[:, k - 1] for k in (2, 3)}}
    return prb.predictor_sets(cx)[0]


def oracle_stage_rows(fit: dict, feas: dict, ref: dict, mask: np.ndarray) -> tuple:
    """Per-row arrays of the stage-O statistics (maps fitted on oracle-fit, scored on oracle-feas):
    Omega_2, Omega_3, S_1..S_3, H_2, H_3, kappa_E and the displacement d2; the per-row
    a-posteriori errors (R-0294-1) under "err:<name>" (read by hwbm_numbound.theta_o_bound)."""
    import hwbm_carrier as car
    import hwbm_numbound as nb
    import hwbm_numties as nt
    import hwbm_probes as prb

    tf, tt = _o_targets(fit), _o_targets(feas)
    sf, st, plan = _o_sets(fit), _o_sets(feas), prb.make_plan(len(fit["canon"]))
    V = {k: est.variance_norm(v) for k, v in tf.items()}
    dV = {k: nb.variance_norm_err(v) for k, v in tf.items()}
    if min(V.values()) < est.V_MIN:
        raise C1GateFailure("INCONCLUSIVE/ORACLE_UNIDENTIFIABLE",
                            f"stage O: target variance below 1e-10 {V}")
    d2 = np.where(mask, np.nan_to_num(np.sum((ref["q_plus"] - ref["q_minus"]) ** 2, axis=1)), 0.0)

    def loss(tg, nm):  # (row loss, its error)
        m = prb.select_and_fit(sf[nm], tf[tg], plan)
        F = prb.predict(m, st[nm])
        return est.row_loss(tt[tg], F), nb.row_loss_err(tt[tg], F, nb.predict_err(m, st[nm]))

    codes = {"cK": lambda r: np.column_stack((np.cos(r["psibar"]), np.sin(r["psibar"]))),
             "cm": lambda r: _o_targets(r)["mu1"], "ce": lambda r: r["eta"]}
    def nloss(tg, X, Dm):  # (row loss / V, its error) for the fixed map X @ Dm^T
        F = X @ Dm.T
        lv, dl = est.row_loss(tt[tg], F), nb.row_loss_err(tt[tg], F, nb.linear_err(X, Dm))
        return lv / V[tg], nb.norm_loss_err(lv, dl, V[tg], dV[tg])

    e1, ep = {}, {}
    for k, f in codes.items():
        Dm, Dn = car.fit_D(f(fit), fit["mu"][:, 0]), car.fit_D_eta(f(fit), fit["eta"])
        e1[k], ep[k] = nloss("mu1", f(feas), Dm), nloss("eta", f(feas), Dn)
    kp, rows = V["kappa"], {}
    for nm, (b, f) in (("Omega_2", ("Cstar", "Cstar_kappa")), ("Omega_3", ("psi", "psi_kappa"))):
        (lb, eb), (lf, ef) = loss("kappa", b), loss("kappa", f)
        rows[nm] = est.increment(lb, lf, kp)
        rows[f"err:{nm}"] = nb.increment_err(lb, eb, lf, ef, kp, dV["kappa"])
    for nm, (x, y) in (("S_1", (e1["cK"], e1["cm"])), ("S_2", (ep["cm"], e1["cm"])),
                       ("S_3", (e1["ce"], ep["ce"]))):
        rows[nm], rows[f"err:{nm}"] = x[0] - y[0], nb.diff_err(x[0], x[1], y[0], y[1])
    rows["kappa_E"] = mask.astype(float)
    rows["err:kappa_E"] = nt.eligibility_band(ref["q_plus"], ref["q_nat"], ref["q_minus"],
                                              feas["kappa"], ref["feasible"])[1] / nb.SAFETY
    for k in (2, 3):
        lv, dl = loss(f"mu{k}", f"B{k}")
        rows[f"H_{k}"] = lv / V[f"mu{k}"]
        rows[f"err:H_{k}"] = nb.norm_loss_err(lv, dl, V[f"mu{k}"], dV[f"mu{k}"])
    rows["err:Delta"] = nb.gamma(ref["q_plus"].shape[1] + 3) * d2
    return rows, d2
