"""Frozen primary gate plus descriptive metrics. Uses only JSON records."""
import argparse
import csv
import json
from pathlib import Path
from statistics import median

from run import ARMS, SEEDS


def load_rows(path):
    out={}
    expected={(s,key) for s in SEEDS for key,*_ in ARMS}
    for f in path.glob("*.json"):
        d=json.loads(f.read_text())
        for r in d["result"]:
            idx=(r["seed"],r["arm"],r["panel"])
            if idx in out:
                raise ValueError("duplicate panel")
            out[idx]=r
    if set(out)!={(s,k,p) for s,k in expected for p in (0,1)}:
        raise ValueError("missing or unexpected panels")
    return out


def conclusion(rows):
    decisions=[]
    matches=0
    for s in SEEDS:
        for p in (0,1):
            for level in ("lo","hi"):
                left,right=(rows[s,level+a,p] for a in ("0","100"))
                x=left["cloud"]["state"]["w1"]
                y=right["cloud"]["state"]["w2"]
                z=y-left["cloud"]["state"]["w2"]
                good=(min(left["network_fit"],right["network_fit"])>=.50
                      and x>=.10 and y>=.10 and z>=.10)
                decisions.append({"seed":s,"panel":p,"level":level,"w1":x,"w2":y,"w2_diff":z,
                                  "fit0":left["network_fit"],"fit100":right["network_fit"],"passed":good})
                for r,w in ((left,"w1"),(right,"w2")):
                    matches+=(r["cloud"]["state"][w] >=
                              max(r["cloud"][c][w] for c in ("exact","init","last","hist"))+.05)
    return {"primary_total":len(decisions),"primary_passes":sum(r["passed"] for r in decisions),
            "primary_criterion_met":all(r["passed"] for r in decisions),
            "gain_passes":matches,"gain_total":2*len(decisions),"details":decisions}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("fits",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    rows=load_rows(a.fits)
    a.out.mkdir(parents=True,exist_ok=True)
    with (a.out/"all_panels.csv").open("w",newline="") as f:
        out=[]
        for r in rows.values():
            out.append({k:v for k,v in r.items() if k!="cloud"} |
                       {f"{c}_{k}":v for c,d in r["cloud"].items() for k,v in d.items()})
        wr=csv.DictWriter(f,fieldnames=list(out[0]),lineterminator="\n")
        wr.writeheader();wr.writerows(sorted(out,key=lambda r:(r["seed"],r["panel"],r["arm"])))
    with (a.out/"median_by_arm.csv").open("w",newline="") as f:
        cats=("state","model","exact","init","last","hist")
        wr=csv.writer(f,lineterminator="\n")
        wr.writerow(["arm","mixture_k2","planned_gain","fit_median","fit_min","last_only",
                     "available_median","available_min","available_max",
                     *[f"{key}_{w}" for key in cats for w in ("w1","w2")]])
        for arm,mix,level,_ in ARMS:
            items=[r for (_,k,_),r in rows.items() if k==arm]
            alevel=[r["available"] for r in items]
            fit=[r["network_fit"] for r in items]
            wr.writerow([arm,mix,level,median(fit),min(fit),median(r["last_only_fit"] for r in items),
                        median(alevel),min(alevel),max(alevel),
                        *[median(r["cloud"][k][w] for r in items) for k in cats for w in ("w1","w2")]])
    (a.out/"decision.json").write_text(json.dumps(conclusion(rows),indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()

