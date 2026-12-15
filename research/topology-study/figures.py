"""Paper figures, based solely on saved tables and states."""
import numpy as np, matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from pathlib import Path
import csv
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,
                     'axes.spines.right':False,'pdf.fonttype':42,'axes.titlesize':10,'axes.titleweight':'bold'})
teal='#086764';amber='#b9481e';ink='#22334b';grey='#71767f'
rows=[r for p in sorted(Path('data').glob('*.csv')) for r in csv.DictReader(p.open())]
fig,ax=plt.subplots(1,3,figsize=(7.2,2.45),layout='constrained')
for a,arm,title in zip(ax,('C1','C2','S1'),('C1  •  cylinder','C2  •  cylinder','S1  •  square')):
    d=np.load('data/92701'+arm+'.npz')
    z=d['z'][:6144].astype(float).reshape(12,512,128).mean(1);w=d['w']
    u=w@np.exp(1j*np.repeat(np.arange(6),6)*np.pi/3)
    M=np.stack([u.real,u.imag],axis=1)
    v,s,t=np.linalg.svd(M,full_matrices=False);p=z@v@t
    p-=p.mean(0);p/=np.linalg.norm(p,axis=1).max()
    a.set_title(title,color=ink)
    a.set_xlim(-1.27,1.27);a.set_ylim(-1.27,1.27);a.set_aspect('equal');a.axis('off')
    a.plot([0,0],[-1,1],color='#edecec',lw=.8);a.plot([-1,1],[0,0],color='#edecec',lw=.8)
    for i in range(12):
        idx=[i,(i+1)%12];col=teal if i<6 else amber
        if arm=='S1' and i==11:a.plot(*p[idx].T,ls='--',c=grey,lw=1.7);continue
        a.plot(*p[idx].T,color=col,lw=2,alpha=.85,ls='--' if arm=='C2' and i>=6 else '-')
    for i in range(12):
        a.scatter(*p[i],c=teal if i<6 else amber,s=14,zorder=3)
        ind=1.18 if arm!='C2' or i<6 else .73
        a.text(*(p[i]*ind),str(i),ha='center',va='center',fontsize=8,color=ink)
fig.savefig('paper/paths.pdf',bbox_inches='tight',pad_inches=.04);plt.close(fig)
fig,ax=plt.subplots(1,2,figsize=(7.3,3.25),layout='constrained')
for a,arm,x,title in zip(ax,('C1','C2'),('W1','W2'),('C1  •  primitive width','C2  •  double width')):
    a.set_title(title,color=ink)
    for i,(key,lab) in enumerate([('last','Last symbol'),('hist','Unigram'),('init','Initial state'),('target','Bayes target'),('output','Network output'),('state','Trained state'),('active','Active plane'),('other','Complement')]):
        allrows=[r for r in rows if r['arm']==arm and r['name']==key]
        vals=np.array([float(r[x]) for r in allrows])
        color=teal if arm=='C1' else amber
        ind=i+np.tile([-.06,.06],3)+np.repeat([-.16,0,.16],2)
        a.hlines(i,min(vals),max(vals),lw=1.4,color=color)
        a.scatter(vals,ind,s=14,c=color,zorder=3,edgecolors='white',linewidths=.25)
    a.axvline(.1,lw=.8,color=grey,ls='--')
    a.set_xlim(-.028,.65);a.set_ylim(7.55,-.6);a.set_xticks([0,.1,.2,.3,.4,.5,.6])
    a.set_yticks(range(8),['Last symbol','Unigram','Initial state','Bayes target','Network output','Trained state','Active plane','Complement'] if arm=='C1' else ['']*8)
    a.set_xlabel('Fraction of diameter')
    a.grid(axis='x',color='#dfdfdf',alpha=.8)
    a.tick_params(length=0);a.spines['left'].set_visible(False)
fig.savefig('paper/widths.pdf',bbox_inches='tight',pad_inches=.04);plt.close(fig)
