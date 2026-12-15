"""Independent replay of marked degrees: integer Smith form, no import of topology/world or training.
Checks endpoints of constant d segments. For an eligible cycle dZ is nested, forcing all intervening values.
"""
from pathlib import Path
import numpy as np,csv,json,sys,itertools,math
from sympy import Matrix,ZZ
from sympy.matrices.normalforms import smith_normal_form
from functools import lru_cache
@lru_cache(maxsize=None)
def smith(edges):
    n=12
    E={e:j for j,e in enumerate(e for e in edges if e[1]!=e[0]+1)}
    rows=[]
    for i,j,k in itertools.combinations(range(n),3):
        if (i,j) in edges and (j,k) in edges and (i,k) in edges:
            v=[0]*len(E)
            for e,c in [((i,j),1),((j,k),1),((i,k),-1)]:
                if e in E:v[E[e]]=c
            rows.append(v)
    def inv(rows):
        if not rows:return 0,1
        A=smith_normal_form(Matrix(rows),domain=ZZ)
        vals=[abs(int(x)) for x in A.diagonal() if x]
        return len(vals),math.prod(vals)
    k,t=inv(rows);c=[0]*len(E);c[E[(0,n-1)]]=1
    l,u=inv(rows+[c])
    return (0 if k==l else u//t),len(E)-k
def verify(base):
    table=list(csv.DictReader(open(f'data/{base}.csv')))
    records=json.loads(Path(f'data/{base}.json').read_text())
    inputs=np.load(f'data/{base}.npz')
    x,y,z,w,init,w0=map(inputs.__getitem__,('h','q','z','w','init','w0'));z=z.astype(float);init=init.astype(float)
    def prob(a):b=np.exp(a-a.max(-1,keepdims=True));return b/b.sum(-1,keepdims=True)
    def act(z,w):
        A=w@np.exp(1j*np.repeat(np.arange(6),6)*np.pi/3);B=np.stack([A.real,A.imag],axis=1)
        return z@B@np.linalg.inv(B.T@B)@B.T
    def loss(u,q):return -(q*np.log(prob(u@w))).sum()/len(q)
    f=dict(state=z,init=init,last=np.eye(36)[x[:,-1]],hist=np.eye(36)[x].mean(1),active=act(z,w),
        other=z-act(z,w),target=y,output=prob(z@w),init_active=act(init,w0))
    tests=0
    for row in table:
        j=int(row['panel']);sl=slice(j*6144,(j+1)*6144)
        key=row['name']
        if key.startswith('perm'):continue
        p=records[f'{j}:{key}']
        zz=f[key][sl].reshape(12,512,-1).mean(1)
        D=np.linalg.norm(zz[:,None,:]-zz[None,:,:],axis=-1)
        radii=sorted(set(D[np.triu_indices(12,1)].tolist()))
        assert abs(max(radii)-float(row['diam']))<1e-10
        assert np.allclose(radii,[u[0] for u in p],atol=1e-10,rtol=0)
        need=max(D[i,(i+1)%12] for i in range(12))
        for i,(r,d,b) in enumerate(p):
            assert (radii[i]>=need)==(d>=0)
            if d<0:continue
            if i>0 and i+1<len(p) and p[i-1][1]==d==p[i+1][1]:continue
            E=tuple((l,r) for l,r in itertools.combinations(range(12),2) if D[l,r]<=radii[i])
            assert smith(E)==(d,b),(base,key,i,d,b,smith(E))
            tests+=1
        for a in (1,2):
            t=sum(p[i+1][0]-s[0] for i,s in enumerate(p[:-1]) if s[1]==a)/max(radii)
            assert abs(float(row[f'W{a}'])-t)<1e-10
        if key=='state':
            q=y[sl];ker=z[sl]-f['active'][sl]
            assert abs(1-(loss(z[sl],q)+(q*np.log(q)).sum()/len(q))/(np.log(36)+(q*np.log(q)).sum()/len(q))-float(row['fit']))<1e-9
            for mode in ('active','other','full'):
                scores=[]
                for s in (0,3,-3,6):
                    ix=(np.arange(6144)+s*512)%6144+(1-j)*6144
                    m=f['active'][ix]+ker if mode=='active' else f['other'][ix]+f['active'][sl] if mode=='other' else z[ix]
                    scores.append(loss(m,q))
                assert abs(float(row[f'{mode}6'])-scores[3]+scores[0])<1e-10
                assert abs(float(row[f'{mode}3'])-(scores[1]+scores[2])/2+scores[0])<1e-10
    print(base,'verified: paired swaps, relative KL, 18 marked profiles;',tests,'Smith cross-checks',flush=True)
if __name__=='__main__':
    for f in sorted(Path('data').glob('*.csv')):
        if not sys.argv[1:] or f.stem[-2:] in sys.argv[1:] or f.stem[-1:] in sys.argv[1:]:verify(f.stem)
