"""A world-grounded chain test on the three public slow-walk networks."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.distance import pdist
from scipy.special import softmax


def fixed_chain(theta):
    # Chain selected from oracle forecast phase, no trained weights.
    sector = -np.pi+np.pi/24+2*np.pi*np.arange(12)/12
    arcs = np.abs(np.angle(np.exp(1j*(theta[None,:]-sector[:,None]))))
    closest = np.argmin(arcs,axis=1)
    if arcs[np.arange(12),closest].max() >= np.pi/12 or len(set(closest))!=12:
        return None
    return closest.tolist()


def score(x, moment, chain):
    if chain is None or np.min(np.abs(moment))<=1e-10:
        return (None,None,None,None,None)
    theta = np.angle(moment)
    c = np.asarray(chain)
    dy = theta[np.roll(c,-1)]-theta[c]
    turns = float(np.angle(np.exp(1j*dy)).sum()/(2*np.pi))
    w = round(turns)
    np.testing.assert_allclose(turns,w,atol=1e-12)
    left,right=np.triu_indices(len(x),1)
    apart = np.abs(np.angle(np.exp(1j*(theta[right]-theta[left]))))
    ff = apart >= 2*np.pi/3 - 1e-9
    d = pdist(x.astype(float))
    r = d[ff].min() if ff.any() else float("inf")
    delta = float(np.linalg.norm(x[np.roll(c,-1)]-x[c],axis=1).max())
    return (w,delta,r,r/delta if delta else None,bool(w and delta<r))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("repo",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    src=a.repo/"research/order-study"
    sys.path.insert(0,str(src/"standalone"))
    import oracle

    a.out.mkdir(parents=True,exist_ok=True)
    data=src/"standalone/records"
    with np.load(data/"sample.npz",allow_pickle=False) as f:
        h=f["h"]
    np.testing.assert_equal(h.shape,(2048,32))
    ref=np.exp(oracle.evaluate(h)[0][:,0])
    ctr=oracle.CENTERS
    panels=np.split(np.arange(len(h)),4)
    chains=[fixed_chain(np.angle(ref[ix]@ctr)) for ix in panels]
    saved={"chains":chains,"sample_sha256":sha256((data/"sample.npz").read_bytes()).hexdigest()}
    with (a.out/"fixed-chains.json").open("x") as f:
        json.dump(saved,f,indent=2)
    sys.path.insert(0,str(src))
    from checkpoints import MODEL, evaluate, torch
    torch.set_num_threads(1)
    spec=json.loads((data/"identity.json").read_text())
    with (a.out/"fixed-chain-scores.csv").open("x",newline="") as f:
        wr=csv.writer(f,lineterminator="\n")
        wr.writerow(("model","panel","cloud","winding","delta","rstar","ratio","certified"))
        for j,ix in enumerate(panels):
            wr.writerow(("oracle",j,"exact",*score(np.sqrt(ref[ix]/2),ref[ix]@ctr,chains[j])))
        for key in MODEL:
            perm=np.array(spec["checks"][key]["token_permutation"])
            with np.load(src/"weights"/f"{key}.npz",allow_pickle=False) as z:
                net={k:torch.from_numpy(z[k]) for k in z.files}
            raw=evaluate(h,perm,net,return_residual=True)
            final=torch.nn.functional.layer_norm(torch.from_numpy(raw),(128,),
                        net["ln_final.weight"],net["ln_final.bias"]).numpy().astype(float)
            actual=final@net["unembed.weight"].numpy()[perm].astype(float).T
            with np.load(data/f"predictions_{key}.npz",allow_pickle=False) as z:
                np.testing.assert_allclose(actual,z["logits"][:,0],atol=3e-5,rtol=1e-5)
            p=softmax(actual,axis=1)
            mm=p@ctr
            for j,ix in enumerate(panels):
                for cloud,a in (("final",final),("output",np.sqrt(p/2))):
                    wr.writerow((key,j,cloud,*score(a[ix],mm[ix],chains[j])))


if __name__=="__main__":
    main()

