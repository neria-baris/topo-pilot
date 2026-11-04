"""HWBM intervention: doses, oracle reference, eligibility, A_rad, entropy agreement, mode
retention, placebo effects, phase arm and the patch wrapper (API_CONTRACT.md section 9; D 6.4).

Row sets are boolean masks on TEST (or VAL) rows.
"""

from __future__ import annotations  # noqa: I001

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import c2_model
import hws_oracle
import hwbm_oracle as orc
import numpy as np
from c1_records import C1GateFailure

NUM = "FAIL_TECHNICAL/NUMERICAL"


def dose_states(a, a0, B1, c, dose: float) -> tuple[np.ndarray, np.ndarray]:
    """a_pm = a +- dose * (c B1^T); asserts B1^+ (a_pm - a0) = (1 +- dose) c and a_perp fixed."""
    a, a0, B1, c = (np.asarray(x, dtype=np.float64) for x in (a, a0, B1, c))
    shift = dose * (c @ B1.T)
    ap, am = a + shift, a - shift
    pin = np.linalg.pinv(B1)
    err = max(float(np.max(np.abs((ap - a0) @ pin.T - (1 + dose) * c), initial=0.0)),
              float(np.max(np.abs((am - a0) @ pin.T - (1 - dose) * c), initial=0.0)))
    perp = lambda x: (x - a0) - ((x - a0) @ pin.T) @ B1.T  # noqa: E731
    err = max(err, float(np.max(np.abs(perp(ap) - perp(a)), initial=0.0)),
              float(np.max(np.abs(perp(am) - perp(a)), initial=0.0)))
    if err > cfg.IDENT_TOL:
        raise C1GateFailure(NUM, f"dose identities violated: {err:.3g}")
    return ap, am


def oracle_reference(b: np.ndarray, T, E, s_plus: float, s_minus: float) -> dict:
    b = np.asarray(b, dtype=np.float64)
    bp, fp, _ = orc.i_projection_rows(b, s_plus)
    bm, fm, _ = orc.i_projection_rows(b, s_minus)
    ok = fp & fm
    qp, qm = np.full((len(b), E.shape[1]), np.nan), np.full((len(b), E.shape[1]), np.nan)
    if ok.any():
        qp[ok] = orc.predictive_rows(bp[ok], T, E)
        qm[ok] = orc.predictive_rows(bm[ok], T, E)
    return {"q_plus": qp, "q_minus": qm, "q_nat": orc.predictive_rows(b, T, E), "feasible": ok}


def _unique_mode(q: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    top = q.max(axis=1)
    return q.argmax(axis=1), (q == top[:, None]).sum(axis=1) == 1


def eligibility(q_plus, q_nat, q_minus, kappa, feasible) -> np.ndarray:
    with np.errstate(invalid="ignore"):
        hp, h0, hm = (hws_oracle.entropy_rows(np.nan_to_num(q)) for q in (q_plus, q_nat, q_minus))
        (ap, up), (a0, u0), (am, um) = (_unique_mode(np.nan_to_num(q))
                                        for q in (q_plus, q_nat, q_minus))
    return (np.asarray(feasible, dtype=bool) & (hp < h0) & (h0 < hm) & up & u0 & um
            & (ap == a0) & (a0 == am) & (np.asarray(kappa) > cfg.TAU0))


def coverage(mask: np.ndarray) -> float:
    return float(np.mean(np.asarray(mask, dtype=bool)))


def a_rad(p_plus, p_minus, q_plus, q_minus, mask) -> float:
    m = np.asarray(mask, dtype=bool)
    d = (np.asarray(q_plus) - np.asarray(q_minus))[m]
    den = float(np.sum(d * d))
    if not den > 0:
        return float("nan")
    return float(np.sum((np.asarray(p_plus)[m] - np.asarray(p_minus)[m]) * d)) / den


def _ent(*ps):
    return [hws_oracle.entropy_rows(np.asarray(p)) for p in ps]


def entropy_agreement(p_plus, p_nat, p_minus, mask) -> float:
    m = np.asarray(mask, dtype=bool)
    hp, h0, hm = _ent(p_plus, p_nat, p_minus)
    return float(np.mean((hp < h0)[m] & (h0 < hm)[m])) if m.any() else float("nan")


def mode_retention(p_plus, p_nat, p_minus, mask) -> float:
    m = np.asarray(mask, dtype=bool)
    ap, a0, am = (np.asarray(p).argmax(axis=1) for p in (p_plus, p_nat, p_minus))
    return float(np.mean(((am == a0) & (a0 == ap))[m])) if m.any() else float("nan")


def placebo_effects(p_pl_plus, p_pl_minus, d, mask) -> np.ndarray:
    """A_p for p = 1..32 on the primary E; d = q_plus - q_minus [n, 36]."""
    m = np.asarray(mask, dtype=bool)
    dm = np.asarray(d)[m]
    den = float(np.sum(dm * dm))
    num = np.einsum("pnk,nk->p", np.asarray(p_pl_plus)[:, m] - np.asarray(p_pl_minus)[:, m], dm)
    return num / den if den > 0 else np.full(num.shape, np.nan)


def phase_arm(a, a0, B1, c, dose: float) -> tuple[np.ndarray, np.ndarray]:
    """Report-only: rotate c by t = 2 arcsin(dose/2) (chord = dose * |c|); returns the states
    (a_plus, a_minus) with c_pm = R(+-t) c, a_perp fixed."""
    t = 2.0 * np.arcsin(dose / 2.0)
    c = np.asarray(c, dtype=np.float64)
    ct, st = np.cos(t), np.sin(t)
    cp = np.column_stack((ct * c[:, 0] - st * c[:, 1], st * c[:, 0] + ct * c[:, 1]))
    cm = np.column_stack((ct * c[:, 0] + st * c[:, 1], -st * c[:, 0] + ct * c[:, 1]))
    a = np.asarray(a, dtype=np.float64)
    return a + (cp - c) @ np.asarray(B1).T, a + (cm - c) @ np.asarray(B1).T


def patched_logits_at(model64, inputs, site, rep, policy, kind) -> np.ndarray:
    rep = np.asarray(rep, dtype=np.float64)
    if rep.ndim != 2 or rep.shape[1] != cfg.D_MODEL or not np.all(np.isfinite(rep)):
        raise C1GateFailure(NUM, f"patch representation at {site}: bad shape or non-finite")
    out = c2_model.patched_logits(model64, inputs, site, rep, policy, kind)
    if not np.all(np.isfinite(out)):
        raise C1GateFailure(NUM, f"non-finite patched logits at {site} ({kind})")
    return out
