"""HWBM LayerNorm closed form of the final stage and the carrier-annihilating head
(API_CONTRACT.md section 8; design D sections 6.4, 11, RC-1).

J is the centring operator I - 11^T/d; sigma(x) = (mean((Jx)^2) + eps)^(1/2).
"""

from __future__ import annotations  # noqa: I001

import hwbm_config as cfg  # first: the sys.path convention  # noqa: F401

# isort: split
import numpy as np


def _centre(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    return x - x.mean(axis=-1, keepdims=True)


def sigma(x: np.ndarray, eps: float) -> np.ndarray:
    return np.sqrt(np.mean(_centre(x) ** 2, axis=-1) + eps)


def ln_out(a: np.ndarray, gamma: np.ndarray, beta: np.ndarray, eps: float) -> np.ndarray:
    return gamma * _centre(a) / sigma(a, eps)[..., None] + beta


def closed_form_logits(a, WU, gamma, beta, eps) -> np.ndarray:
    """The independent route: ln_out(a) @ WU^T (the unembed has no bias)."""
    return ln_out(a, gamma, beta, eps) @ np.asarray(WU).T


def softmax(z: np.ndarray) -> np.ndarray:
    z = np.asarray(z, dtype=np.float64)
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def relative_agreement(x: np.ndarray, y: np.ndarray) -> float:
    """max|x - y| / max(1, max|y|): the formula of the technical agreement gates."""
    x, y = np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)
    return float(np.max(np.abs(x - y)) / max(1.0, float(np.max(np.abs(y)))))


def annihilating_head(WU: np.ndarray, gamma: np.ndarray, B1: np.ndarray) -> np.ndarray:
    """W' = WU (I - Pi_B), Pi_B the orthogonal projector onto span(diag(gamma) J B1) (KI2b; the
    nd_decoy.head_edit("DNULL1") pattern with Pi_B in place of Pi_S)."""
    WU = np.asarray(WU, dtype=np.float64)
    A = np.asarray(gamma)[:, None] * (np.asarray(B1) - np.asarray(B1).mean(axis=0, keepdims=True))
    U, s, _ = np.linalg.svd(A, full_matrices=False)
    if s.size == 0 or not s[0] > 0:
        return WU.copy()
    Ub = U[:, s > 1e-12 * s[0]]
    return WU - (WU @ Ub) @ Ub.T


def ln_mediated_logits(Wp, a, a_pm, gamma, beta, eps) -> np.ndarray:
    """Wp beta + (sigma(a)/sigma(a_pm)) Wp (u - beta), u = ln_out(a) (KI2b closed form)."""
    Wp = np.asarray(Wp, dtype=np.float64)
    ratio = sigma(a, eps) / sigma(a_pm, eps)
    return Wp @ np.asarray(beta) + ratio[:, None] * ((ln_out(a, gamma, beta, eps) - beta) @ Wp.T)


def direct_ln_patch_delta(gamma, J, B1, c, sigma_a, dose) -> np.ndarray:
    """dose * gamma * (J B1 c) / sigma(a) (KI2c direction at ln_final_out)."""
    jb = (np.asarray(c, dtype=np.float64) @ np.asarray(B1).T) @ np.asarray(J).T
    return dose * np.asarray(gamma) * jb / np.asarray(sigma_a)[:, None]
