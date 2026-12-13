"""Job 0325 - EXPLORATORY bridge analysis: angle versus radius intervention on the loop plane.

Usage: python -s -B bridge.py <code worktree> <project root> <output folder> [tag:model ...]

Token order: the model's outputs are compared with the Bayesian predictions in canonical token
order; the values of the final study (raw token order) are reproduced beside them.

Reads the frozen stores read-only through the final study's own loaders (tools/hwbm at the
frozen commit) and writes only into the output folder. Protocol: task.md beside this file.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[_k] = "1"

CODE, ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.path.insert(0, str(CODE / "tools" / "hwbm"))

import hwbm_config as cfg  # noqa: E402  (first: sets the tool path convention)

import hwbm_carrier as car  # noqa: E402
import hwbm_dry  # noqa: E402
import hwbm_intervention as iv  # noqa: E402
import hwbm_ln as ln  # noqa: E402
import hwbm_oracle as orc  # noqa: E402
import hwbm_placebo as pl  # noqa: E402
import hwbm_support as sup  # noqa: E402
import hws_oracle  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
from hwbm_records import StageContext  # noqa: E402

torch.set_num_threads(1)
DOSES, MAIN, NBOOT = (0.05, 0.1, 0.2), 0.1, 2000
BLOCK = int(os.environ.get("BRIDGE_BLOCK", "0"))  # 0 = the final study's TEST histories
STORE = ROOT / "hwbm-store"


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(OUT / "run.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")


# ------------------------------------------------------------------ Bayesian reference
def tilt(B, tgt, tol=1e-12, max_iter=200):
    """hwbm_oracle._iproj_batch with a general first-moment target tgt [n, 2] (cos, sin)."""
    n, NX, U = B.shape[0], orc.NX, orc.U
    B3 = B.reshape(n, NX, NX)
    m = B3.sum(axis=1)
    U2 = (U[:, :, None] * U[:, None, :]).reshape(NX, 4)

    def weights(lam, idx):
        lg = lam @ U.T
        w = B3[idx] * np.exp(lg - lg.max(axis=1, keepdims=True))[:, :, None]
        z = w.sum(axis=1, keepdims=True)
        return np.where(z > 0, w / np.where(z > 0, z, 1.0), 0.0)

    def fun(lam, idx):
        w, my = weights(lam, idx), m[idx]
        wt = w.transpose(0, 2, 1)
        ey, eyy = wt @ U, wt @ U2
        mean = np.einsum("ky,kyc->kc", my, ey)
        second = np.einsum("ky,kyc->kc", my, eyy).reshape(-1, 2, 2)
        outer = np.einsum("ky,kya,kyb->kab", my, ey, ey)
        return mean, second - outer

    lam, conv, _ = orc._damped_newton(fun, np.asarray(tgt, dtype=np.float64), np.zeros((n, 2)),
                                      tol, max_iter)
    bs = (weights(lam, np.arange(n)) * m[:, None, :]).reshape(n, cfg.N_STATES)
    return np.where(conv[:, None], bs, np.nan), conv


def moment2(B):
    return B.reshape(len(B), orc.NX, orc.NX).sum(axis=2) @ orc.U


def rot(v, t):
    ct, st = np.cos(t), np.sin(t)
    return np.column_stack((ct * v[:, 0] - st * v[:, 1], st * v[:, 0] + ct * v[:, 1]))


def reference(b, T, E, tgt_plus, tgt_minus):
    bp, fp = tilt(b, tgt_plus)
    bm, fm = tilt(b, tgt_minus)
    ok = fp & fm
    qp = np.full((len(b), E.shape[1]), np.nan)
    qm = qp.copy()
    qp[ok], qm[ok] = orc.predictive_rows(bp[ok], T, E), orc.predictive_rows(bm[ok], T, E)
    return qp, qm, ok


# ------------------------------------------------------------------ statistics
def terms(pp, pm, qp, qm):
    dp, dq = pp - pm, np.nan_to_num(qp - qm)
    return np.column_stack((np.sum(dp * dq, axis=1), np.sum(dp * dp, axis=1),
                            np.sum(dq * dq, axis=1)))


def acg(t, mask):
    s = t[mask].sum(axis=0)
    if not (s[2] > 0 and s[1] > 0):
        return {"A": None, "C": None, "G": None, "n": int(mask.sum())}
    return {"A": float(s[0] / s[2]), "C": float(s[0] / np.sqrt(s[1] * s[2])),
            "G": float(np.sqrt(s[1] / s[2])), "n": int(mask.sum())}


def boot(t, mask, seed):
    tm, n = t[mask], int(mask.sum())
    if n < 2:
        return {}
    rng = np.random.default_rng(seed)
    out = np.empty((NBOOT, 3))
    for i in range(0, NBOOT, 100):
        w = rng.multinomial(n, np.full(n, 1.0 / n), size=100).astype(np.float64)
        s = w @ tm
        out[i:i + 100] = np.column_stack((s[:, 0] / s[:, 2], s[:, 0] / np.sqrt(s[:, 1] * s[:, 2]),
                                          np.sqrt(s[:, 1] / s[:, 2])))
    lo, hi = np.percentile(out, [2.5, 97.5], axis=0)
    return {k: [float(lo[j]), float(hi[j])] for j, k in enumerate("ACG")}


def ent(p):
    return hws_oracle.entropy_rows(np.asarray(p))


def cov_p(p, x, y):
    return np.sum(p * x * y, axis=1) - np.sum(p * x, axis=1) * np.sum(p * y, axis=1)


def pooled_cos(x, y, mask):
    x, y = x[mask], y[mask]
    return float(np.sum(x * y) / np.sqrt(np.sum(x * x) * np.sum(y * y)))


# ------------------------------------------------------------------ one model
def run_model(env, tag, k):
    t0 = time.process_time()
    p, head = env["proc"](tag), env["head"](tag, k)
    T, E, pi = p["T"], p["E"], p["pi"]
    gamma, beta, eps = head["gamma"], head["beta"], head["eps"]
    # Each model has its own token naming. q = b T E is in canonical token order, so the
    # model's outputs are put in canonical order (hwsb_eval.to_canonical: column perm). The
    # final study's code compared them in the model's raw order; WU_raw reproduces that.
    perm = np.asarray(p["raw"]["perm"][int(k)], dtype=np.int64)
    WU_raw = np.asarray(head["WU"], dtype=np.float64)
    WU = WU_raw[perm]
    soft_raw = lambda rep: ln.softmax(  # noqa: E731
        ln.closed_form_logits(rep, WU_raw, gamma, beta, eps))
    n_cal, n_test = cfg.ROWS["cal"], 8192
    canon_cal = env["sample"](tag, "cal", n_cal, 0)
    md_cal = env["model_rows"](tag, k, "cal", canon_cal)
    carrier = car.fit_carrier(md_cal["a"], md_cal["phi"], md_cal["supported"])
    a_cal = np.asarray(md_cal["a"], dtype=np.float64)
    c_cal = car.carrier_coords(carrier, a_cal)["c"]
    mu_cal = orc.oracle_rows(T, E, pi, canon_cal)["mu"][:, 0]
    D = car.fit_D(c_cal, mu_cal)
    sgn = float(np.sign(np.linalg.det(D)))
    svD = np.linalg.svd(D, compute_uv=False)
    fit = sup.fit_support(a_cal, canon_cal[:, 31])

    canon = env["sample"](tag, "test", n_test, BLOCK)
    orow = orc.oracle_rows(T, E, pi, canon)
    md = env["model_rows"](tag, k, "test", canon)
    a = np.asarray(md["a"], dtype=np.float64)
    a0, B1 = carrier.a0, carrier.B1
    c = car.carrier_coords(carrier, a)["c"]
    b, kappa, w32 = orow["b32"], orow["kappa"], canon[:, 31]
    mu2 = moment2(b)
    n = len(a)
    soft = lambda rep: ln.softmax(ln.closed_form_logits(rep, WU, gamma, beta, eps))  # noqa: E731
    sig_nat = ln.sigma(a, eps)

    def soft_frozen(rep):  # normalisation scale frozen at its natural value
        return ln.softmax((gamma * ln._centre(rep) / sig_nat[:, None] + beta) @ np.asarray(WU).T)

    z_nat = ln.closed_form_logits(a, WU, gamma, beta, eps)
    p_nat = ln.softmax(z_nat)
    h_nat = ent(p_nat)

    # the final study's reference and eligible population (d = 0.1), and a check of tilt()
    ref0 = iv.oracle_reference(b, T, E, 1 + MAIN, 1 - MAIN)
    E_mask = np.asarray(iv.eligibility(ref0["q_plus"], ref0["q_nat"], ref0["q_minus"], kappa,
                                       ref0["feasible"]), dtype=bool)
    qp_chk, qm_chk, ok_chk = reference(b, T, E, (1 + MAIN) * mu2, (1 - MAIN) * mu2)
    okb = ok_chk & ref0["feasible"]
    tilt_err = float(max(np.max(np.abs(qp_chk[okb] - ref0["q_plus"][okb]), initial=0.0),
                         np.max(np.abs(qm_chk[okb] - ref0["q_minus"][okb]), initial=0.0)))
    frames = pl.placebo_frames(B1, cfg.MASTERS["placebo"], cfg.world_key(tag), str(k))

    kl = lambda q, pr: float(np.mean(np.sum(  # noqa: E731
        q * (np.log(np.maximum(q, 1e-300)) - np.log(np.maximum(pr, 1e-300))), axis=1)))
    res = {"world": tag, "model": int(k), "n_test": n, "orientation": sgn,
           "perm_is_identity": bool(np.array_equal(perm, np.arange(len(perm)))),
           "KL_bayes_to_model_canonical_order": kl(ref0["q_nat"], p_nat),
           "KL_bayes_to_model_raw_order": kl(ref0["q_nat"], soft_raw(a)),
           "D_singular_values": [float(x) for x in svD], "coverage_E": float(E_mask.mean()),
           "tilt_check_max_abs": tilt_err,
           "tilt_check_feasible_equal": bool(np.array_equal(ok_chk, ref0["feasible"])),
           "support_natural_E": sup.arm_fraction(fit, w32, a, E_mask) if E_mask.any() else None,
           "support_natural_ALL": sup.arm_fraction(fit, w32, a, np.ones(n, dtype=bool)),
           "doses": {}}
    rows = {"E": E_mask, "kappa": kappa, "H_nat": h_nat}

    for d in DOSES:
        t = 2.0 * np.arcsin(d / 2.0)
        arms = {"radius": iv.dose_states(a, a0, B1, c, d), "angle": iv.phase_arm(a, a0, B1, c, d)}
        refs = {"radius": reference(b, T, E, (1 + d) * mu2, (1 - d) * mu2),
                "angle": reference(b, T, E, rot(mu2, sgn * t), rot(mu2, -sgn * t))}
        out = {"angle_rad": float(t)}
        for name in ("radius", "angle"):
            (ap, am), (qp, qm, ok) = arms[name], refs[name]
            pp, pm = soft(ap), soft(am)
            tm = terms(pp, pm, qp, qm)
            tf = terms(soft_frozen(ap), soft_frozen(am), qp, qm)
            hp, hm = ent(pp), ent(pm)
            seed = [325, int(k), int(round(d * 100)), 0 if name == "radius" else 1]
            r = {"feasible": float(ok.mean()),
                 "shift_norm_mean": float(np.mean(np.linalg.norm(ap - a, axis=1))),
                 "sigma_rel_change": float(np.mean((ln.sigma(ap, eps) - ln.sigma(am, eps))
                                                   / (2 * sig_nat))),
                 "sigma_rel_change_abs": float(np.mean(np.abs(ln.sigma(ap, eps) - ln.sigma(am, eps))
                                                       / (2 * sig_nat)))}
            for pop, mask in (("E", E_mask & ok), ("ALL", ok)):
                if not mask.any():
                    r[pop] = {"n": 0}
                    continue
                r[pop] = dict(acg(tm, mask), interval=boot(tm, mask, seed + [len(pop)]),
                              frozen_scale=acg(tf, mask),
                              support_plus=sup.arm_fraction(fit, w32, ap, mask),
                              support_minus=sup.arm_fraction(fit, w32, am, mask),
                              sharper_plus=float(np.mean(hp[mask] < hm[mask])),
                              mean_dH=float(np.mean(hp[mask] - hm[mask])),
                              mean_abs_dH=float(np.mean(np.abs(hp[mask] - hm[mask]))))
                r[pop]["entropy_order"] = float(np.mean((hp[mask] < h_nat[mask])
                                                        & (h_nat[mask] < hm[mask])))
                if name == "radius":
                    hq = ent(np.nan_to_num(qp[mask]) + 0.0) - ent(np.nan_to_num(qm[mask]) + 0.0)
                    r[pop]["corr_dH_net_bayes"] = float(np.corrcoef(hp[mask] - hm[mask], hq)[0, 1])
                    r[pop]["mean_dH_bayes"] = float(np.mean(hq))
            if d == MAIN:
                rows.update({f"{name}_terms": tm, f"{name}_ok": ok, f"{name}_Hp": hp,
                             f"{name}_Hm": hm, f"{name}_terms_frozen": tf})
            # random-plane controls on E against the matching reference
            maskc = (E_mask if E_mask.any() else np.ones(n, dtype=bool)) & ok
            if d == MAIN and maskc.any():  # skipped when the arm has no feasible row
                length = np.linalg.norm(ap - a, axis=1)
                ctl, ent_ctl, raw_ctl = [], [], []
                for Q in frames:
                    if name == "radius":
                        pa = pl.placebo_arms(a, a0, B1, c, Q, d)
                        cp_, cm_ = pa["plus"], pa["minus"]
                    else:
                        u = (a - a0) @ Q
                        dpl, dmi = (rot(u, t) - u) @ Q.T, (rot(u, -t) - u) @ Q.T
                        nrm = np.maximum(np.linalg.norm(dpl, axis=1), 1e-300)
                        cp_, cm_ = a + dpl * (length / nrm)[:, None], a + dmi * (length / nrm)[:, None]
                    ppl, pmi = soft(cp_), soft(cm_)
                    ctl.append(acg(terms(ppl, pmi, qp, qm), maskc))
                    if name == "radius":
                        raw_ctl.append(
                            acg(terms(soft_raw(cp_), soft_raw(cm_), qp, qm), maskc)["A"])
                    hpl, hmi = ent(ppl), ent(pmi)
                    ent_ctl.append(float(np.mean((hpl[maskc] < h_nat[maskc])
                                                 & (h_nat[maskc] < hmi[maskc]))))
                A_c = np.array([x["A"] for x in ctl])
                C_c = np.array([x["C"] for x in ctl])
                r["controls"] = {"population": "E" if E_mask.any() else "ALL",
                                 "A_max": float(A_c.max()), "A_min": float(A_c.min()),
                                 "A_mean": float(A_c.mean()), "C_max": float(C_c.max()),
                                 "C_min": float(C_c.min()), "C_mean": float(C_c.mean()),
                                 "absC_max": float(np.abs(C_c).max()),
                                 "entropy_order_mean": float(np.mean(ent_ctl)),
                                 "entropy_order_min": float(np.min(ent_ctl)),
                                 "entropy_order_max": float(np.max(ent_ctl))}
                if name == "angle":  # closed form against patched logits, angle arm
                    lg = env["logits"](tag, k, ap)
                    r["patched_vs_closed_form"] = ln.relative_agreement(
                        lg, ln.closed_form_logits(ap, WU_raw, gamma, beta, eps))
                else:  # the final study's values: outputs left in the model's raw token order
                    r["raw_token_order"] = dict(
                        acg(terms(soft_raw(ap), soft_raw(am), qp, qm), maskc),
                        controls_A_max=float(np.max(raw_ctl)))
                if name == "radius":
                    mask = maskc
                    # first-order entropy terms for a + dose * s, s = c B1^T
                    s = c @ B1.T
                    v = (gamma * ln._centre(s) / sig_nat[:, None]) @ np.asarray(WU).T
                    zc = (gamma * ln._centre(a) / sig_nat[:, None]) @ np.asarray(WU).T
                    rho = np.mean(ln._centre(a) * ln._centre(s), axis=1) / sig_nat ** 2
                    t1 = cov_p(p_nat, v, v)
                    t2 = cov_p(p_nat, z_nat - v, v)
                    t3 = rho * cov_p(p_nat, z_nat, zc)
                    pred = -(t1 + t2 - t3)  # dH/d(dose), first order
                    real = hp - hm
                    r["entropy_terms"] = {
                        "own_variance_mean": float(t1[mask].mean()),
                        "cross_term_mean": float(t2[mask].mean()),
                        "normalisation_term_mean": float(t3[mask].mean()),
                        "rho_mean": float(rho[mask].mean()),
                        "cov_z_v_positive": float(np.mean((t1 + t2)[mask] > 0)),
                        "predicted_sharpening": float(np.mean(pred[mask] < 0)),
                        "sign_match": float(np.mean(np.sign(pred[mask]) == np.sign(real[mask]))),
                        "first_order_ratio": float(np.sum(real[mask]) / np.sum(2 * d * pred[mask]))}
                    # pure temperature comparison
                    dpt = ln.softmax((1 + d) * z_nat) - ln.softmax((1 - d) * z_nat)
                    q_nat = ref0["q_nat"]
                    lq = np.log(np.maximum(q_nat, 1e-300))
                    dqt = ln.softmax((1 + d) * lq) - ln.softmax((1 - d) * lq)
                    dp_, dq_ = pp - pm, np.nan_to_num(qp - qm)
                    r["temperature"] = {
                        "cos_dp_radius_vs_dp_temperature": pooled_cos(dp_, dpt, mask),
                        "cos_dq_radius_vs_dq_temperature": pooled_cos(dq_, dqt, mask),
                        "cos_dp_temperature_vs_dq_radius": pooled_cos(dpt, dq_, mask),
                        "cos_dp_radius_vs_dq_temperature": pooled_cos(dp_, dqt, mask),
                        "cos_dp_temperature_vs_dq_temperature": pooled_cos(dpt, dqt, mask)}
                    rows["v_var"], rows["cross"], rows["norm_term"] = t1, t2, t3
            out[name] = r
        res["doses"][f"{d:g}"] = out
    res["cpu_s"] = time.process_time() - t0
    np.savez_compressed(OUT / f"bridge_rows_{k}.npz", **rows)
    return res


def stored(tag, k):
    f = STORE / "stages" / "E2" / f"outcome_{tag.replace('*', 'S')}_{k}.json"
    o = json.loads(f.read_text("utf-8"))
    return (o.get("stats", {}).get("A_rad", {}).get("estimate"), o.get("max_placebo"),
            o.get("coverage"))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ctx = StageContext("0325", "E2", STORE, {}, "54865586-exploratory", False, "", None,
                       "0325-bridge", 7200.0)
    env = hwbm_dry.real_env(ctx)
    want = sys.argv[4:]
    todo = [(t, k) for t in env["worlds"] for k in env["models"][t]
            if not want or f"{t}:{k}" in want]
    prev, t_all = OUT / "bridge_results.json", time.process_time()
    # a run restricted to named models continues an earlier partial run in the same folder
    results = json.loads(prev.read_text("utf-8"))["models"] if want and prev.exists() else {}
    for tag, k in todo:
        log(f"start {tag}:{k}")
        r = run_model(env, tag, k)
        a_st, pl_st, cov_st = stored(tag, k) if BLOCK == 0 else (None, None, None)
        main_r = r["doses"]["0.1"]["radius"]
        r["reproduction"] = {
            "stored_A_rad": a_st, "stored_max_placebo": pl_st, "stored_coverage": cov_st,
            "A_rad_diff": None if a_st is None or not r["coverage_E"]
            else abs(main_r["raw_token_order"]["A"] - a_st),
            "max_placebo_diff": None if pl_st is None or not r["coverage_E"]
            else abs(main_r["raw_token_order"]["controls_A_max"] - pl_st),
            "coverage_diff": None if cov_st is None else abs(r["coverage_E"] - cov_st)}
        results[f"{tag}:{k}"] = r
        log(f"done {tag}:{k} cpu {r['cpu_s']:.0f}s repro {r['reproduction']}")
        (OUT / "bridge_results.json").write_text(
            json.dumps({"status": "EXPLORATORY", "job": "0325", "code": str(CODE), "test_block": BLOCK,
                        "doses": DOSES, "nboot": NBOOT, "models": results,
                        "cpu_s_total": sum(x["cpu_s"] for x in results.values())}, indent=1), "utf-8")
    log(f"ALLDONE cpu {time.process_time() - t_all:.0f}s")


if __name__ == "__main__":
    main()
