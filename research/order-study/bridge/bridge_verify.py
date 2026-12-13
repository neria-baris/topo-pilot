"""Recompute the reported statistics of the exploratory bridge analysis from the stored
per-row terms, with NumPy only (no model, no project code).

Usage: python -I -B bridge_verify.py <folder with bridge_results.json and bridge_rows_*.npz>

Checks, for every model and both arms at size 0.1:
- A, C and G on the eligible rows and on all feasible rows, recomputed from the per-row terms;
- the percentile intervals, recomputed with the recorded seeds;
- the same statistics with the normalisation scale frozen;
- the entropy ordering of the network's predictions;
- that the raw-token-order radius value reproduces the stored value of the final study.
Exit code 0 and the line PASS if every value agrees to 1e-9.
"""
import json
import sys
from pathlib import Path

import numpy as np

D = Path(sys.argv[1])
R = json.loads((D / "bridge_results.json").read_text("utf-8"))
NBOOT, TOL, bad, n_checked = R["nboot"], 1e-9, [], 0


def acg(t, mask):
    s = t[mask].sum(axis=0)
    return {"A": s[0] / s[2], "C": s[0] / np.sqrt(s[1] * s[2]), "G": np.sqrt(s[1] / s[2])}


def boot(t, mask, seed):
    tm, n = t[mask], int(mask.sum())
    rng = np.random.default_rng(seed)
    out = np.empty((NBOOT, 3))
    for i in range(0, NBOOT, 100):
        w = rng.multinomial(n, np.full(n, 1.0 / n), size=100).astype(np.float64)
        s = w @ tm
        out[i:i + 100] = np.column_stack((s[:, 0] / s[:, 2], s[:, 0] / np.sqrt(s[:, 1] * s[:, 2]),
                                          np.sqrt(s[:, 1] / s[:, 2])))
    lo, hi = np.percentile(out, [2.5, 97.5], axis=0)
    return {k: (lo[j], hi[j]) for j, k in enumerate("ACG")}


def check(name, got, want):
    global n_checked
    n_checked += 1
    if want is None or not abs(float(got) - float(want)) <= TOL:
        bad.append((name, float(got), want))


for key, r in R["models"].items():
    z = np.load(D / f"bridge_rows_{r['model']}.npz")
    E = z["E"].astype(bool)
    for arm_i, arm in enumerate(("radius", "angle")):
        rep, ok = r["doses"]["0.1"][arm], z[f"{arm}_ok"].astype(bool)
        for pop, mask in (("E", E & ok), ("ALL", ok)):
            if not mask.any():
                continue
            got = acg(z[f"{arm}_terms"], mask)
            fro = acg(z[f"{arm}_terms_frozen"], mask)
            has_iv = bool(rep[pop].get("interval"))  # absent when a population has one row
            iv = boot(z[f"{arm}_terms"], mask, [325, r["model"], 10, arm_i, len(pop)]) if has_iv else None
            for s in "ACG":
                check(f"{key} {arm} {pop} {s}", got[s], rep[pop][s])
                check(f"{key} {arm} {pop} {s} frozen", fro[s], rep[pop]["frozen_scale"][s])
                for j in ((0, 1) if has_iv else ()):
                    check(f"{key} {arm} {pop} {s} interval {j}", iv[s][j], rep[pop]["interval"][s][j])
            hp, hm, hn = z[f"{arm}_Hp"], z[f"{arm}_Hm"], z["H_nat"]
            check(f"{key} {arm} {pop} entropy order",
                  np.mean((hp[mask] < hn[mask]) & (hn[mask] < hm[mask])), rep[pop]["entropy_order"])
    d = r["reproduction"]
    for k in ("A_rad_diff", "max_placebo_diff", "coverage_diff"):
        if d[k] is not None:
            check(f"{key} reproduction {k}", d[k], 0.0)

for b in bad:
    print("MISMATCH", b)
print(("PASS" if not bad else "FAIL"), f"{n_checked} values checked in {len(R['models'])} models")
sys.exit(1 if bad else 0)
