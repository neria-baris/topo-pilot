"""Recompute the article's tables for the registered internal studies from copies of their
accepted records, with the standard library only.

Usage: python -I -B internal/check_tables.py        (from the package folder)

1. Exchange study: the share of the response carried by the code under the four registered
   projectors, and the visible and null-space parts of the registered share, derived from
   exchange_study/report.json and bounds.json. The stored bound arrays are means of
   A_S - c A_full for c = 0.10 and 0.50, which give E[A_S] and E[A_full].
2. Final study: the registered responses of the radius arm from final_study/outcome_*.json,
   checked against the raw-order reproduction of the bridge analysis, and the registered
   representation statistics quoted in the article.
Prints the tables and ends with PASS if every check holds.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
ok = True


def need(cond, msg):
    global ok
    if not cond:
        ok = False
        print("CHECK FAILED:", msg)


# ------------------------------------------------------------------ exchange study
rep = json.loads((HERE / "exchange_study" / "report.json").read_text("utf-8"))
bnd = json.loads((HERE / "exchange_study" / "bounds.json").read_text("utf-8"))["bounds"]["R"]
print("Exchange study: share of the response carried by the code")
print("model  K=3 GLS (registered)  K=1 GLS  K=2 GLS  K=3 Euclid  visible  null-space")
for m in ("1729", "2718", "3141"):
    shares = {}
    for v in ("R_K1", "R_K2", "R_E"):
        z10, z50 = bnd[m][f"{v}:Z010"]["mean"], bnd[m][f"{v}:Z050"]["mean"]
        a_full = (z10 - z50) / 0.4
        shares[v] = (z10 + 0.1 * a_full) / a_full
    dec = rep["descriptives"][f"R|{m}"]["decomposition"]["S"]
    reg = dec["A_vis"] + dec["A_null"]
    fam = rep["families"]["R"]["per_model"][m]
    print(f"{m}   {reg:.3f}                 {shares['R_K1']:.3f}    {shares['R_K2']:.3f}    "
          f"{shares['R_E']:.3f}       {dec['A_vis']:.3f}    {dec['A_null']:.3f}")
    need(reg > 0.5 and all(0.84 <= s <= 0.95 for s in list(shares.values()) + [reg]),
         f"exchange shares out of the stated range for {m}")
    need(rep["families"]["R"]["outcome"] == "USED", "registered outcome of the exchange study")
    need(isinstance(fam, dict), "per-model record present")

# ------------------------------------------------------------------ final study
bridge = json.loads((PKG / "bridge" / "bridge_results.json").read_text("utf-8"))["models"]
print("\nFinal study: registered response of the radius arm and its raw-order reproduction")
print("model   registered A   interval              reproduced (raw order)   corrected A   entropy order   retained")
for key, r in bridge.items():
    f = HERE / "final_study" / f"outcome_{r['world'].replace('*', 'S')}_{r['model']}.json"
    o = json.loads(f.read_text("utf-8"))
    st = o.get("stats", {})
    if not r["coverage_E"]:
        need(o.get("coverage") == 0, f"{key}: no eligible history expected")
        print(f"{r['model']}  no eligible history (coverage {o.get('coverage')})")
        continue
    a, d = st["A_rad"], r["doses"]["0.1"]["radius"]
    raw = d["raw_token_order"]["A"]
    need(abs(raw - a["estimate"]) < 1e-9, f"{key}: raw-order reproduction of the registered response")
    need(abs(d["raw_token_order"]["controls_A_max"] - o["max_placebo"]) < 1e-9,
         f"{key}: raw-order reproduction of the largest random plane")
    need(abs(r["coverage_E"] - o["coverage"]) < 1e-12, f"{key}: coverage")
    print(f"{r['model']}  {a['estimate']:+.4f}        [{a['lower']:+.4f}, {a['upper']:+.4f}]    {raw:+.4f}"
          f"                  {d['E']['A']:.4f}        {st['entropy_agreement']['estimate']:.4f}"
          f"          {st['mode_retention']['estimate']:.3f}")
    need(not any(o["flags"].values()), f"{key}: registered flags all false")

print("\nPASS" if ok else "\nFAIL")
sys.exit(0 if ok else 1)
