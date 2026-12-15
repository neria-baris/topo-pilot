from pathlib import Path
from statistics import median
import csv,json,sys
rows=[r for p in sorted(Path('data').glob('*.csv')) for r in csv.DictReader(p.open())]
assert len(rows)==1312
def summar(a,f,key):
    vs=[float(r[key]) for r in rows if r['arm']==a and (r['name']==f or (f=='perm' and r['name'].startswith('perm')))]
    return '%.5g [%.5g,%.5g]'%(median(vs),min(vs),max(vs))
def get(a,s,p,f,key):
    return float(next(r[key] for r in rows if r['arm']==a and int(r['seed'])==s and int(r['panel'])==p and r['name']==f))
for a in ('C1','C2','F2','S1','A'):
    print(a)
    for f in ('last','hist','target','init','init_active','state','active','other','output','perm'):
        print(f,*(summar(a,f,key) for key in ('W1','W2','bound2','anycycle')))
    print('Fit/use',*(key+' '+summar(a,'active',key) for key in ('kl','uniform','fit','active3','active6','full3','full6','other3','other6')))
gates=[]
for seed in (92701,92702,92703):
    for panel in range(2):
        v=lambda a,f,k:get(a,seed,panel,f,k)
        w=lambda a,f='active',i=2:v(a,f,'W'+str(i))
        j=lambda a,s:v(a,'active','active'+str(s))
        p=w('C1',i=1)>=.1 and w('C2')>=.1 and w('C2')-w('C1')>=.1 and min(v(a,'active','fit') for a in ('C1','C2'))>=.5
        s=w('C2','state')>=.1 and w('C2','state')-w('C1','state')>=.1
        f=w('F2','state')>=.1
        g=all(w('C1','state',1)-w('C1',c,1)>=.05 for c in ('init','last','hist','target'))
        u=j('C1',6)>=.01 and j('C2',3)>=.005 and abs(j('C2',6))<=.25*j('C2',3)
        gates.append(dict(seed=seed,panel=panel,H=p,Hstate=s,Hfold=f,Hgain=g,Huse=u))
        print(gates[-1])
print('pass if all:',{k:all(g[k] for g in gates) for k in gates[0] if k.startswith('H')})
