"""Finite certificate checks of the two-band H1 proposition. Not a proof."""
import numpy as np,itertools
from topology import profile
def predicted(m,a,b):
    if b<0:return (1,1) if 3*a<2*m else (0,0)
    if b==0:return (1,m+1) if 2*a<m else (0,0)
    return (2,1) if 2*a+b<m else (0,0)
def check():
    count=0
    for m in range(4,16):
        n=2*m;s=abs(np.arange(n)[:,None]-np.arange(n)[None,:]);s=np.minimum(n-s,s)
        for a in range(1,m):
            for b in range(-1,min(a,m-1-a)+1):
                D=np.where((s<=a)|(s>=m-b),1.,2.)
                p=profile(D)
                assert tuple(p[0][1:])==predicted(m,a,b),(m,a,b,p)
                count+=1
    print('Two-band integral profiles agree for',count,'graphs')
    # Dense n=12 scan plus special ratios using exact symbolic chord ordering
    from fractions import Fraction as F
    def sign(a,b): # a + sqrt(3) b
        if a==0:return (b>0)-(b<0)
        if a<0:return -sign(-a,-b)
        return 1 if b>=0 or a*a>3*b*b else -1
    def rank(z,v):return sum(sign(z[0]-w[0],z[1]-w[1])>0 for w in v)
    checks=0
    s=abs(np.arange(12)[:,None]-np.arange(12)[None,:]);s=np.minimum(s,12-s)
    for a,b in [(F(1),F(j,100)) for j in range(601)]+[(F(0),F(1))]:
        v=[(2*a+b,-a),(a+3*b,0),(2*a+4*b,0),(3*a+3*b,0),(2*a+b,a),(4*a,0)]
        h=[0]+[rank(z,v)+1 for z in v]
        low=max(h[1],h[5],h[6]);high=min(h[3],h[4])
        assert (low<high)==(3*b*b>a*a)
        p=profile(np.asarray(h)[s])
        for r,d,z in p:assert (d==2)==(low<=r<high)
        checks+=1
    print('Mixed harmonics exact order checks',checks)
if __name__=='__main__':check()
