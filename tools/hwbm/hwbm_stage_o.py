"""HWBM stage O driver (split out of hwbm_jobs to keep every module within 400 lines).

Per world: oracle rows, the O-0/O-1/O-8 gates and the oracle-phase statistics; one simultaneous
95% max-statistic family over all worlds (design D section 9). The NUM-CERT bounds are read with
`env["eps_for"]` under the bare statistic names (the same key form as E1 and E2).
"""

from __future__ import annotations  # noqa: I001

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_decide as dec
import hwbm_gates as gt
import hwbm_inference as inf
import hwbm_intervention as iv
import hwbm_numbound as nb
import hwbm_oracle as orc
import hwbm_registry as reg
import numpy as np
from hwbm_records import atomic_json, stage_dir

from topo_pilot.contracts import SeedTree

O_NAMES = ("Omega_2", "Omega_3", "S_1", "S_2", "S_3", "H_2", "H_3", "kappa_E", "Delta")


def o_world(env, tag, n, log):
    p = env["proc"](tag)
    canons = {r: env["sample"](tag, r, n, 0) for r in ("oracle_fit", "oracle_feas")}
    fit, feas = (inf.oracle_rowset(p, canons[r]) for r in ("oracle_fit", "oracle_feas"))
    ok = env["identity"](tag)
    log.add("O-0", "PASS" if ok else "FAIL", world=tag)
    if not ok:
        cfg.fail("FAIL_TECHNICAL/IDENTITY", f"O-0 {tag}")
    log.add("O-1", world=tag, values=orc.check_multiplier_against_T(p["T"], p["p"]))
    orc.check_stochastic(feas["q"])
    ids = [env["ids"](tag, r, n, 0) for r in canons]
    coll = len(reg._digest_set((canons["oracle_fit"], ids[0]))[0]
               & reg._digest_set((canons["oracle_feas"], ids[1]))[0])
    if coll:
        cfg.fail("FAIL_TECHNICAL/LINEAGE", f"O-8 {tag}: {coll} collisions")
    log.add("O-8", world=tag, values={"collisions": coll})
    ref = iv.oracle_reference(feas["b32"], p["T"], p["E"], 1.0 + cfg.DOSE, 1.0 - cfg.DOSE)
    mask = iv.eligibility(ref["q_plus"], ref["q_nat"], ref["q_minus"], feas["kappa"],
                          ref["feasible"])
    rows, d2 = inf.oracle_stage_rows(fit, feas, ref, mask)
    return rows, d2, mask


def theta_o(per, tag, idx):
    rows, d2, mask = per[tag]
    v = [rows[k][idx].mean() for k in O_NAMES[:-1]]
    return np.array(v + [d2[idx].sum() / max(mask[idx].sum(), 1)])


def stage_O(ctx, env, log) -> dict:
    n = env.get("n_oracle", cfg.ROWS["oracle_feas"])
    per = {tag: o_world(env, tag, n, log) for tag in env["worlds"]}
    hat, boot = [], []
    for tag in env["worlds"]:
        rng = SeedTree(cfg.MASTERS["oracle"]).generator("boot", cfg.SCOPE, cfg.world_key(tag))
        hat.append(theta_o(per, tag, np.arange(n)))
        boot.append(inf.bootstrap_theta(lambda idx, t=tag: theta_o(per, t, idx), n,
                                        env.get("B", cfg.B_ORC), rng))
    hat, boot = np.concatenate(hat), np.hstack(boot)
    # R-0294-1: eps_used = max(table, eps_run). The O statistics are shared oracle code (D 8.1
    # l.161): one above the limit M/100 stops stage O in all worlds, INCONCLUSIVE/NUMERICAL.
    run = np.concatenate([nb.theta_o_bound(per, tag) for tag in env["worlds"]])
    eps = np.maximum([env["eps_for"](k) for _ in env["worlds"] for k in O_NAMES], run)
    over = {f"{t}:{k}": float(r) for (t, k), r in zip(
        [(t, k) for t in env["worlds"] for k in O_NAMES], run) if not r <= nb.nt.limit_for(k)}
    if over:
        log.add("NUM-CERT", "FAIL", "INCONCLUSIVE/NUMERICAL", scope="all",
                values={"eps_run_over_limit": over, "limit_M_over_100": nb.limit()})
        cfg.fail("INCONCLUSIVE/NUMERICAL", f"stage O: eps_run above M/100 {over}")
    bd = inf.simultaneous_bounds(hat, boot, eps, alpha=0.05)
    res, J, any_ok = {}, len(O_NAMES), False
    for i, tag in enumerate(env["worlds"]):
        sl = slice(i * J, (i + 1) * J)
        os_ = {k: {"lower": bd["lower"][sl][j], "upper": bd["upper"][sl][j]}
               for j, k in enumerate(O_NAMES)}
        for k in (2, 3):
            j = O_NAMES.index(f"H_{k}")
            os_[f"h_{k}"] = bd["c_alpha"] * bd["se"][sl][j] * np.sqrt(n / 32768.0) + eps[sl][j]
        g = dec.oracle_gates(os_, {"M": cfg.M_MARGIN})
        res[tag] = {"maps_sha256": gt.maps_sha256(), "gates": g,
                    "stats": {k: {a: float(b) for a, b in v.items()}
                              for k, v in os_.items() if isinstance(v, dict)}}
        any_ok = any_ok or g["O-2"]
        for gate in ("O-2", "O-3", "O-4", "O-6"):
            ok = bool(g[gate])
            log.add(gate, "PASS" if ok else "FAIL",
                    None if ok else "INCONCLUSIVE/ORACLE_UNIDENTIFIABLE", world=tag, scope="world")
        log.add("O-5", values={str(k): v for k, v in g["O-5"].items()}, world=tag, scope="world")
    atomic_json(stage_dir(ctx) / "oracle_stats.json", res)
    if not any_ok:
        cfg.fail("INCONCLUSIVE/ORACLE_UNIDENTIFIABLE", "O-2 failed in every world: stop and report")
    return {"outputs": ["oracle_stats.json"], "n_star": None}
