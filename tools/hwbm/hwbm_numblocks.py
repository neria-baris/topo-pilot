"""HWBM building-block a-posteriori bounds (split out of hwbm_numbound for the 400-line rule):
the constants u, SAFETY, gamma_n, and the LN closed form, logits, LN-mediated logits, softmax and
eta Newton bounds (ruling R-0294-1 point 4). See hwbm_numbound for the model.
"""

from __future__ import annotations  # noqa: I001

import hwbm_config as cfg  # first: the sys.path convention  # noqa: F401

# isort: split
import numpy as np

U = 2.0**-53
SAFETY = 4.0


def gamma(n: int) -> float:
    nu = float(n) * U
    return nu / (1.0 - nu)


def _2d(x):
    x = np.asarray(x, dtype=np.float64)
    return x[:, None] if x.ndim == 1 else x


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
