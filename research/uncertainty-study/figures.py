"""Render diagnostics strictly from the committed rows; no model/data generation."""
from pathlib import Path
import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from matplotlib.patches import Rectangle
import matplotlib.colors as C
matplotlib.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'axes.edgecolor':'#7c8589','xtick.color':'#203038','ytick.color':'#203038'})
def main():
    fig, axes=plt.subplots(1,2,figsize=(7,2.65),sharey=True,constrained_layout=True)
    for w,title,ax,col in zip(['angle','radius'],['A   Rotate','B   Rescale'],axes,['#007369','#af440a']):
        arr=np.vstack([np.load(p)[w+'_ACG_i'] for p in sorted(Path('results').glob('841*.npz'))]); a,c,g=arr.T
        ax.set_title(title,loc='left',fontweight=600,color=col)
        ax.hexbin(g,c,gridsize=54,extent=(0,2,-.1,1),mincnt=1,bins='log',cmap=C.LinearSegmentedColormap.from_list('dose',['#e6e9eb',col,'#102736']))
        ax.add_patch(Rectangle((.75,.8),.5,.2,fill=False,ec='#1f2431',ls='--',lw=1.25))
        ax.plot([1],[1],'+',c='black',markersize=8)
        ax.set(xlim=(0,2),ylim=(-.1,1.045),xlabel='Response size relative to filter  Gᵢ')
        ax.set_xticks([0,.5,1,1.5,2])
        ax.set_yticks([0,.25,.5,.75,1])
        ax.text(.04,.09,f'{len(g):,} histories\n{int(((g>2)|(c<-.1)).sum())} outside axes',transform=ax.transAxes,fontsize=8,ha='left')
    axes[0].set_ylabel('Directional agreement  Cᵢ')
    fig.savefig('paper/histories.pdf',metadata={'CreationDate':None});plt.close()
    fig,axes=plt.subplots(2,3,figsize=(7,3.55),constrained_layout=True)
    data=np.load("results/842101.npz")
    for i,(v,title) in enumerate([("joint","Exact joint law"),("dpP","Product-trained"),("dpJ","Joint-trained")]):
        d=2*data[v][0].reshape(6,6)
        ax=axes[0,i]
        im=ax.imshow(d,cmap='PuOr',vmin=-.027,vmax=.027)
        ax.set(title=title,yticks=[0,5],xticks=[0,5],xlabel='v')
        if i==0:ax.set_ylabel('u')
    cbar=fig.colorbar(im,ax=axes[0,:],shrink=.78,pad=.01,ticks=[-.02,0,.02])
    cbar.set_label('Difference')
    for ax,(ks,title) in zip(axes[1,:],[(('last','init'),'Controls'),(('stateP','stateJ'),'Hidden state'),(('outputP','outputJ'),'Predicted law')]):
        for j,k in enumerate(ks):
            for s,p in enumerate(sorted(Path('results').glob('842*.json'))):
                b=json.load(open(p))['probes'][k]
                y=j+.14*(s-.5)
                ax.plot(b['bounds'],[y,y],lw=1.2,color='k')
                ax.plot(b['R2'],y,'os'[s],ms=4,color=['#a34110','#08665e'][j])
        ax.set_title(title,loc='left',fontsize=10)
        ax.set(yticks=[0,1],yticklabels=['Last','Init.'] if ks[0]=='last' else ['P','J'],xlim=(0,1.035),ylim=(-.5,1.5),xlabel='Held-out R²')
        ax.set_xticks([0,.5,1])
        ax.grid(axis='x',color='#dddddd',lw=.55)
    fig.savefig('paper/pairs.pdf',metadata={'CreationDate':None});plt.close()
if __name__=='__main__': main()

