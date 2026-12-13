"""Check the exported tables without the private project archive. Run with Python 3."""
import csv
from pathlib import Path
from math import isclose

base = Path(__file__).resolve().parent
def read(name):
    with (base / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
data = read("audit_full.csv")
other = read("history_audit.csv")
panels = read("check_loop_final.csv")
angles = read("e4_output_check.csv")
memory = read("memory_profile.csv")
assert len(data)==32 and len(panels)==24 and len(angles)==27
assert len(memory)==94 and len(other)==109
assert sum(int(r["betti1_mod2_at_r"])>1 for r in panels)==19
assert sum(int(r["components"])>1 for r in panels)==3
for r in panels:
    assert r["same_mod2_class"]=="1" and r["max_integer_triangle_defect"]=="0"
    assert r["b47"]==r["b2"] and r["d47"]==r["d2"]
    ref, = [v for v in angles if (v["seed"],v["panel"])==(r["seed"],r["panel"])]
    assert abs(float(r["A"])-float(ref["PH"]))<1e-12 and float(ref["output_minus_PH"])>0
print("PASS: same leading class at mid-lifetime and higher mapped output score on 24/24 panels.")
worlds={"original":"w0","selected":"w*","slow":"lo","noisier":"mid"}
gains=[]
for world,name in worlds.items():
    group = {v["source"]:v for v in data if v["world"]==world}
    assert len(group)==8
    models = [v for k,v in group.items() if k.startswith("model_output_")]
    assert len(models)==3
    for r in models:
        for k in (4,8):
            ref = float(group[f"oracle{k}"]["KL_nats"])
            diff = ref-float(r["KL_nats"])
            assert isclose(diff,float(r[f"gain_{k}"]),abs_tol=1e-12)
            assert float(r[f"response_{k}"]) >= diff-1e-12
        assert float(r["response_8"])>0 and float(r["gain_4"])>0
        gain=float(r["gain_8"])
        assert (gain>0)==(world in ("slow","noisier"))
        assert abs(gain)>1.96*float(r["gain_8_se"])
        gains.append(gain)
        seed = r["source"].split("_")[-1]
        reported, = [v for v in other if v["world"]==name and v["source"]=="reported_"+seed]
        assert abs(float(reported["mean"])-float(r["chart_C4_minus"]))<1e-12
    for field, control in [("oracle32","Bayes_suffix_32"),("oracle8","Bayes_suffix_8"),("unordered8","unordered_8")]:
        saved, = [v for v in other if v["world"]==name and v["metric"]=="Delta4" and v["source"]==control]
        assert abs(float(group[field]["C4"])-float(saved["mean"]))<1e-12
    assert float(group["unordered8"]["C4"])>float(group["oracle32"]["C4"])
    assert float(group["unordered8"]["expected_cosine"])<float(group["oracle32"]["expected_cosine"])
assert len(gains)==12 and sum(g>0 for g in gains)==6
print("PASS: 12/12 beat Bayes-4, 6/12 beat Bayes-8. The unordered control reverses rank on 4/4 cohorts.")
selected = [r for r in memory if r["source"].isdigit() and r["K"]=="8"]
assert len(selected)==3 and all(.00267<float(r["mean_lower"])<.00279 for r in selected)
print("PASS: separate stored-phase comparison. These checks test summaries, not the underlying data.")
