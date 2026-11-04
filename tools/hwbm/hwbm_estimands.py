"""HWBM estimands: per-row losses and the 28-statistic vector Theta (API_CONTRACT.md section 11;
design D section 6).

Row layout. For each statistic `s` the row dictionary holds either
  * `s`                      per-row values whose mean is the estimate (loss statistics already
                             divided by the CAL normaliser), or
  * `s.base` and `s.full`    raw per-row losses (estimate = (mean base - mean full) / V[target]), or
  * `s.num` and `s.den`      ratio statistics (estimate = sum num / sum den over the rows used).
A_rad_minus_placebo uses `A_pl.num` of shape [32, n] and `A_rad.den`. V maps a target name to its
CAL variance; V < 1e-10 marks the target UNIDENTIFIABLE and its statistics evaluate to nan.
"""

from __future__ import annotations  # noqa: I001

import dataclasses

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_probes as prb
import numpy as np
from c1_records import C1GateFailure

V_MIN = 1e-10


@dataclasses.dataclass(frozen=True)
class EstimandSpec:
    name: str
    family: str
    kind: str  # normalised_loss | increment | ratio | fraction
    target: str | None
    base: str | None  # predictor set of the baseline (None for fixed-map / intervention)
    full: str | None
    bound: str  # decision bound: "upper" | "lower" | "both"


def _inc(name, family, target, base, full, bound="lower"):
    return EstimandSpec(name, family, "increment", target, base, full, bound)


def _build() -> dict:
    sp = [EstimandSpec("E1", "representation", "normalised_loss", "mu1", None, "D", "upper"),
          EstimandSpec("E_prec", "representation", "normalised_loss", "eta", None, "D_eta",
                       "upper"),
          EstimandSpec("dE", "representation", "increment", "eta", "E_prec", "E1", "both"),
          _inc("G_R", "representation", "kappa", "phase", "phase_r"),
          _inc("G_RC", "representation", "kappa", "C", "C_r"),
          _inc("G_RC_T2", "representation", "kappa", "C_T2", "C_T2_r"),
          _inc("I_C", "confound", "r", "phase", "C")]
    sp += [_inc(f"I_{g}", "confound", "r", f"C_minus_{g}", "C") for g in range(1, 8)]
    sp += [_inc("G_perp_R", "nontriviality", "kappa", "C_r", "C_r_a_perp"),
           _inc("G_perp_pi", "nontriviality", "pi", "c", "c_a_perp"),
           _inc("G_c_pi", "nontriviality", "pi", "a_perp", "c_a_perp")]
    for k in (2, 3):
        for tag, suffix in (("S", "c"), ("N", "n"), ("perp", "a_perp")):
            sp.append(_inc(f"G_{k}_{tag}", f"harmonic{k}", f"mu{k}", f"B{k}", f"B{k}_{suffix}"))
    sp += [EstimandSpec("A_rad", "intervention", "ratio", None, None, None, "lower"),
           EstimandSpec("A_rad_minus_placebo", "intervention", "ratio", None, None, None, "lower"),
           EstimandSpec("entropy_agreement", "intervention", "fraction", None, None, None, "lower"),
           EstimandSpec("mode_retention", "intervention", "fraction", None, None, None, "lower"),
           EstimandSpec("coverage", "intervention", "fraction", None, None, None, "lower")]
    return {s.name: s for s in sp}


ESTIMANDS: dict[str, EstimandSpec] = _build()
STAT_ORDER: tuple = tuple(ESTIMANDS)
FAMILIES: dict[str, list] = {}
for _s in ESTIMANDS.values():
    FAMILIES.setdefault(_s.family, []).append(_s.name)

_PROJ = {"mu1": prb.project_disk, "mu2": prb.project_disk, "mu3": prb.project_disk}


def row_loss(Y: np.ndarray, F: np.ndarray) -> np.ndarray:
    Y, F = np.asarray(Y, dtype=np.float64), np.asarray(F, dtype=np.float64)
    if Y.ndim == 1:
        Y, F = Y[:, None], F[:, None]
    return np.sum((Y - F) ** 2, axis=1)


def variance_norm(Y_cal: np.ndarray) -> float:
    Y = np.asarray(Y_cal, dtype=np.float64)
    if Y.ndim != 2:
        raise ValueError("variance_norm needs a 2-D array")
    return float(np.sum(Y.var(axis=0, ddof=0)))


def increment(l_base: np.ndarray, l_full: np.ndarray, V: float) -> np.ndarray:
    return (np.asarray(l_base) - np.asarray(l_full)) / V


def unidentifiable(V: dict) -> set:
    """Statistic names whose normaliser V[target] < 1e-10 (not computed)."""
    return {s.name for s in ESTIMANDS.values() if s.target in V and not V[s.target] >= V_MIN}


def _complex_to_real(z):
    z = np.asarray(z)
    return np.column_stack((z.real, z.imag)) if np.iscomplexobj(z) else z


def _predict(frozen: dict, rows: dict, target: str, setname: str) -> np.ndarray:
    m = frozen["maps"][(target, setname)]
    pred = prb.predict(m, rows["sets"][setname])
    if target in _PROJ:
        z = _PROJ[target](pred[:, 0] + 1j * pred[:, 1])
        return np.column_stack((z.real, z.imag))
    if target == "pi":
        return prb.project_simplex(pred)
    if target == "kappa":
        return prb.clip_unit(pred)
    return pred


def row_arrays(model_frozen: dict, test_rows: dict) -> dict:
    """Per-row arrays from which every statistic is a function of means. model_frozen:
    {"maps": {(target, set): RidgeMap}, "D", "D_eta", "V": {target: V}}; test_rows: {"sets",
    "c", "targets": {name: [n,k]}, "interv": {"p_plus","p_nat","p_minus","q_plus","q_minus",
    "mask","p_pl_plus","p_pl_minus"}}."""
    V, tg, c = model_frozen["V"], test_rows["targets"], np.asarray(test_rows["c"])
    cache: dict = {}

    def loss(target, setname):
        key = (target, setname)
        if key not in cache:
            if setname in ("D", "D_eta"):
                F = c @ np.asarray(model_frozen[setname]).T
            else:
                F = _predict(model_frozen, test_rows, target, setname)
            cache[key] = row_loss(tg[target], F)
        return cache[key]

    out: dict = {}
    for s in ESTIMANDS.values():
        if s.family == "intervention" or s.name == "dE":
            continue
        if s.target not in V or not V[s.target] >= V_MIN:
            continue
        if s.kind == "normalised_loss":
            out[s.name] = loss(s.target, s.full) / V[s.target]
        else:
            out[s.name] = increment(loss(s.target, s.base), loss(s.target, s.full), V[s.target])
    if "E1" in out and "E_prec" in out:
        out["dE"] = out["E_prec"] - out["E1"]
    iv = test_rows.get("interv")
    if iv is not None:
        m = np.asarray(iv["mask"], dtype=bool)
        d = np.where(m[:, None], np.nan_to_num(iv["q_plus"] - iv["q_minus"]), 0.0)
        dp = np.nan_to_num(iv["p_plus"] - iv["p_minus"])
        out["A_rad.num"], out["A_rad.den"] = np.sum(dp * d, axis=1), np.sum(d * d, axis=1)
        pp = np.nan_to_num(iv["p_pl_plus"] - iv["p_pl_minus"])
        out["A_pl.num"] = np.einsum("pnk,nk->pn", pp, d)
        ent = lambda p: -np.sum(np.where(p > 0, p * np.log(np.where(p > 0, p, 1.0)), 0.0), 1)  # noqa: E731
        hp, h0, hm = (ent(np.asarray(iv[k])) for k in ("p_plus", "p_nat", "p_minus"))
        ap, a0, am = (np.asarray(iv[k]).argmax(axis=1) for k in ("p_plus", "p_nat", "p_minus"))
        out["entropy_agreement.num"] = ((hp < h0) & (h0 < hm) & m).astype(np.float64)
        out["mode_retention.num"] = ((am == a0) & (a0 == ap) & m).astype(np.float64)
        out["entropy_agreement.den"] = out["mode_retention.den"] = m.astype(np.float64)
        out["coverage"] = m.astype(np.float64)
    bad = [k for k, v in out.items() if not np.all(np.isfinite(v))]
    if bad:
        raise C1GateFailure("FAIL_TECHNICAL/NUMERICAL", f"non-finite per-row arrays: {bad}")
    return out


def _sel(x, idx):
    x = np.asarray(x)
    return x if idx is None else x[..., idx]


def _ratio(num, den, idx) -> float:
    n, d = float(np.sum(_sel(num, idx))), float(np.sum(_sel(den, idx)))
    return n / d if d > 0 else float("nan")


def _stat(s: EstimandSpec, rows: dict, V: dict, idx) -> float:
    n = s.name
    if s.target is not None and not V.get(s.target, 1.0) >= V_MIN:
        return float("nan")
    if n in rows:
        return float(np.mean(_sel(rows[n], idx)))
    if f"{n}.base" in rows:
        v = V[s.target] if s.target in V else V[n]
        return float(np.mean(_sel(rows[f"{n}.base"], idx))
                     - np.mean(_sel(rows[f"{n}.full"], idx))) / v
    if f"{n}.num" in rows:
        return _ratio(rows[f"{n}.num"], rows[f"{n}.den"], idx)
    return float("nan")


def theta_from_rows(rows: dict, V: dict, idx) -> np.ndarray:
    """The 28 statistics, in the fixed order of ESTIMANDS, on all rows (idx None) or the rows
    `idx` (bootstrap draw). Ratios are formed jointly on the rows used (nan if the denominator
    vanishes); dE = E_prec - E1; A_rad_minus_placebo = A_rad - mean_p A_p."""
    vals = {n: _stat(s, rows, V, idx) for n, s in ESTIMANDS.items()
            if n not in ("dE", "A_rad_minus_placebo")}
    vals["dE"] = vals["E_prec"] - vals["E1"]
    if "A_pl.num" in rows:
        den = float(np.sum(_sel(rows["A_rad.den"], idx)))
        ap = np.sum(_sel(rows["A_pl.num"], idx), axis=-1) / den if den > 0 else np.nan
        vals["A_rad_minus_placebo"] = vals["A_rad"] - float(np.mean(ap))
    else:
        vals["A_rad_minus_placebo"] = float("nan")
    return np.array([vals[n] for n in STAT_ORDER], dtype=np.float64)
