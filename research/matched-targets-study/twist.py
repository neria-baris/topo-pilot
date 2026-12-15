"""Exact finite observation laws for an orientable and a twisted surface.

Counts are integers; the p=0 and first-step formula are proved in THEORY.md.
The output is not a network result and makes no inference about representation.
"""
from collections import Counter
from fractions import Fraction
from math import gcd

MOVES = ((0,0), (1,0), (-1,0), (0,1), (0,-1))


def law(m, h, p, twist):
    aa, bb = p.numerator, p.denominator
    obs = Counter()

    def emit(x, y, past, steps, factor):
        for token, weight in [((x,-1), bb-aa), ((x,y), aa)]:
            if not weight:
                continue
            seen = past+(token,)
            if steps == 0:
                obs[seen] += factor*weight
            else:
                for dx, dy in MOVES:
                    u, v = x+dx, y+dy
                    if twist and (u < 0 or u >= m):
                        v = -v
                    emit(u % m, v % m, seen, steps-1, factor*weight)

    for x in range(m):
        for y in range(m):
            emit(x,y,(),h,1)
    den = m*m*bb**(h+1)*5**h
    if sum(obs.values()) != den:
        raise ArithmeticError("mass does not sum to one")
    return obs, den


def tv(m, h, p):
    u, du = law(m,h,p,False)
    v, dv = law(m,h,p,True)
    if du != dv:
        raise ArithmeticError("different denominator")
    return Fraction(sum(abs(u[k]-v[k]) for k in u.keys() | v.keys()),2*du)


def parity_bound(m, h, p):
    # state: horizontal column, seam parity, whether we have revealed parity 0/1
    cnt = Counter({(x,0,0): 1 for x in range(m)})
    weight = ((False,p.denominator-p.numerator),(True,p.numerator))
    for t in range(h+1):
        nxt = Counter()
        for (x,j,s),mass in cnt.items():
            for reveal,k in weight:
                if not k:
                    continue
                after = s | ((1<<j) if reveal else 0)
                if t == h:
                    nxt[x,j,after] += k*mass
                else:
                    for dx,dy in MOVES:
                        a=x+dx
                        nxt[a % m, j ^ int(not 0 <= a < m),after] += k*mass
        cnt = nxt
    return Fraction(sum(v for (x,j,s),v in cnt.items() if s==3),
                    m*5**h*p.denominator**(h+1))


def main():
    print("side,steps,p,exact_tv,parity_bound,optimal_balanced_accuracy")
    for m in (3,4):
        for p in map(Fraction,("0",".25",".5","1")):
            for h in range(4):
                d, bound = tv(m,h,p), parity_bound(m,h,p)
                if not (0 <= d <= bound <= 1):
                    raise ArithmeticError("coupling bound failed")
                if (p==0 or h==0) and d != 0:
                    raise ArithmeticError("nonidentifiability failed")
                if h == 1:
                    expected = Fraction(2*(m-gcd(m,2)),5*m*m)*p*p
                    if d != expected:
                        raise ArithmeticError("single-transition identity failed")
                print(m,h,p,d,bound,(1+d)/2,sep=",")


if __name__=="__main__":
    main()

