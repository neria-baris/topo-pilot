"""Exact integral periods for a marked cycle in an arbitrary finite flag filtration."""
import numpy as np
from math import gcd, cos, pi, sin
from itertools import combinations
from operator import itemgetter
from functools import reduce
def bezout(x,y):
    a,b,c,d=1,0,0,1
    while y:
        q=x//y; x,y=y,x-q*y;a,b,c,d=c,d,a-q*c,b-q*d
    return x,a,b
def add(x,y,c=1):
    z=x.copy()
    for k,v in y.items():
        u=z.get(k,0)+c*v
        if u:z[k]=u
        elif k in z:del z[k]
    return z
def restrict(rows,t):
    """All row forms are functions of unrestricted independent integer variables.
    Enforce one primitive equation t=0 by Bezout changes to a unimodular basis."""
    if not t:return 0
    i=min(t,key=lambda k:abs(t[k]))
    for j in t:
        if i==j: continue
        if t[j]%t[i]==0:continue
        a,b=t[i],t[j]
        g,h,k=bezout(a,b)
        for row in rows.values():
            u,v=row.pop(i,0),row.pop(j,0)
            if u or v:
                s,p=h*u+k*v,(-b*u+a*v)//g
                if s:row[i]=s
                if p:row[j]=p
        t[i]=g;t[j]=0
    del_i=t.pop(i)
    f={k:-v//del_i for k,v in t.items() if v}
    for key,row in rows.items():
        u=row.pop(i,0)
        if u and f:rows[key]=add(row,f,u)
    return 1
def profile(D):
    """Return [radius, integer d or -1 if not eligible, rational beta1] at every event."""
    n=len(D);edges=sorted((float(D[i,j]),i,j) for i,j in combinations(range(n),2))
    adj=[set() for i in range(n)]
    comp=list(range(n))
    rows={};gaps=n;cycles=0;out=[]
    for c,(r,i,j) in enumerate(edges):
        rows[i,j]={c:1}
        if j-i in (1,n-1):gaps-=1
        if comp[j]==comp[i]:cycles+=1
        else:comp=[comp[i] if m==comp[j] else m for m in comp]
        for k in sorted(adj[i]&adj[j]):
            a,b,d=sorted((i,j,k))
            u=add(add(rows[a,b],rows[b,d]),rows[a,d],-1)
            cycles-=restrict(rows,u)
        adj[i].add(j);adj[j].add(i)
        if c+1<len(edges) and edges[c+1][0]==r:continue
        if gaps:d=-1
        else:
            g=reduce(add,[rows[k,k+1] for k in range(n-1)],{})
            d=gcd(*add(g,rows[0,n-1],-1).values())
        assert cycles>=0 and not (d>0 and cycles==0)
        if out and out[-1][1]>=0:assert d==0 or (out[-1][1]>0 and d%out[-1][1]==0)
        out.append([r,d,cycles])
    assert out[-1][1:]==[0,0]
    return out
def widths(p):
    l=p[-1][0] or 1
    def width(test):
        return sum((b[0]-a[0])/l for a,b in zip(p,p[1:]) if test(a[1],a[2]))
    return [width(lambda d,b:d==1),width(lambda d,b:d==2),width(lambda d,b:d>0),
            width(lambda d,b:b>0)]
def stats(z,save=False):
    n=len(z)
    D=np.linalg.norm(z[:,None,:]-z[None,:,:],axis=2)
    p=profile(D)
    A,B=np.sqrt(2*np.sum(abs(np.fft.rfft(z,axis=0,norm='forward')[1:3])**2,axis=1))
    j=np.minimum(np.arange(n),n-np.arange(n))
    h=2*np.hypot(A*np.sin(np.pi*j/n),B*np.sin(2*np.pi*j/n))
    err=float(np.max(abs(D-h[(np.arange(n)[:,None]-np.arange(n))%n])))
    assert n==12
    L=max(h[1],h[5],h[6]);U=min(h[3],h[4])
    diam=D.max() or 1
    w1,w2,alive,anycycle=widths(p)
    bound=max(0.,(U-L-2*err)/diam)
    assert bound<=w2+1e-9
    return dict(W1=w1,W2=w2,alive=alive,anycycle=anycycle,A=A,B=B,diam=D.max(),err=err,
                ratio=(B/A)**2 if A>0 else None,ideal2=max(0.,(U-L)/diam),bound2=bound,
                events=p if save else None)
