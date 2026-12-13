"""HWBM placebo planes: rank-two frames orthogonal to the carrier and the matched-length arms
(API_CONTRACT.md section 7; design D section 6.4, RC-3). The inherited haar_frames is not used.
"""

from __future__ import annotations  # noqa: I001

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import c1_fit
import numpy as np
from c1_records import C1GateFailure

from topo_pilot.contracts import SeedTree


def placebo_frames(B1: np.ndarray, master: int, world_key: str, model_id: str,
                   count: int = cfg.N_PLACEBO) -> np.ndarray:
    """Q_p = qr_pos(Pi_perp G_p), G_p standard normal 128 x 2 from
    SeedTree(master).generator("placebo", "hwbm-v1", world_key, model_id, p), p = 1..count."""
    B1 = np.asarray(B1, dtype=np.float64)
    d = B1.shape[0]
    pi_perp = np.eye(d) - B1 @ np.linalg.solve(B1.T @ B1, B1.T)
    tree = SeedTree(int(master))
    out = np.empty((count, d, 2))
    for p in range(1, count + 1):
        G = tree.generator("placebo", cfg.SCOPE, world_key, str(model_id), p).standard_normal(
            (d, 2))
        M = pi_perp @ G
        s = np.linalg.svd(M, compute_uv=False)
        if not (s[0] > 0 and s[1] / s[0] >= cfg.SIGMA_RATIO_MIN):
            raise C1GateFailure("FAIL_TECHNICAL/NUMERICAL", f"placebo frame {p} rank-deficient")
        out[p - 1] = c1_fit.qr_pos(M)
    return out


def placebo_arms(a: np.ndarray, a0: np.ndarray, B1: np.ndarray, c: np.ndarray, Q: np.ndarray,
                 dose: float) -> dict:
    """a_pm = a +- dose * ||B1 c|| * v / ||v||, v = Q Q^T (a - a0); fallback v := Q[:, 0] when
    ||v|| <= 1e-12 ||a - a0||."""
    a = np.asarray(a, dtype=np.float64)
    d = a - np.asarray(a0)
    v = (d @ Q) @ Q.T
    nv = np.linalg.norm(v, axis=1)
    fb = nv <= 1e-12 * np.linalg.norm(d, axis=1)
    v = np.where(fb[:, None], Q[:, 0][None, :], v)
    nv = np.linalg.norm(v, axis=1)
    length = np.linalg.norm(np.asarray(c) @ np.asarray(B1).T, axis=1)
    delta = (dose * length / nv)[:, None] * v
    return {"plus": a + delta, "minus": a - delta, "fallback": fb}


def fallback_rate(fallback_by_p: np.ndarray) -> float:
    return float(np.max(np.mean(np.asarray(fallback_by_p, dtype=bool), axis=1)))


def placebo_degenerate(rate: float) -> bool:
    return bool(rate > 1.0 / 1000.0)
