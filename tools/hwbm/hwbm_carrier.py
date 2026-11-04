"""HWBM carrier: the two-dimensional chart-phase carrier, its coordinates, the moment maps D and
D_eta, the secondary C2 code and the chart agreement (API_CONTRACT.md section 5; design D section 4).

Everything here is a function of activations, the frozen gauged phase and (for D) CAL oracle
moments passed in; no row or symbol origin and no oracle label enters the carrier itself.
"""

from __future__ import annotations  # noqa: I001

import dataclasses

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import c1_fit
import c2_code
import c2_model
import numpy as np
from c1_records import C1GateFailure

UNID = "INCONCLUSIVE/CARRIER_UNIDENTIFIABLE"
UNAV = "INCONCLUSIVE/CARRIER_UNAVAILABLE"


@dataclasses.dataclass(frozen=True)
class Carrier:
    a0: np.ndarray
    B: np.ndarray
    B1: np.ndarray
    B1_pinv: np.ndarray
    N: np.ndarray
    N_pinv: np.ndarray
    cond_B1: float
    sigma_ratio_B1: float


def _design(phi: np.ndarray) -> np.ndarray:
    phi = np.asarray(phi, dtype=np.float64)
    cols = [np.ones_like(phi)]
    for k in (1, 2, 3):
        cols += [np.cos(k * phi), np.sin(k * phi)]
    return np.column_stack(cols)


def fit_carrier(a: np.ndarray, phi: np.ndarray, supported: np.ndarray) -> Carrier:
    sup = np.asarray(supported, dtype=bool)
    a = np.asarray(a, dtype=np.float64)
    X = _design(np.asarray(phi)[sup])
    coef, _, rank, _ = np.linalg.lstsq(X, a[sup], rcond=None)
    a0, B = coef[0], coef[1:].T  # [128], [128, 6]
    B1 = B[:, :2]
    sv = np.linalg.svd(B1, compute_uv=False)
    cond = float(sv[0] / sv[-1]) if sv[-1] > 0 else float("inf")
    ratio = float(sv[-1] / sv[0]) if sv[0] > 0 else 0.0
    if rank < 7 or np.linalg.matrix_rank(B) < 6 or not cond <= cfg.COND_MAX \
            or ratio < cfg.SIGMA_RATIO_MIN:
        raise C1GateFailure(UNID, f"carrier rank {rank}, cond(B1) {cond:.3g}, ratio {ratio:.3g}")
    B1p = np.linalg.pinv(B1)
    resid = B[:, 2:] - B1 @ (B1p @ B[:, 2:])  # harmonic 2,3 loadings orthogonal to B1
    U, s, _ = np.linalg.svd(resid, full_matrices=False)
    N = U[:, s > 1e-12 * s[0]] if s[0] > 0 else U[:, :0]
    return Carrier(a0, B, B1, B1p, N, N.T.copy(), cond, ratio)


def carrier_coords(carrier: Carrier, a: np.ndarray) -> dict:
    d = np.asarray(a, dtype=np.float64) - carrier.a0
    c = d @ carrier.B1_pinv.T
    a_par = c @ carrier.B1.T
    a_perp = d - a_par
    P = carrier.B1 @ carrier.B1_pinv
    errs = {"orth": float(np.max(np.abs(a_perp @ carrier.B1))) if len(d) else 0.0,
            "sum": float(np.max(np.abs(a_par + a_perp - d))) if len(d) else 0.0,
            "idem": float(np.max(np.abs(P @ P - P))), "sym": float(np.max(np.abs(P - P.T)))}
    if max(errs.values()) > cfg.IDENT_TOL:
        raise C1GateFailure(UNID, f"carrier identities {errs}")
    return {"c": c, "a_par": a_par, "a_perp": a_perp, "n": d @ carrier.N_pinv.T}


def _map(c_cal: np.ndarray, y: np.ndarray) -> np.ndarray:
    coef = np.linalg.lstsq(np.asarray(c_cal, dtype=np.float64), y, rcond=None)[0]
    D = coef.T
    sv = np.linalg.svd(D, compute_uv=False)
    if not (sv[-1] > 0 and sv[0] / sv[-1] <= cfg.COND_MAX):
        raise C1GateFailure(UNID, f"cond(D) = {sv[0] / sv[-1] if sv[-1] > 0 else np.inf:.3g}")
    return D


def fit_D(c_cal: np.ndarray, mu1_cal: np.ndarray) -> np.ndarray:
    mu = np.asarray(mu1_cal, dtype=np.complex128)
    return _map(c_cal, np.column_stack((mu.real, mu.imag)))


def fit_D_eta(c_cal: np.ndarray, eta_cal: np.ndarray) -> np.ndarray:
    return _map(c_cal, np.asarray(eta_cal, dtype=np.float64))


def moment_estimate(D: np.ndarray, c: np.ndarray, zmed_cal: float):
    zz = np.asarray(c, dtype=np.float64) @ np.asarray(D).T
    z = zz[:, 0] + 1j * zz[:, 1]
    r = np.abs(z)
    mu_hat = np.where(r > cfg.TAU0 * zmed_cal, np.arctan2(zz[:, 1], zz[:, 0]), 0.0)
    return z, mu_hat, r


# ---------------------------------------------------------------- secondary C2 code (report-only)
@dataclasses.dataclass(frozen=True)
class SecondaryCode:
    alpha: np.ndarray
    L_B: np.ndarray
    P_S: np.ndarray
    z_mean: np.ndarray
    z_sd: np.ndarray
    basis: dict


def fit_secondary_code(u_cal, w32_cal, nuis_cal, phi_cal, basis: dict) -> SecondaryCode:
    """The C2 recipe (FWL of the readout coordinates on [w32, nuisance, harmonics 1-3 of phi],
    Ledoit-Wolf GLS with P_S Gamma = 0) refitted on CAL at ln_final_out."""
    Y = c2_model.readout_coords(u_cal, basis)
    zm, zs = c1_fit.standardise_nuisance(nuis_cal)
    zt = (np.asarray(nuis_cal, dtype=np.float64) - zm) / zs
    fit = c2_code.fwl(Y, w32_cal, zt, c2_code.harmonics(phi_cal, 3))
    if c2_code.f1_fwl(fit) != "PASS":
        raise C1GateFailure(UNAV, "secondary code FWL design degenerate")
    Sigma = c2_code.ledoit_wolf(fit["resid"])
    if not c2_code.lw_ok(Sigma):
        raise C1GateFailure(UNAV, "secondary code Ledoit-Wolf covariance degenerate")
    g = c2_code.gls(fit["Gamma"], fit["B"], Sigma)
    if g["status"] != "PASS":
        raise C1GateFailure(UNAV, "secondary code GLS degenerate")
    return SecondaryCode(fit["alpha"], g["L_B"], g["P_S"], zm, zs, basis)


def secondary_coords(code: SecondaryCode, u, w32, nuis=None) -> dict:
    Y = c2_model.readout_coords(u, code.basis)
    pair = c2_code.code_pair(Y, code.alpha, w32, code.L_B)
    ycent = Y - code.alpha[np.asarray(w32, dtype=np.int64)]
    return {"c": pair[:, :2], "a_perp": ycent - ycent @ code.P_S.T}


# ------------------------------------------------------------------------------ chart agreement
def _wrap(x: np.ndarray) -> np.ndarray:
    return np.mod(np.asarray(x, dtype=np.float64) + np.pi, 2.0 * np.pi) - np.pi


def fit_gauge(c_cal: np.ndarray, phi_cal: np.ndarray, supported: np.ndarray) -> dict:
    """Orthogonal gauge g(psi) = sign * psi + offset maximising the CFID statistic on CAL."""
    sup = np.asarray(supported, dtype=bool)
    ang = np.arctan2(c_cal[sup, 1], c_cal[sup, 0])
    best = None
    for sign in (1, -1):
        s = np.sum(np.exp(1j * (np.asarray(phi_cal)[sup] - sign * ang)))
        val = float(np.abs(s)) / max(int(sup.sum()), 1)
        if best is None or val > best[0]:
            best = (val, sign, float(np.angle(s)))
    return {"sign": best[1], "offset": best[2]}


def chart_agreement(c: np.ndarray, phi_val: np.ndarray, supported: np.ndarray,
                    gauge: dict) -> float:
    """CFID statistic (ruling OQ-3, job 0265): A = mean over supported VAL rows of
    cos(wrap(g(arg c) - phi)), g = sign * arg c + offset, the gauge fitted on CAL (fit_gauge);
    the gate passes iff A >= cfg.CFID_MIN (0.80)."""
    sup = np.asarray(supported, dtype=bool)
    ang = np.arctan2(c[sup, 1], c[sup, 0])
    d = _wrap(gauge["sign"] * ang + gauge["offset"] - np.asarray(phi_val)[sup])
    return float(np.mean(np.cos(d)))


# ------------------------------------------------------------------------------------ row sets
def model_rowset(orc_rows: dict, tier2: dict, canon32, md: dict, carrier: Carrier,
                 sigma_a: np.ndarray) -> dict:
    """The arrays one (model, role) contributes to the estimands: carrier coordinates, Tier-1
    groups 1-7 (group 8 comes from the fitted D), Tier-2 functionals and the oracle targets."""
    import hwbm_oracle as orc

    a = np.asarray(md["a"], dtype=np.float64)
    cc = carrier_coords(carrier, a)
    t1 = orc.tier1_phase_free(canon32)
    t1[6] = np.column_stack((np.linalg.norm(a, axis=1), np.linalg.norm(a - carrier.a0, axis=1),
                             np.linalg.norm(cc["a_perp"], axis=1), np.asarray(sigma_a)))
    mu = orc_rows["mu"]
    eta, conv, _ = orc.max_ent_eta(orc.cap_moment(mu[:, 0]))
    if not conv.all():
        raise C1GateFailure("FAIL_TECHNICAL/NUMERICAL", "eta Newton did not converge")
    return {"c": cc["c"], "a_perp": cc["a_perp"], "n_coord": cc["n"], "tier1": t1,
            "tier2": tier2, "mu1": mu[:, 0], "mu2": mu[:, 1], "mu3": mu[:, 2], "eta": eta,
            "pi": orc_rows["pi_b"], "kappa": orc_rows["kappa"], "a": a, "mu_all": mu}
