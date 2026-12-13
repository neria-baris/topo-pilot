"""Exploratory matched-cohort probes. No new samples or gradient training.
The target is posterior entropy over all 144 states under the known process.
"""
import os
for k in ('MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='2'
import json
from pathlib import Path
import numpy as np
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr
from scipy.linalg import solve

from checkpoints import DATA,ROOT,MODEL,torch,oracle,evaluate


def probes(matrices,y):
    n=len(y)
    errors={str(reg):[] for reg in (.0001,.001,.01)}
    for ix in np.split(np.arange(n),4):
        train=np.setdiff1d(np.arange(n),ix)
        d=np.zeros((n,n))
        for distances in matrices:
            t=distances[np.ix_(train,train)]
            scale=np.median(t[np.triu_indices(len(t),k=1)])
            assert scale>0
            d+=distances/(scale*len(matrices))
        K=np.exp(-.5*d)
        gram=K[np.ix_(train,train)]
        cross=K[np.ix_(ix,train)]
        mu=y[train].mean()
        for reg,out in errors.items():
            alpha=solve(gram+float(reg)*np.eye(len(train)), y[train]-mu,assume_a='pos')
            pred=mu+cross@alpha
            out.append(float(np.sum((y[ix]-pred)**2)))
    return {key:float(1-sum(sse)/np.sum((y-y.mean())**2)) for key,sse in errors.items()}


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions')
    torch.set_num_threads(2)
    with np.load(DATA/'sample.npz') as f:
        h=f['h']
    T,E=oracle.process()
    b=np.full((len(h),144),1/144)
    for row in h.T:
        b=(b@T)*E.T[row]
        b/=b.sum(axis=1,keepdims=True)
    q=b@T@E
    entropy=-(b*np.log(b)).sum(1)
    m=b@np.exp(2j*np.pi*(np.arange(144)//12)/12)
    unit=m/abs(m)
    def distance(x):
        return squareform(pdist(x.astype(float),'sqeuclidean'))
    qd=distance(np.sqrt(q))
    out=dict(note='post-review, descriptive, pooled out-of-fold R2, four contiguous panels, no tuning',
        n=len(h),entropy_mean=float(entropy.mean()),entropy_std=float(entropy.std()),
        last_symbol=probes([distance(np.eye(36)[h[:,-1]])],entropy),
        oracle_direction=probes([distance(np.stack([unit.real,unit.imag],axis=1))],entropy),
        oracle_prediction=probes([qd],entropy),models={})
    info=json.loads((DATA/'identity.json').read_text())
    for key in MODEL:
        perm=np.asarray(info['checks'][key]['token_permutation'])
        with np.load(ROOT/'weights'/(key+'.npz')) as f:
            net={k:torch.from_numpy(f[k]) for k in f.files}
        raw=evaluate(h,perm,net,return_residual=True)
        with np.load(DATA/f'predictions_{key}.npz') as f:
            z=f['logits'][:,0].astype(float)
        p=np.exp(z-z.max(axis=1,keepdims=True))
        p/=p.sum(1,keepdims=True)
        r=distance(raw)
        rc=[]
        for ix in np.split(np.arange(len(h)),4):
            d=pdist(raw[ix])
            distances=[pdist(np.sqrt(v[ix])) for v in (b,q,p)]
            rc.append([float(spearmanr(l,r).statistic) for l,r in
                       [(d,distances[0]),(d,distances[1]),(d,distances[2]),(distances[0],distances[1])]])
        out['models'][key]=dict(hidden=probes([r],entropy),
                model_prediction=probes([distance(np.sqrt(p))],entropy),
                model_plus_hidden=probes([distance(np.sqrt(p)),r],entropy),
                oracle_plus_hidden=probes([qd,r],entropy),
                rho_panels=rc,rho_medians=np.median(rc,axis=0).tolist())
    out['rho_order']=['hidden_b','hidden_q','hidden_p','b_q']
    print(json.dumps(out,indent=2,allow_nan=False))


if __name__=='__main__':
    main()
