from world import *
from topology import stats
from scipy.special import softmax,log_softmax
import json,csv
def mean(z):return z.reshape(12,512,-1).mean(1)
def ce(q,z):return float(-(q*log_softmax(z,axis=1)).sum(1).mean())
def swap(q,z,t,p,w):
    src=z@p
    out={}
    for mode in ('full','active','other'):
        vals={}
        for s in (0,3,-3,6):
            donor=np.roll(t,-512*s,axis=0)
            v={'full':donor,'active':z+(donor-z)@p,'other':donor-(donor-z)@p}[mode]
            vals[s]=ce(q,v@w)
        out[mode+'0']=vals[0]
        out[mode+'3']=(vals[3]+vals[-3])/2-vals[0]
        out[mode+'6']=vals[6]-vals[0]
    return out
def projector(w):
    a=np.repeat(np.arange(6),6)
    phi=2*np.pi*a/6
    b=np.array([np.cos(phi),np.sin(phi)]).T
    u=w@b
    assert np.linalg.matrix_rank(u)==2
    Q=np.linalg.qr(u)[0]
    return Q@Q.T
def process(seed,arm):
    check();check('EVAL.sha256')
    say('evaluation',seed,arm)
    base=f'{seed}{arm}'
    weights=np.load(f'models/{base}.npz',allow_pickle=False)
    m=model(seed).eval()
    H=[histories(arm,seed,12*512,seed+off,True) for off in (30000,40000)]
    h=np.vstack(H);x=tokens(h,seed)
    def run_net():
        with torch.no_grad():
            z=[];lg=[]
            for batch in x.split(128):
                val=m(batch,return_hooks=('ln_final_out',))
                z.append(val.hooks['ln_final_out'][:,-1].double().numpy())
                lg.append(val.logits[:,-1,perm(seed)].double().numpy())
            w=m.unembed.weight.detach().double().numpy()[perm(seed)].T
            z=np.vstack(z); assert abs(z@w-np.vstack(lg)).max()<1e-5
            return z,w,projector(w)
    init,w0,p0=run_net()
    m.load_state_dict({k:torch.from_numpy(weights[k]) for k in weights.files},strict=True)
    z,w,p=run_net()
    target=predict(arm,seed,h)
    np.savez_compressed(f'data/{base}.npz',h=h,q=target,z=z.astype('f'),init=init.astype('f'),w=w,w0=w0)
    rows=[];events={}
    for j in range(2):
        sl=slice(j*6144,(j+1)*6144);other=slice((1-j)*6144,(2-j)*6144)
        hs,zz,q,z0=h[sl],z[sl],target[sl],init[sl]
        logit=zz@w
        D=ce(q,logit)-ce(q,np.log(q));U=np.log(36)-ce(q,np.log(q))
        record=dict(seed=seed,arm=arm,panel=j,kl=D,uniform=U,fit=1-D/U,
                    **swap(q,zz,z[other],p,w))
        Z=dict(last=np.eye(36)[hs[:,-1]],hist=np.eye(36)[hs].mean(1),target=q,
               init=z0,init_active=z0@p0,state=zz,active=zz@p,other=zz-zz@p,output=softmax(logit,axis=1))
        for key,features in Z.items():
            r=stats(mean(features),save=True)
            events[f'{j}:{key}']=r.pop('events')
            rows.append(dict(**record,name=key,**r))
        rng=np.random.default_rng(seed+55000+j);zbar=mean(zz)
        for k in range(32):
            r=stats(zbar[rng.permutation(12)]);r.pop('events')
            rows.append(dict(**record,name=f'perm{k:02d}',**r))
    with open(f'data/{base}.csv','w') as f:
        csvfile=csv.DictWriter(f,fieldnames=list(rows[0]));csvfile.writeheader();csvfile.writerows(rows)
    Path(f'data/{base}.json').write_text(json.dumps(events))
    say('complete',base)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        if arg=='A':
            for seed in (841301,841302,841401,841402):process(seed,arg)
        else:
            for seed in (92701,92702,92703):process(seed,arg)
