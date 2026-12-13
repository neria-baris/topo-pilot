"""Post-review controls on the used sample. No new decision or model training.
Fit a separate saturated item-by-slot multinomial-logit family per group.
Use exact order probabilities and the horizontal task for every reported loss.
"""
from pathlib import Path
import sys
import json
import os
for setting in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[setting]='2'
import numpy as np
from ipf_check import project as reference

ROOT=Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'standalone'))
from permutation_score import D, prob_x, circular_residual, C
import oracle

DATA=ROOT/'standalone'/'records'
X=np.linalg.svd(D,full_matrices=False)[0][:,:10]
np.testing.assert_allclose(X@X.T@D, D, atol=1e-12)
XX=X[:,:,None]*X[:,None,:]


def additive(t,a):
    """Newton solution in an orthonormal design with class six as reference."""
    prediction=[]
    for left in range(0,len(t),64):
        q=t[left:left+64]
        w=a[left:left+64,:,None]
        b=X.T@np.log(q[:,:,:5]/q[:,:,5:])
        for _ in range(18):
            z=X@b
            u=np.exp(z)
            p=np.concatenate([u,np.ones_like(u[:,:,:1])],axis=2)
            p/=p.sum(2,keepdims=True)
            grad=(X.T@(w*(p-q)[:,:,:5])).reshape(len(q),50,1)
            if abs(grad).max()<2e-14:
                break
            f=p[:,:,:5,None]
            covariance=f*(np.eye(5)-f.swapaxes(2,3))
            H=np.einsum('tij,ntkl->nikjl', XX, w[:,:,:,None]*covariance,
                        optimize=True).reshape(len(q),50,50)
            b-=np.linalg.solve(H,grad).reshape(b.shape)
        else:
            raise ArithmeticError('Newton projection did not converge')
        assert abs(D.T@(w*(p-q))).max()<1e-12
        prediction.append(p)
    return np.concatenate(prediction)


def bootstrap(values):
    keys=list(values)
    v=np.stack([values[k] for k in keys],axis=1)
    n=len(v)
    rng=np.random.Generator(np.random.PCG64(2026121301))
    means=np.concatenate([v[rng.integers(0,n,size=(100,n))].mean(1) for _ in range(200)])
    def report(x,t):
        return dict(estimate=float(x),ci95=np.quantile(t,[.025,.975]).tolist())
    results={k:report(x,s) for k,x,s in zip(keys,v.mean(0),means.T)}
    for key in ['additive_value','edited_oracle_loss','recency_G','620611_G','620612_G','620613_G']:
        results[key+'_over_I']=report(v[:,keys.index(key)].mean()/v[:,0].mean(),
                                      means[:,keys.index(key)]/means[:,0])
    return results


def analyze():
    with np.load(DATA/'sample.npz') as f:
        h=f['h']
    base=json.loads((DATA/'results.json').read_text())
    z,a=oracle.evaluate(h)
    q=prob_x(z)
    weights=a[:,:,None]
    def mix(p):
        return (weights*p).sum(1,keepdims=True)
    def risk(p):
        return (weights*q*np.log(q/p)).sum((1,2))
    def gain(p):
        return risk(mix(p))-risk(p)
    I=risk(mix(q))
    star=additive(q,a)
    np.testing.assert_allclose(mix(star),mix(q),atol=1e-12,rtol=0)
    np.testing.assert_allclose(gain(star), I-risk(star),atol=1e-13,rtol=0)
    assert np.all(risk(star)>=-1e-14) and np.all(gain(star)>=-1e-14)
    indices=np.unique(np.r_[np.arange(0,len(q),37),np.argmax(risk(star)),np.argmin(a)//24])
    diff=abs(reference(q[indices],a[indices])-star[indices]).max()
    assert diff < 1e-10
    edited=prob_x(z-2*(circular_residual(z)[:,:,None]*C.conj()).real)
    values=dict(I=I,additive_risk=risk(star),additive_value=gain(star),
                edited_oracle_loss=risk(edited),edited_oracle_G_change=I-gain(edited))
    counts=np.array([len(set(map(bytes,block))) for block in oracle.expand(h)[:,:,24:28]])
    groups={}
    gap_errors={}
    for key in ['recency',*base['models']]:
        if key=='recency':
            p=prob_x(oracle.recency(h))
            recorded=base['controls']['recency']
        else:
            with np.load(DATA/f'predictions_{key}.npz') as f:
                p=prob_x(f['logits'].astype(float))
            recorded=base['models'][key]
        g=gain(p)
        L=risk(p)
        M=(mix(q)*np.log(mix(q)/mix(p))).sum((1,2))
        gap_errors[key]=float(abs(I-g-(L-M)).max())
        assert gap_errors[key]<1e-13
        np.testing.assert_allclose(g.mean(),recorded['G'],atol=1e-13,rtol=0)
        values.update({key+'_G':g,key+'_risk':L,key+'_common_gain':I-L,
                       key+'_mixture_KL':M})
        if key!='recency':
            values[key+'_G_minus_recency']=g-values['recency_G']
            projected=additive(p,a)
            np.testing.assert_allclose(mix(p),mix(projected),atol=1e-12,rtol=0)
            values[key+'_G_minus_projected']=g-gain(projected)
            np.testing.assert_allclose(g-gain(projected),risk(projected)-L,atol=1e-13,rtol=0)
    for num in sorted(set(counts)):
        ix=counts==num
        groups[str(num)]={'n':int(ix.sum()),**{k:float(w[ix].mean()) for k,w in values.items()}}
    return dict(status='exploratory, reused holdout, history-level paired percentile intervals',
                resamples=20000,seed=2026121301,ipf_groups=len(indices),ipf_max_error=float(diff),
                identity_max_errors=gap_errors,statistics=bootstrap(values),by_unique_orders=groups)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    print(json.dumps(analyze(),indent=2,allow_nan=False))
