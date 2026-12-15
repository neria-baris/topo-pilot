# Damped Newton from TOPO-PILOT 2b2729df, tools/hwbm/hwbm_oracle.py (MIT, (c) 2026 neria-baris).
import numpy as np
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
