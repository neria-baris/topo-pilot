"""Independent arithmetic audit of released test sufficient statistics. Does not train."""
from pathlib import Path
import json, hashlib, numpy as np
base=Path(__file__).resolve().parent
def same(x,y):
    np.testing.assert_allclose(x,y,atol=1e-10,rtol=1e-10)
def scores(x,y):
    X=x.ravel();Y=y.ravel()
    g=np.linalg.norm(X)/np.linalg.norm(Y)
    c=(X@Y)/(np.linalg.norm(X)*np.linalg.norm(Y))
    return np.array([c*g,c,g])
def r2(y,z):
    return 1-np.sum((y-z)**2)/np.sum((y-y.mean(0))**2)
if __name__=='__main__':
    assert __debug__
    for lock in ('LOCK.sha256','ANALYSIS.sha256'):
        for line in (base/lock).read_text().splitlines():
            h,f=line.split();assert hashlib.sha256((base/f).read_bytes()).hexdigest()==h
    assert len(list((base/'results').glob('*.json')))==6
    for jf in sorted((base/'results').glob('*.json')):
        a=json.loads(jf.read_text())
        z=np.load(jf.with_suffix('.npz'),allow_pickle=False)
        if 'KL' in a:
            for mode in ('angle','radius'):
                x=z[mode+'_dp'];y=z[mode+'_dq']
                assert len(x)==a['n']==sum(z['keep']) and x.shape==y.shape
                same(scores(x,y),[a[mode][k] for k in 'ACG'])
                cr=(x*y).sum(1)/np.linalg.norm(x,axis=1)/np.linalg.norm(y,axis=1)
                g=np.linalg.norm(x,axis=1)/np.linalg.norm(y,axis=1)
                same(np.mean((cr>=.8)&(abs(g-1)<=.25)),a[mode]['calibrated'])
                same(z[mode+'_ACG_i'],np.c_[cr*g,cr,g])
            t=z['temperature']; t/=np.linalg.norm(t,axis=1,keepdims=True)
            perp=lambda u:u-np.einsum('ij,ij->i',t,u)[:,None]*t
            same(scores(perp(x),perp(y)),[a[mode]['residual'][k] for k in 'ACG'])
            for tag,y in [('certainty',np.linalg.norm(z['M1'],axis=1)),('entropy',z['uncertainty'])]:
                for probe,params in a[tag].items():same(r2(y,z[tag+'_'+probe].ravel()),params['R2'])
            assert a['valid'] and a['angle_pass'] and a['beyond_temperature']
        else:
            for probe,params in a['probes'].items():same(r2(z['M1'],z['M_'+probe]),params['R2'])
            wave=np.exp(1j*np.arange(6)*np.pi/3)
            for tag,q in [('exact',z['joint']),('P',z['dpP']),('J',z['dpJ'])]:
                y=q.reshape(-1,6,6)
                zz=((y[:,::2,:]-y[:,1::2,:]).sum(1)@wave)/.24
                M=np.c_[zz.real,zz.imag]
                if tag=='exact':same(M,z['M1'])
                else:same(r2(z['M1'],M),a[tag]['direct_R2'])
        print('PASS',jf.name)

