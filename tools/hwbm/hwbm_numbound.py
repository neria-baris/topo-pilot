"""HWBM run-time a-posteriori rounding-error bounds (ruling R-0294-1; design D 7.1 l.119, 8, 8.1).

NUM-CERT = the J-B1 table + this run-time bound + an executability limit. Every bound uses the
standard model |fl(x o y) - x o y| <= u |x o y| (u = 2^-53) propagated, to first order, through the
arithmetic the code actually performs, on the operands it actually used:
  * a sum of n terms: gamma_n * sum|terms| (gamma_n = n u / (1 - n u), any summation order);
  * a difference: the operands' errors plus u * |result|, the error taken from sum|operands|;
  * a ratio num/den: (err(num) + |theta| err(den)) / |den| + u |theta|;
  * a normaliser V: the relative error err(V)/V carried into every statistic divided by V.
The statistic-level bound eps_run is SAFETY (>= 4) times the first-order bound. The interval uses
eps_used = max(table eps, eps_run). A statistic with eps_run > limit() = M/100 (M the registered
margin, hwbm_config.M_MARGIN) is not executable: its family is INCONCLUSIVE/NUMERICAL (D 8.1).
The building blocks (ridge prediction, projections, row losses, V, LN closed form, logits, softmax,
probability differences, eta Newton) expose their own bound for the component tests.
"""

from __future__ import annotations  # noqa: I001

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_estimands as est
import hwbm_numties as nt
import numpy as np

U = 2.0**-53
SAFETY = 4.0


def gamma(n: int) -> float:
    nu = float(n) * U
    return nu / (1.0 - nu)


def limit() -> float:
    """The executability limit M/100 (M read from the config)."""
    return float(cfg.M_MARGIN) / 100.0


def _2d(x):
    x = np.asarray(x, dtype=np.float64)
    return x[:, None] if x.ndim == 1 else x


# --------------------------------------------------------------------------- building blocks
def predict_err(m, X) -> np.ndarray:
    """Ridge prediction F = ((X - mean)/scale) @ W + b (hwbm_probes.predict), map as given."""
    Xs = np.abs((np.asarray(X, dtype=np.float64) - m.mean) / m.scale)
    W = np.abs(np.asarray(m.W))
    return gamma(W.shape[0] + 3) * (Xs @ W + np.abs(m.b))


def ridge_fit_err(X, Y, m, X_new) -> np.ndarray:
    """|predict(m, X_new) - exact ridge prediction| for the map m = fit_ridge(X, Y, m.lam, std):
    the normal-equation residual r = R - A W, ||A^-1|| <= 1/lam, err(A), err(R) of the centred
    products, then err(b) and the prediction itself."""
    Xs = (np.asarray(X, dtype=np.float64) - m.mean) / m.scale
    Y = _2d(Y)
    n, p = Xs.shape
    xm, ym = Xs.mean(0), Y.mean(0)
    Xc, Yc = Xs - xm, Y - ym
    dXc = 2 * U * np.abs(Xs) + gamma(n) * np.abs(Xs).mean(0) + U * np.abs(Xc)
    dYc = gamma(n) * np.abs(Y).mean(0) + U * np.abs(Yc)
    A, R, W = Xc.T @ Xc + m.lam * np.eye(p), Xc.T @ Yc, _2d(m.W)
    dA = 2 * np.abs(Xc).T @ dXc + gamma(n + 1) * (np.abs(Xc).T @ np.abs(Xc))
    dR = np.abs(Xc).T @ dYc + dXc.T @ np.abs(Yc) + gamma(n) * (np.abs(Xc).T @ np.abs(Yc))
    r = np.abs(R - A @ W) + gamma(p + 1) * (np.abs(A) @ np.abs(W) + np.abs(R))
    dW = (np.linalg.norm(r, axis=0) + np.linalg.norm(dA, 2) * np.linalg.norm(W, axis=0)
          + np.linalg.norm(dR, axis=0)) / m.lam  # column 2-norms
    Xn = np.abs((np.asarray(X_new, dtype=np.float64) - m.mean) / m.scale)
    db = np.linalg.norm(xm) * dW + gamma(p + 1) * (np.abs(xm) @ np.abs(W) + np.abs(ym))
    return np.linalg.norm(Xn, axis=1)[:, None] * dW + db + predict_err(m, X_new)


def linear_err(c, D) -> np.ndarray:
    """F = c @ D^T."""
    c, D = _2d(c), np.asarray(D, dtype=np.float64)
    return gamma(c.shape[1]) * (np.abs(c) @ np.abs(D).T)


def project_err(target: str, F, dF) -> np.ndarray:
    """Error after the projection of the prediction (disk for mu_k, simplex for pi, clip for
    kappa): the projections are 1-Lipschitz, plus their own rounding."""
    F, dF = _2d(F), _2d(dF)
    nrm = np.sqrt(np.sum(dF * dF, axis=1, keepdims=True))
    if target in ("mu1", "mu2", "mu3"):
        return np.broadcast_to(nrm + 4.0 * U, F.shape).copy()
    if target == "pi":
        k = F.shape[1]
        return np.broadcast_to(nrm + 2.0 * gamma(k + 2) * (np.abs(F).sum(1, keepdims=True) + 1.0),
                               F.shape).copy()
    return dF


def row_loss_err(Y, F, dF) -> np.ndarray:
    """l = sum_k (Y_k - F_k)^2 with F carrying the absolute error dF."""
    Y, F, dF = _2d(Y), _2d(F), _2d(dF)
    r = np.abs(Y - F)
    e = dF + U * r
    return np.sum(2.0 * r * e + e * e, axis=1) + gamma(Y.shape[1] + 1) * np.sum(r * r, axis=1)


def variance_norm_err(Y) -> float:
    """hwbm_estimands.variance_norm: sum_j var(Y_j) (mean, centring, squares, sums)."""
    Y = _2d(Y)
    n, k = Y.shape
    m = Y.mean(axis=0)
    dm = gamma(n) * np.abs(Y).mean(axis=0) + U * np.abs(m)
    x = Y - m
    dx = dm + U * np.abs(x)
    var = (x * x).mean(axis=0)
    dvar = (np.sum(2.0 * np.abs(x) * dx + dx * dx, 0) + gamma(n + 1) * np.sum(x * x, 0)) / n
    return float(np.sum(dvar + U * var) + gamma(k) * np.sum(var))


def norm_loss_err(loss, dl, v: float, dv: float = 0.0) -> np.ndarray:
    """Per-row error of loss / V."""
    x = np.asarray(loss) / v
    return np.asarray(dl) / v + U * np.abs(x) + np.abs(x) * dv / v


def increment_err(lb, dlb, lf, dlf, v: float, dv: float = 0.0) -> np.ndarray:
    """Per-row error of (l_base - l_full) / V: from sum|operands|, not from the result."""
    lb, lf = np.asarray(lb), np.asarray(lf)
    x = (lb - lf) / v
    return (dlb + dlf + U * np.abs(lb - lf)) / v + U * np.abs(x) + np.abs(x) * dv / v


def diff_err(x, dx, y, dy) -> np.ndarray:
    return dx + dy + U * (np.abs(x) + np.abs(y))


def prob_diff_err(q_plus, q_minus, dq_plus=0.0, dq_minus=0.0) -> np.ndarray:
    """d = q+ - q- (proportional to u max|q| when the operands carry errors)."""
    d = np.asarray(q_plus) - np.asarray(q_minus)
    return U * np.abs(d) + dq_plus + dq_minus


def dot_rows_err(x, dx, y, dy) -> np.ndarray:
    """Per-row error of sum_k x_k y_k."""
    x, y = np.asarray(x), np.asarray(y)
    k = x.shape[-1]
    return np.sum(np.abs(x) * dy + dx * np.abs(y), -1) + gamma(k + 1) * np.sum(np.abs(x * y), -1)


def ln_bound(a, g, beta, eps) -> dict:
    """hwbm_ln.sigma and ln_out: centring (proportional to u |mean| / sigma), sigma, output."""
    a = _2d(np.atleast_2d(a))
    d = a.shape[1]
    m = a.mean(axis=1, keepdims=True)
    dm = gamma(d) * np.abs(a).mean(axis=1, keepdims=True) + U * np.abs(m)
    c = a - m
    dc = dm + U * np.abs(c)
    s2 = np.mean(c * c, axis=1) + eps
    ds2 = (np.sum(2 * np.abs(c) * dc + dc * dc, 1) + gamma(d + 1) * np.sum(c * c, 1)) / d + U * s2
    s = np.sqrt(s2)
    ds = ds2 / (2.0 * s) + U * s
    g, beta = np.asarray(g, dtype=np.float64), np.asarray(beta, dtype=np.float64)
    y = g * c / s[:, None] + beta
    dy = (np.abs(g) * (dc / s[:, None] + np.abs(c) * (ds / s**2)[:, None])
          + 3 * U * np.abs(g * c / s[:, None]) + U * np.abs(y))
    return {"sigma": s, "d_sigma": ds, "out": y, "d_out": dy}


def logits_bound(a, WU, g, beta, eps) -> np.ndarray:
    """hwbm_ln.closed_form_logits: ln_out(a) @ WU^T."""
    r = ln_bound(a, g, beta, eps)
    W = np.abs(np.asarray(WU, dtype=np.float64))
    return r["d_out"] @ W.T + gamma(W.shape[1]) * (np.abs(r["out"]) @ W.T)


def ln_mediated_bound(Wp, a, a_pm, g, beta, eps) -> np.ndarray:
    """hwbm_ln.ln_mediated_logits: Wp beta + (sigma(a)/sigma(a_pm)) Wp (u - beta)."""
    Wp, beta = np.asarray(Wp, dtype=np.float64), np.asarray(beta, dtype=np.float64)
    r0, r1 = ln_bound(a, g, beta, eps), ln_bound(a_pm, g, beta, eps)
    ratio = r0["sigma"] / r1["sigma"]
    dr = ratio * (r0["d_sigma"] / r0["sigma"] + r1["d_sigma"] / r1["sigma"] + U)
    v = r0["out"] - beta
    dv = r0["d_out"] + U * np.abs(v)
    W = np.abs(Wp)
    w = v @ Wp.T
    dw = dv @ W.T + gamma(Wp.shape[1]) * (np.abs(v) @ W.T)
    t = ratio[:, None] * w
    dt = dr[:, None] * np.abs(w) + ratio[:, None] * dw + U * np.abs(t)
    b0 = Wp @ beta
    return gamma(Wp.shape[1]) * (W @ np.abs(beta)) + dt + U * np.abs(b0 + t)


def softmax_bound(z, dz=0.0) -> np.ndarray:
    """hwbm_ln.softmax with logits carrying the absolute error dz."""
    z = np.asarray(z, dtype=np.float64)
    dz = np.broadcast_to(np.asarray(dz, dtype=np.float64), z.shape)
    zm = z.max(axis=-1, keepdims=True)
    p = np.exp(z - zm)
    p /= p.sum(axis=-1, keepdims=True)
    e = dz + dz.max(axis=-1, keepdims=True) + U * np.abs(z - zm) + 2 * U
    return p * (e + np.sum(p * e, axis=-1, keepdims=True) + gamma(z.shape[-1] + 1))


def eta_bound(eta, target) -> np.ndarray:
    """eta Newton (hwbm_oracle.max_ent_eta): |eta - eta*| <= ||C^-1|| (|m(eta) - t| + err(m)),
    C the moment covariance (the Jacobian) at the returned eta, err(m) the evaluation error."""
    import hwbm_oracle as orc

    eta = np.atleast_2d(np.asarray(eta, dtype=np.float64))
    t = np.asarray(target)
    t = np.column_stack((t.real, t.imag)) if np.iscomplexobj(t) else np.atleast_2d(t)
    mean, cov = orc._eta_fun(eta)
    lg = eta @ orc.U.T
    dlog = gamma(3) * (np.abs(eta) @ np.abs(orc.U).T) + U * np.abs(lg - lg.max(1, keepdims=True))
    dm = np.sqrt(2.0) * (2.0 * dlog.max(axis=1) + gamma(orc.NX + 4))
    res = np.linalg.norm(mean - t, axis=1)
    inv = np.array([np.linalg.norm(np.linalg.pinv(c), 2) for c in cov])
    return SAFETY * inv * (res + dm)


def a_rad_bound(p_plus, p_minus, q_plus, q_minus, mask) -> float:
    """hwbm_intervention.a_rad (sum dp.d / sum d.d over the eligible rows)."""
    m = np.asarray(mask, dtype=bool)
    d = (np.asarray(q_plus) - np.asarray(q_minus))[m]
    dp = (np.asarray(p_plus) - np.asarray(p_minus))[m]
    rows = {"A_rad.num": np.sum(dp * d, 1), "A_rad.den": np.sum(d * d, 1)}
    err = {"A_rad.num": dot_rows_err(dp, U * np.abs(dp), d, U * np.abs(d)),
           "A_rad.den": dot_rows_err(d, U * np.abs(d), d, U * np.abs(d))}
    return SAFETY * _ratio(rows, err, "A_rad", None)[1]


# ------------------------------------------------------------------- per-row errors of Theta
def rows_err(frozen: dict, test_rows: dict, V_err: dict | None = None) -> dict:
    """Per-row absolute errors of hwbm_estimands.row_arrays (same keys), from the frozen maps,
    D, V and the test rows actually used; V_err {target: err(V)} from variance_norm_err."""
    V, tg, c, dV = frozen["V"], test_rows["targets"], test_rows["c"], V_err or {}
    cache: dict = {}

    def loss(target, setname):
        key = (target, setname)
        if key not in cache:
            if setname in ("D", "D_eta"):
                F = np.asarray(c) @ np.asarray(frozen[setname]).T
                dF = linear_err(c, frozen[setname])
            else:
                X = test_rows["sets"][setname]
                F = est._predict(frozen, test_rows, target, setname)
                dF = project_err(target, F, predict_err(frozen["maps"][key], X))
            cache[key] = (est.row_loss(tg[target], F), row_loss_err(tg[target], F, dF))
        return cache[key]

    out, val = {}, {}
    for s in est.ESTIMANDS.values():
        if s.family == "intervention" or s.name == "dE":
            continue
        if s.target not in V or not V[s.target] >= est.V_MIN:
            continue
        v, dv = V[s.target], float(dV.get(s.target, 0.0))
        if s.kind == "normalised_loss":
            lv, dl = loss(s.target, s.full)
            val[s.name], out[s.name] = lv / v, norm_loss_err(lv, dl, v, dv)
        else:
            (lb, eb), (lf, ef) = loss(s.target, s.base), loss(s.target, s.full)
            out[s.name] = increment_err(lb, eb, lf, ef, v, dv)
    if "E1" in out and "E_prec" in out:
        out["dE"] = diff_err(val["E_prec"], out["E_prec"], val["E1"], out["E1"])
    iv = test_rows.get("interv")
    if iv is not None:
        m = np.asarray(iv["mask"], dtype=bool)
        d = np.where(m[:, None], np.nan_to_num(iv["q_plus"] - iv["q_minus"]), 0.0)
        dp = np.nan_to_num(iv["p_plus"] - iv["p_minus"])
        dd = U * np.abs(d)
        out["A_rad.num"] = dot_rows_err(dp, U * np.abs(dp), d, dd)
        out["A_rad.den"] = dot_rows_err(d, dd, d, dd)
        pp = np.nan_to_num(iv["p_pl_plus"] - iv["p_pl_minus"])
        out["A_pl.num"] = dot_rows_err(pp, U * np.abs(pp), d[None], dd[None])
        out.update(nt.fraction_row_errs(iv, SAFETY))  # job 0299: near-tie rows / n
    return out


# ------------------------------------------------------------------------ Theta and O bounds
def _sel(x, idx):
    x = np.asarray(x, dtype=np.float64)
    return x if idx is None else x[..., idx]


def _err(row_err, key, x, idx):
    r = row_err.get(key)
    return np.zeros_like(x) if r is None else _sel(r, idx)


def _ratio(rows, row_err, name, idx) -> tuple:
    num, den = _sel(rows[f"{name}.num"], idx), _sel(rows[f"{name}.den"], idx)
    N, D = float(np.sum(num)), float(np.sum(den))
    if not D > 0:
        return float("nan"), 0.0, D, 0.0
    t = N / D
    dN = float(np.sum(_err(row_err, f"{name}.num", num, idx))) + gamma(num.size) * np.sum(
        np.abs(num))
    dD = float(np.sum(_err(row_err, f"{name}.den", den, idx))) + gamma(den.size) * np.sum(
        np.abs(den))
    return t, float((dN + abs(t) * dD) / abs(D) + U * abs(t)), D, float(dD)


def _mean_bound(x, ex) -> float:
    return float(np.mean(ex) + gamma(x.size) * np.mean(np.abs(x)) + U * abs(np.mean(x)))


def theta_bound(rows: dict, V: dict, idx=None, row_err: dict | None = None,
                V_err: dict | None = None) -> np.ndarray:
    """eps_run of the 28 statistics of hwbm_estimands.theta_from_rows (same rows, V, idx), in
    STAT_ORDER, SAFETY included. row_err: per-row errors (rows_err); V_err: err(V) per target
    for the s.base/s.full layout. A statistic that is nan (not computed) gets 0 here."""
    re, dV, out = row_err or {}, V_err or {}, {}
    th = dict(zip(est.STAT_ORDER, est.theta_from_rows(rows, V, idx)))
    for n, s in est.ESTIMANDS.items():
        t = th[n]
        if n in ("dE", "A_rad_minus_placebo") or not np.isfinite(t):
            out[n] = 0.0
        elif n in rows:
            x = _sel(rows[n], idx)
            out[n] = _mean_bound(x, _err(re, n, x, idx))
        elif f"{n}.base" in rows:
            v = V[s.target] if s.target in V else V[n]
            b, f = _sel(rows[f"{n}.base"], idx), _sel(rows[f"{n}.full"], idx)
            mb, mf = float(np.mean(b)), float(np.mean(f))
            dn = (float(np.mean(_err(re, f"{n}.base", b, idx)) + np.mean(_err(re, f"{n}.full", f,
                  idx))) + gamma(b.size) * float(np.mean(np.abs(b)) + np.mean(np.abs(f)))
                  + U * (abs(mb) + abs(mf)))
            out[n] = dn / abs(v) + 2 * U * abs(t) + abs(t) * float(dV.get(s.target, 0.0)) / abs(v)
        elif f"{n}.num" in rows:
            out[n] = _ratio(rows, re, n, idx)[1]
    for a, b, n in (("E_prec", "E1", "dE"),):
        if np.isfinite(th[n]):
            out[n] = out[a] + out[b] + U * (abs(th[a]) + abs(th[b]))
    if "A_pl.num" in rows and np.isfinite(th["A_rad_minus_placebo"]):
        _t, _e, D, dD = _ratio(rows, re, "A_rad", idx)
        pl = _sel(rows["A_pl.num"], idx)
        ap = pl.sum(axis=-1) / D
        dap = ((np.sum(_err(re, "A_pl.num", pl, idx), -1) + gamma(pl.shape[-1])
                * np.sum(np.abs(pl), -1)) + np.abs(ap) * dD) / D + U * np.abs(ap)
        mean_ap = float(np.mean(ap))
        dmean = float(np.mean(dap)) + gamma(ap.size) * float(np.mean(np.abs(ap))) + U * abs(
            mean_ap)
        out["A_rad_minus_placebo"] = out["A_rad"] + dmean + U * (abs(th["A_rad"]) + abs(mean_ap))
    return SAFETY * np.array([out[n] for n in est.STAT_ORDER], dtype=np.float64)


def theta_o_bound(per: dict, tag, idx=None) -> np.ndarray:
    """eps_run of the stage-O statistics (hwbm_stage_o.theta_o, O_NAMES order), SAFETY included;
    the per-row errors are the "err:<name>" arrays of hwbm_inference.oracle_stage_rows."""
    import hwbm_stage_o as so

    rows, d2, mask = per[tag]
    idx = np.arange(len(d2)) if idx is None else idx
    out = []
    for k in so.O_NAMES[:-1]:
        x = np.asarray(rows[k], dtype=np.float64)[idx]
        ex = np.asarray(rows.get(f"err:{k}", np.zeros_like(rows[k])))[idx]
        out.append(_mean_bound(x, ex))
    x, cnt = np.asarray(d2)[idx], max(int(np.asarray(mask)[idx].sum()), 1)
    ex = np.asarray(rows.get("err:Delta", np.zeros_like(d2)))[idx]
    t = float(x.sum()) / cnt
    out.append(float((np.sum(ex) + gamma(x.size) * np.sum(np.abs(x))) / cnt + U * abs(t)))
    return SAFETY * np.array(out, dtype=np.float64)


# ------------------------------------------------------------------------- eps_used and scope
def scoped_eps(env, names, run: dict | None = None) -> tuple:
    """({name: eps_used}, numerical families). eps_used =
    max(table eps, eps_run). A statistic with no certified table bound (inf.NoBound, job 0293)
    or with eps_run > limit() makes its whole family INCONCLUSIVE/NUMERICAL: every statistic
    of that family gets eps = inf, so no interval or rung of it can support a claim; the other
    families are unchanged."""
    import hwbm_inference as inf

    eps, bad, run = {}, set(), run or {}
    for n in names:
        bare = n.split(":")[-1]
        r = float(run.get(n, 0.0))
        try:
            eps[n] = max(float(env["eps_for"](bare)), r)
        except inf.NoBound:
            eps[n] = float("inf")
            bad.add(est.ESTIMANDS[bare].family)
        if n in over_limit({n: r}):
            bad.add(est.ESTIMANDS[bare].family)
    for n in names:
        if est.ESTIMANDS[n.split(":")[-1]].family in bad:
            eps[n] = float("inf")
    return eps, sorted(bad)


def over_limit(run: dict) -> dict:
    """{name: eps_run} of the statistics that are not executable (eps_run > M/100, or nan)."""
    return {n: float(r) for n, r in (run or {}).items() if not float(r) <= limit()}
