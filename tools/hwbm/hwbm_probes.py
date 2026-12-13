"""HWBM probes: contiguous CAL folds, ridge with CV over the registered grid, projections of the
predictions and the predictor-set assembly (API_CONTRACT.md section 6; design D section 4).

Standardisation is the CAL population mean/sd (x4f_scores.standardizer, ddof=0, ruling OQ-8) for
every fold and every nested comparison; the ridge solve is the RidgeProbe._solve form with an
unpenalised intercept. A FoldPlan is built once per model and passed to every call.
"""

from __future__ import annotations  # noqa: I001

import dataclasses

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import numpy as np
from hwbm_oracle import harmonic_basis

from topo_pilot.analysis import x4f_scores


def contiguous_folds(n: int, k: int = cfg.N_FOLDS) -> list[tuple[np.ndarray, np.ndarray]]:
    if n < k:
        raise ValueError(f"need n >= k, got n={n}, k={k}")
    held = np.array_split(np.arange(n), k)
    return [(np.concatenate([h for j, h in enumerate(held) if j != i]), held[i])
            for i in range(k)]


@dataclasses.dataclass(frozen=True)
class FoldPlan:
    folds: tuple
    grid: tuple


def make_plan(n: int, *, grid: tuple = cfg.RIDGE_GRID, k: int = cfg.N_FOLDS) -> FoldPlan:
    return FoldPlan(tuple(contiguous_folds(n, k)), tuple(float(g) for g in grid))


@dataclasses.dataclass(frozen=True)
class RidgeMap:
    mean: np.ndarray
    scale: np.ndarray
    W: np.ndarray
    b: np.ndarray
    lam: float


def _std(X: np.ndarray, std: tuple) -> np.ndarray:
    return (np.asarray(X, dtype=np.float64) - std[0]) / std[1]


def fit_ridge(X: np.ndarray, Y: np.ndarray, lam: float, std: tuple) -> RidgeMap:
    sd = np.asarray(std[1], dtype=np.float64)
    std = (std[0], np.where(sd <= 1e-12, 1.0, sd))  # contract: sd <= 1e-12 gives scale 1
    Xs = _std(X, std)
    Y = np.asarray(Y, dtype=np.float64)
    xm, ym = Xs.mean(axis=0), Y.mean(axis=0)
    Xc, Yc = Xs - xm, Y - ym
    W = np.linalg.solve(Xc.T @ Xc + lam * np.eye(Xc.shape[1]), Xc.T @ Yc)
    return RidgeMap(std[0], std[1], W, ym - xm @ W, float(lam))


def predict(m: RidgeMap, X: np.ndarray) -> np.ndarray:
    return ((np.asarray(X, dtype=np.float64) - m.mean) / m.scale) @ m.W + m.b


def select_and_fit(X_cal: np.ndarray, Y_cal: np.ndarray, plan: FoldPlan) -> RidgeMap:
    """lam by the mean held-fold squared error (sum over outputs, mean over rows); ties go to
    the smaller lam; the final map is refitted on all CAL rows."""
    X, Y = np.asarray(X_cal, dtype=np.float64), np.asarray(Y_cal, dtype=np.float64)
    if Y.ndim == 1:
        Y = Y[:, None]
    std = x4f_scores.standardizer(X)
    Xs = _std(X, std)
    err = np.zeros(len(plan.grid))
    for tr, ho in plan.folds:
        xm, ym = Xs[tr].mean(axis=0), Y[tr].mean(axis=0)
        Xc, Yc = Xs[tr] - xm, Y[tr] - ym
        w, V = np.linalg.eigh(Xc.T @ Xc)
        rhs = V.T @ (Xc.T @ Yc)
        for i, lam in enumerate(plan.grid):
            W = V @ (rhs / (np.maximum(w, 0.0) + lam)[:, None])
            pred = (Xs[ho] - xm) @ W + ym
            err[i] += float(np.mean(np.sum((Y[ho] - pred) ** 2, axis=1))) / len(plan.folds)
    best = int(np.argmin(err))  # argmin returns the first (smallest-lam) minimum
    return fit_ridge(X, Y, plan.grid[best], std)


def project_disk(m: np.ndarray) -> np.ndarray:
    m = np.asarray(m, dtype=np.complex128)
    mod = np.abs(m)
    return np.where(mod > 1.0, m / np.where(mod > 0, mod, 1.0), m)


def project_simplex(p: np.ndarray) -> np.ndarray:
    p = np.asarray(p, dtype=np.float64)
    u = -np.sort(-p, axis=1)
    css = np.cumsum(u, axis=1) - 1.0
    k = np.arange(1, p.shape[1] + 1)
    rho = (u - css / k > 0).sum(axis=1)
    theta = css[np.arange(len(p)), rho - 1] / rho
    return np.maximum(p - theta[:, None], 0.0)


def clip_unit(x: np.ndarray) -> np.ndarray:
    return np.clip(np.asarray(x, dtype=np.float64), 0.0, 1.0)


def _poly3(mu1: np.ndarray) -> np.ndarray:
    x, y = mu1.real, mu1.imag
    return np.column_stack([x**i * y**j for i in range(4) for j in range(4 - i)
                            if i + j >= 1])


def predictor_sets(cx: dict) -> tuple[dict, dict]:
    """Pure column assembly. cx keys: c [n,2], r [n], a_perp, n_coord, tier1 {1..8}, tier2
    {name: [n]}, optionally mu1 (complex, exact), maxent_mk {k: complex}, psibar, kappa.
    Returns (sets, colmap) with colmap[name] = [(label, start, stop), ...]."""
    sets, cmap = {}, {}

    def add(name, parts):
        cols, start, mp = [], 0, []
        for label, arr in parts:
            arr = np.asarray(arr, dtype=np.float64)
            arr = arr[:, None] if arr.ndim == 1 else arr
            cols.append(arr)
            mp.append((label, start, start + arr.shape[1]))
            start += arr.shape[1]
        sets[name], cmap[name] = np.hstack(cols), mp

    c, r, ap = cx["c"], cx["r"], cx["a_perp"]
    t1 = cx["tier1"]
    cgroups = lambda skip=(): [(f"g{g}", t1[g]) for g in range(1, 9) if g not in skip]  # noqa: E731
    t2 = [(f"t2_{k}", v) for k, v in sorted(cx.get("tier2", {}).items())]
    add("c", [("c", c)])
    add("c_r", [("c", c), ("r", r)])
    add("a_perp", [("a_perp", ap)])
    add("c_a_perp", [("c", c), ("a_perp", ap)])
    if "n_coord" in cx:
        add("c_n", [("c", c), ("n", cx["n_coord"])])
    add("phase", [("g8", t1[8])])
    add("phase_r", [("g8", t1[8]), ("r", r)])
    add("C", cgroups())
    add("C_r", cgroups() + [("r", r)])
    add("C_r_a_perp", cgroups() + [("r", r), ("a_perp", ap)])
    if t2:
        add("C_T2", cgroups() + t2)
        add("C_T2_r", cgroups() + t2 + [("r", r)])
    for g in range(1, 8):
        add(f"C_minus_{g}", cgroups((g,)))
    if "mu1" in cx:
        mu1 = np.asarray(cx["mu1"], dtype=np.complex128)
        for k, mk in sorted(cx.get("maxent_mk", {}).items()):
            base = [("mu1", np.column_stack((mu1.real, mu1.imag))), ("poly3", _poly3(mu1)),
                    ("maxent", np.column_stack((mk.real, mk.imag)))] + cgroups()
            add(f"B{k}", base)
            add(f"B{k}_c", base + [("c", c)])
            if "n_coord" in cx:
                add(f"B{k}_n", base + [("n", cx["n_coord"])])
            add(f"B{k}_a_perp", base + [("a_perp", ap)])
    if "psibar" in cx and "kappa" in cx:  # stage O, model-free C* (groups 1-5, 7)
        star = [(f"g{g}", t1[g]) for g in (1, 2, 3, 4, 5, 7)]
        ph = ("psi", harmonic_basis(cx["psibar"], 3))
        add("Cstar", star + [ph])
        add("Cstar_kappa", star + [ph, ("kappa", cx["kappa"])])
        add("psi", [ph])
        add("psi_kappa", [ph, ("kappa", cx["kappa"])])
    return sets, cmap


def rff_features(X_std: np.ndarray, omega: np.ndarray, b: np.ndarray) -> np.ndarray:
    return x4f_scores.rbf_features(X_std, omega, b)
