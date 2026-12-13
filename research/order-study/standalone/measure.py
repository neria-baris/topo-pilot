"""Primary and secondary per-history endpoints, with cross-checks."""
import numpy as np
import oracle, independent
from permutation_score import C, circular_residual, prob_x, components, checks


def measure(logq,z,a):
    e,d,I,G=components(logq,z,a)
    t,r=circular_residual(logq),circular_residual(z)
    m=(abs(r)**2).mean(1)
    cross=(r*t.conj()).real.mean(1)
    np.testing.assert_allclose(d,2*cross-m,atol=2e-14,rtol=0)
    removed=z-2*(r[:,:,None]*C.conj()).real
    assert np.max(abs(circular_residual(removed))) < 5e-13
    q,p,b=map(prob_x,(logq,z,removed))
    direct=(a[:,:,None]*q*np.log(p/b)).sum((1,2))
    mix=(a[:,:,None]*b).sum(1,keepdims=True)
    G0=(a[:,:,None]*q*np.log(b/mix)).sum((1,2))
    assert np.min(I-G0)>-1e-12
    return dict(e=e,d=d,I=I,G=G,G_removed=G0,direct_gain=direct,
                model_energy=m,cross=cross,d_T08=2*cross/.8-m/.8**2,
                d_T125=2*cross/1.25-m/1.25**2)


def assess(h,logq,a,z):
    vals=measure(logq,z,a)
    assert all(np.isfinite(v).all() and len(v)==len(h) for v in vals.values())
    ix=np.linspace(0,len(h)-1,4,dtype=int)
    checks=independent.verify(h[ix],logq[ix],a[ix],z[ix],{k:v[ix] for k,v in vals.items()})
    return vals,checks


def controls(h,logq,a):
    z=oracle.recency(h)
    # The unnormalized circular average is linear in assignments.
    b=oracle.expand(h)
    additive=(C[b]@(.75**np.arange(31,-1,-1)))
    additive=2*(additive[:,:,None]*C.conj()).real
    out={}
    for key,v in [('recency',z),('oracle',logq),('twice_oracle',2*logq),
                  ('additive',additive),('constant',np.zeros_like(logq))]:
        e,d,I,G=components(logq,v,a)
        out[key]=dict(S=float(d.mean()/e.mean()),G=float(G.mean()),I=float(I.mean()))
    assert abs(out['oracle']['S']-1)<1e-12
    for key in ('twice_oracle','constant','additive'):
        assert abs(out[key]['S'])<1e-10
    return out


if __name__=='__main__':
    checks()
    h=np.random.default_rng(1234).integers(0,36,(9,32),dtype=np.uint8)
    h[0,24:28]=3
    logq,a=oracle.evaluate(h)
    controls(h,logq,a)
    _,errors=assess(h,logq,a,oracle.recency(h))
    print('Independent checks on artificial data',errors)
