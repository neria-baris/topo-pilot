"""Post-review descriptive bridge on the unpermuted 2048 holdout histories.
Use four adjacent panels of 512 in draw order, no fitting, training or labels.
The reference direction is the exact posterior mean direction, not latent truth.
"""
import os
from pathlib import Path
import sys
import csv
import json
for v in ["OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"]:
    os.environ[v]='2'
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'audit'))
import numpy as np
from scipy.spatial.distance import pdist, squareform
from ripser import ripser
from check_loop import verify
from e4_output_check import agreement, softmax
from checkpoints import evaluate, oracle, MODEL, DATA, torch


def persistence(x):
    distances=pdist(x.astype(float))
    bars=ripser(squareform(distances),distance_matrix=True,maxdim=1,coeff=2)['dgms'][1]
    long_bar=float(np.max(bars[:,1]-bars[:,0],initial=0))
    return long_bar / np.quantile(distances[distances>0],.95)


def main():
    if not __debug__:
        raise RuntimeError('Do not disable assertions')
    torch.set_num_threads(2)
    with np.load(DATA/'sample.npz') as f:
        h=f['h']
    T,E=oracle.process()
    b=np.full((len(h),144),1/144)
    for row in h.T:
        b=(b@T)*E.T[row]
        b/=b.sum(axis=1,keepdims=True)
    q=b@T@E
    expected,_=oracle.evaluate(h)
    np.testing.assert_allclose(q,np.exp(expected[:,0,:]),atol=1e-13,rtol=0)
    m=b@np.exp(2j*np.pi*(np.arange(144)//12)/12)
    assert min(abs(m))>1e-10
    u=m/abs(m)
    ctr=oracle.CENTERS
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(['fit','panel','L_raw','L_model_hellinger','L_q_hellinger','L_b_hellinger',
                     'beta1','components','triangle_defect','same_class',
                     'angle_vs_belief','output_vs_belief','last_symbol_vs_belief'])
    panels=np.split(np.arange(len(h)),4)
    reference=[(persistence(np.sqrt(q[ix])),persistence(np.sqrt(b[ix]))) for ix in panels]
    info=json.loads((DATA/'identity.json').read_text())
    for key in MODEL:
        perm=np.asarray(info['checks'][key]['token_permutation'])
        with np.load(ROOT/'weights'/(key+'.npz')) as f:
            net={k:torch.from_numpy(f[k]) for k in f.files}
        hidden=evaluate(h,perm,net,return_residual=True)
        with np.load(DATA/f'predictions_{key}.npz') as f:
            scores=f['logits'][:,0]
        np.testing.assert_allclose(evaluate(h,perm,net),scores,atol=3e-5,rtol=1e-5)
        p=softmax(scores)
        for i,ix in enumerate(panels):
            t=u[ix]
            r=verify(hidden[ix],t)
            scale=pdist(hidden[ix].astype(float))
            L=(r[3]-r[2])/np.quantile(scale[scale>0],.95)
            writer.writerow([key,i+1,L,persistence(np.sqrt(p[ix])),*reference[i],
                             r[4],r[5],r[6],r[9],r[10],agreement(p[ix]@ctr,t),
                             agreement(ctr[h[ix,-1]],t)])
            sys.stdout.flush()


if __name__=='__main__':
    main()
