"""HWBM oracle quantities: cell marginal, Fourier moments, max-ent eta, I-projection, polygon cap,
confounds, Tier 2 functionals (API_CONTRACT.md section 4; design D sections 1.2, 5, 6.4).

Verified against the world code (rulings OQ-1, OQ-2, OQ-7 of job 0265):
* OQ-2 indexing: state z = x*12 + y with x the circular cell (coords[:, 0]) and y the axial cell
  (coords[:, 1]); tools/hws/hws_worlds.py:translate_states (z // Hh), hws_oracle.x_marginal
  (reshape(n, W, Hh)); checked numerically against the world's own coordinates.
* OQ-1 seam: a canonical symbol j has circular label j // 6 (labels 0..5) and axial index j % 6
  (tools/c1prime/c1_oracle.py:tau, tools/c2_readout/c2_data.py:y_donor, hws_worlds.merge_columns);
  the label circle wraps between 5 and 0. A hidden cell x covers the centre labels x // 2
  (hws_worlds.centres: centre i at 0.5 + 2i), so the hidden seam edge is x = 11 <-> x = 0.
* OQ-7: the cylinder kernel is T_ij = (1-p)/4 on neighbours with the diagonal absorbing the axial
  boundary (src/topo_pilot/process/transition.py:80-81), so exp(i k theta_x) is an exact
  eigenfunction (residual <= 1e-15 at p = 0.2).
"""

from __future__ import annotations  # noqa: I001

from fractions import Fraction

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import c1_oracle
import hws_oracle
import numpy as np
from c1_records import C1GateFailure

NX = cfg.N_CELLS
THETA = 2.0 * np.pi * np.arange(NX) / NX
U = np.column_stack((np.cos(THETA), np.sin(THETA)))  # [12, 2]
_UNIT12 = np.exp(2j * np.pi * np.arange(NX) / NX)
_UNIT12[[0, 3, 6, 9]] = (1, 1j, -1, -1j)  # exact at the multiples of pi/2
STATE_X = np.arange(cfg.N_STATES) // NX  # circular cell of each state (OQ-2)
STATE_Y = np.arange(cfg.N_STATES) % NX  # axial cell of each state


def cell_marginal(b: np.ndarray) -> np.ndarray:
    b = np.asarray(b, dtype=np.float64)
    if b.ndim != 2 or b.shape[1] != cfg.N_STATES:
        raise ValueError(f"b must be [n,144], got {b.shape}")
    return hws_oracle.x_marginal(b, NX, NX)


def fourier_moments(pi_b: np.ndarray, k_max: int = 6) -> np.ndarray:
    pi_b = np.asarray(pi_b, dtype=np.float64)
    ks = np.arange(1, k_max + 1)
    # exp(i k theta_x) = E[(k x) mod 12] with exact values at the multiples of pi/2, so the k=6
    # entry is exactly real (contract section 4: real to 1e-15)
    return pi_b @ _UNIT12[(np.arange(NX)[:, None] * ks[None, :]) % NX]


def kappa_psibar(mu1: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    mu1 = np.asarray(mu1, dtype=np.complex128)
    kappa = np.abs(mu1)
    psi = np.where(kappa > cfg.TAU0, np.arctan2(mu1.imag, mu1.real), 0.0)
    return kappa, psi


def transition_multiplier(p: float, k: int) -> float:
    n = (1.0 - float(p)) / 4.0
    return 1.0 - 2.0 * n * (1.0 - np.cos(2.0 * np.pi * k / NX))


_COS_EXACT = {0: Fraction(1), 2: Fraction(1, 2), 3: Fraction(0), 4: Fraction(-1, 2),
              6: Fraction(-1), 8: Fraction(-1, 2), 9: Fraction(0), 10: Fraction(1, 2)}


def transition_multiplier_exact(p: Fraction, k: int) -> Fraction:
    if int(k) not in _COS_EXACT:
        raise ValueError(f"cos(2 pi k/12) is not rational for k = {k}")
    n = (1 - Fraction(p)) / 4
    return 1 - 2 * n * (1 - _COS_EXACT[int(k)])


def check_multiplier_against_T(T: np.ndarray, p: float, tol: float = 1e-12) -> dict:
    """O-1: max |T f_k - lambda_k f_k| per k (right action on states)."""
    out = {}
    for k in range(1, 7):
        f = np.exp(1j * k * THETA[STATE_X])
        out[k] = float(np.max(np.abs(T @ f - transition_multiplier(p, k) * f)))
    if max(out.values()) > tol:
        raise C1GateFailure("FAIL_TECHNICAL/ORACLE", f"O-1 eigenfunction residual {out}")
    return out


def polygon_radial(psi: np.ndarray) -> np.ndarray:
    r = np.mod(np.asarray(psi, dtype=np.float64), np.pi / 6.0)
    return np.cos(np.pi / 12.0) / np.cos(r - np.pi / 12.0)


def cap_moment(mu1: np.ndarray) -> np.ndarray:
    mu1 = np.asarray(mu1, dtype=np.complex128)
    kappa, psi = kappa_psibar(mu1)
    safe = np.where(kappa > cfg.TAU0, kappa, 1.0)
    scale = np.where(kappa > cfg.TAU0, np.minimum(1.0, 0.99 * polygon_radial(psi) / safe), 1.0)
    return mu1 * scale


def _damped_newton(fun, target, x0, tol, max_iter, bound=1e3):
    """Per-row damped Newton on fun(x, idx) = target[idx]; fun returns (value[k,2], jac[k,2,2])
    for the rows idx. Backtracking on the residual norm; rows that leave |x| > bound, have a
    singular Jacobian or stall (no decrease after 30 halvings) are abandoned (not converged)."""
    x, tgt = x0.copy(), np.asarray(target, dtype=np.float64)
    n = x.shape[0]
    val, jac = fun(x, np.arange(n))
    res = np.linalg.norm(val - tgt, axis=1)
    iters = np.zeros(n, dtype=np.int64)
    dead = np.zeros(n, dtype=bool)
    for _ in range(max_iter):
        idx = np.flatnonzero((res > tol) & ~dead)
        if idx.size == 0:
            break
        J, r0 = jac[idx].copy(), val[idx] - tgt[idx]
        J[:, 0, 0] += 1e-13  # rank-deficient Jacobians (collinear support) stay solvable
        J[:, 1, 1] += 1e-13
        det = J[:, 0, 0] * J[:, 1, 1] - J[:, 0, 1] * J[:, 1, 0]
        sing = ~(np.abs(det) > 1e-300)
        dsafe = np.where(sing, 1.0, det)
        step = np.column_stack(((J[:, 1, 1] * r0[:, 0] - J[:, 0, 1] * r0[:, 1]) / dsafe,
                                (-J[:, 1, 0] * r0[:, 0] + J[:, 0, 0] * r0[:, 1]) / dsafe))
        t, todo = np.ones(idx.size), np.arange(idx.size)
        xn, vn, jn = np.empty((idx.size, 2)), np.empty((idx.size, 2)), np.empty((idx.size, 2, 2))
        rn = np.full(idx.size, np.inf)
        for _bt in range(30):
            xt = x[idx[todo]] - t[todo, None] * step[todo]
            v, j = fun(xt, idx[todo])
            r = np.linalg.norm(v - tgt[idx[todo]], axis=1)
            xn[todo], vn[todo], jn[todo], rn[todo] = xt, v, j, r
            todo = todo[~(r < res[idx[todo]]) & (res[idx[todo]] > tol)]
            if todo.size == 0:
                break
            t[todo] *= 0.5
        good = (rn < res[idx]) & ~sing
        dead[idx[~good]] = True
        gi = idx[good]
        x[gi], val[gi], jac[gi], res[gi] = xn[good], vn[good], jn[good], rn[good]
        iters[gi] += 1
        dead |= np.abs(x).max(axis=1) > bound
    return x, (res <= tol) & ~dead, iters


def _eta_fun(eta, idx=None):
    logits = eta @ U.T
    p = np.exp(logits - logits.max(axis=1, keepdims=True))
    p /= p.sum(axis=1, keepdims=True)
    mean = p @ U
    second = p @ (U[:, :, None] * U[:, None, :]).reshape(NX, 4)
    cov = second.reshape(-1, 2, 2) - mean[:, :, None] * mean[:, None, :]
    return mean, cov


def max_ent_eta(mu1c: np.ndarray, tol: float = 1e-13, max_iter: int = 200):
    mu1c = np.asarray(mu1c, dtype=np.complex128)
    tgt = np.column_stack((mu1c.real, mu1c.imag))
    return _damped_newton(_eta_fun, tgt, np.zeros_like(tgt), tol, max_iter)


def maxent_moments(eta: np.ndarray, k_max: int) -> np.ndarray:
    logits = np.asarray(eta, dtype=np.float64) @ U.T
    p = np.exp(logits - logits.max(axis=1, keepdims=True))
    p /= p.sum(axis=1, keepdims=True)
    return p @ np.exp(1j * np.outer(THETA, np.arange(1, k_max + 1)))


def _iproj_batch(B: np.ndarray, s: float, tol: float, max_iter: int):
    """b_s = b exp(lam.u(theta_x)) / Z_y(lam) * m_y per axial column y (axial marginal m kept)."""
    n = B.shape[0]
    B3 = B.reshape(n, NX, NX)  # [n, x, y]
    m = B3.sum(axis=1)  # axial marginal [n, y]
    tgt = s * (B3.sum(axis=2) @ U)
    U2 = (U[:, :, None] * U[:, None, :]).reshape(NX, 4)

    def weights(lam, idx):
        lg = lam @ U.T
        w = B3[idx] * np.exp(lg - lg.max(axis=1, keepdims=True))[:, :, None]
        z = w.sum(axis=1, keepdims=True)
        return np.where(z > 0, w / np.where(z > 0, z, 1.0), 0.0)

    def fun(lam, idx):
        w, my = weights(lam, idx), m[idx]  # w: [k, x, y] conditional on y
        wt = w.transpose(0, 2, 1)
        ey, eyy = wt @ U, wt @ U2  # [k, y, 2], [k, y, 4]
        mean = np.einsum("ky,kyc->kc", my, ey)
        second = np.einsum("ky,kyc->kc", my, eyy).reshape(-1, 2, 2)
        outer = np.einsum("ky,kya,kyb->kab", my, ey, ey)
        return mean, second - outer

    lam, conv, iters = _damped_newton(fun, tgt, np.zeros((n, 2)), tol, max_iter)
    allrows = np.arange(n)
    bs = (weights(lam, allrows) * m[:, None, :]).reshape(n, cfg.N_STATES)
    res = np.linalg.norm(fun(lam, allrows)[0] - tgt, axis=1)
    return bs, conv, res, iters


def i_projection(b: np.ndarray, s: float, tol: float = 1e-12, max_iter: int = 200) -> dict:
    b = np.asarray(b, dtype=np.float64).reshape(1, cfg.N_STATES)
    bs, conv, res, iters = _iproj_batch(b, float(s), tol, max_iter)
    ok = bool(conv[0])
    return {"b_s": bs[0] if ok else None, "feasible": ok, "residual": float(res[0]),
            "iterations": int(iters[0])}


def i_projection_rows(B: np.ndarray, s: float, tol: float = 1e-12, max_iter: int = 200):
    """Batched i_projection over rows of B [n,144]: (b_s [n,144], feasible [n], residual [n])."""
    bs, conv, res, _ = _iproj_batch(np.asarray(B, dtype=np.float64), float(s), tol, max_iter)
    return np.where(conv[:, None], bs, np.nan), conv, res


def predictive_rows(b: np.ndarray, T: np.ndarray, E: np.ndarray) -> np.ndarray:
    return hws_oracle.predictive(b, T, E)


def oracle_rows(T, E, pi, canon32: np.ndarray) -> dict:
    res = c1_oracle.run_oracle(T, E, pi, np.asarray(canon32))
    pi_b = cell_marginal(res["b32"])
    mu = fourier_moments(pi_b, 6)
    kappa, psi = kappa_psibar(mu[:, 0])
    return {"b32": res["b32"], "q": res["q"], "pi_b": pi_b, "mu": mu, "kappa": kappa,
            "psibar": psi}


def check_stochastic(q: np.ndarray, ref: np.ndarray | None = None) -> dict:
    """ORC gate: row sums within 1e-12 of 1; reference rows within 2e-12 relative."""
    q = np.asarray(q, dtype=np.float64)
    out = {"row_sum_err": float(np.max(np.abs(q.sum(axis=1) - 1.0))), "ref_rel_err": 0.0}
    if ref is not None:
        r = np.asarray(ref, dtype=np.float64)
        out["ref_rel_err"] = float(np.max(np.abs(q - r) / np.maximum(np.abs(r), 1e-300)))
    if out["row_sum_err"] > 1e-12 or out["ref_rel_err"] > 2e-12:
        raise C1GateFailure("FAIL_TECHNICAL/ORACLE", f"ORC {out}")
    return out


def harmonic_basis(angle: np.ndarray, k_max: int) -> np.ndarray:
    a = np.asarray(angle, dtype=np.float64)
    cols = []
    for k in range(1, k_max + 1):
        cols += [np.cos(k * a), np.sin(k * a)]
    return np.column_stack(cols)


# ------------------------------------------------------------------------------ confounds (D 5)
def _since_last(mask: np.ndarray, cap: int = 32) -> np.ndarray:
    """Steps from the last True along axis 1 (0 at the final position); cap if none."""
    n, L = mask.shape
    last = np.where(mask.any(axis=1), L - 1 - np.argmax(mask[:, ::-1], axis=1), -1)
    return np.where(last >= 0, np.minimum(L - 1 - last, cap), cap).astype(np.float64)


def _onehot(x: np.ndarray, v: int = 36) -> np.ndarray:
    out = np.zeros(x.shape + (v,))
    np.put_along_axis(out, x[..., None], 1.0, axis=-1)
    return out


def _seam_recency(canon32: np.ndarray) -> np.ndarray:
    lab = canon32.astype(np.int64) // 6
    a, b = lab[:, :-1], lab[:, 1:]
    chg = ((a == 5) & (b == 0)) | ((a == 0) & (b == 5))
    full = np.zeros(canon32.shape, dtype=bool)
    full[:, 1:] = chg
    return _since_last(full)


def tier1_phase_free(canon32: np.ndarray) -> dict:
    c = np.asarray(canon32).astype(np.int64)
    if c.ndim != 2 or c.shape[1] != 32:
        raise ValueError(f"canon32 must be [n,32], got {c.shape}")
    oh = _onehot(c)  # [n, 32, 36]
    rec = np.stack([_since_last(c == s) for s in range(36)], axis=1)
    return {1: oh[:, 31], 2: oh[:, 28:32].reshape(len(c), -1), 3: oh.mean(axis=1),
            4: np.concatenate([oh[:, -k:].mean(axis=1) for k in (4, 8, 16)], axis=1),
            5: rec, 7: _seam_recency(c)[:, None]}


def confound_tier1(canon32, a, a0, a_perp, sigma_a, mu_hat) -> dict:
    a, a_perp = np.asarray(a, dtype=np.float64), np.asarray(a_perp, dtype=np.float64)
    n = len(canon32)
    if a.shape[0] != n or a_perp.shape != a.shape or np.shape(sigma_a) != (n,) or \
            np.shape(mu_hat) != (n,):
        raise ValueError("confound_tier1: shape mismatch")
    out = tier1_phase_free(canon32)
    out[6] = np.column_stack((np.linalg.norm(a, axis=1),
                              np.linalg.norm(a - np.asarray(a0), axis=1),
                              np.linalg.norm(a_perp, axis=1), np.asarray(sigma_a)))
    out[8] = harmonic_basis(np.asarray(mu_hat), 3)
    return {g: out[g] for g in range(1, 9)}


# ------------------------------------------------------------------------------- Tier 2 (D 5)
def _seam_matrix(T: np.ndarray) -> np.ndarray:
    return (np.abs(STATE_X[:, None] - STATE_X[None, :]) == NX - 1).astype(np.float64)


def tier2_functionals(T, E, pi, canon32) -> dict:
    """Augmented forward filter: joint expectations of the seam-crossing count and of the age
    since the last crossing (linear recursions); no sampled hidden path."""
    T, E, pi = (np.asarray(x, dtype=np.float64) for x in (T, E, pi))
    tok = np.asarray(canon32).astype(np.int64)
    C = _seam_matrix(T)
    TC, TN = T * C, T * (1.0 - C)
    u = pi[None, :] * E[:, tok[:, 0]].T
    z = u.sum(axis=1, keepdims=True)
    b, cnt, age = u / z, np.zeros_like(u), np.zeros_like(u)
    b31 = b
    for t in range(1, tok.shape[1]):
        b31 = b
        e = E[:, tok[:, t]].T
        u = (b @ T) * e
        z = u.sum(axis=1, keepdims=True)
        cnt, age = ((cnt @ T) + (b @ TC)) * e / z, ((age + b) @ TN) * e / z
        b = u / z
    q31 = (b31 @ T) @ E
    last = tok[:, -1]
    sur = -np.log(q31[np.arange(len(tok)), last])
    ay = b @ STATE_Y.astype(np.float64)
    var = b @ (STATE_Y.astype(np.float64) ** 2) - ay**2
    return {"expected_seam_crossings": cnt.sum(axis=1), "time_since_crossing": age.sum(axis=1),
            "axial_mean": ay, "axial_var": var,
            "joint_entropy_b32": hws_oracle.entropy_rows(b), "last_symbol_surprisal": sur}
