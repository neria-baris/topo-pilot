"""Pre-evaluation implementation of F1; no model selection or threshold tuning."""
from core import *
from scipy.special import softmax, xlogy
from solver import _damped_newton
from collections import defaultdict
norm=lambda x:np.linalg.norm(x,axis=-1)
sq=lambda x:np.square(x).sum(-1)
ent=lambda x:-xlogy(x,x).sum(-1)
kl=lambda x,y:(x*np.log(x/y)).sum(-1)
def desc(x):return dict(mean=np.mean(x),q10=np.percentile(x,10),median=np.median(x),q90=np.percentile(x,90))
def ci(x):return np.percentile(x,[2.5,97.5]).tolist()
def cor(a,b):return float(np.corrcoef(a,b)[0,1])
def clean(x):
    if isinstance(x,np.ndarray):return clean(x.tolist())
    if isinstance(x,(float,np.floating)):return float(x) if np.isfinite(x) else None
    if isinstance(x,(np.bool_,bool)):return bool(x)
    if isinstance(x,(list,tuple)):return [clean(z) for z in x]
    if isinstance(x,(dict,defaultdict)):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(int,np.integer)):return int(x)
    return x
def fetch(k,arm):
    m=model(k)
    if arm!='init':
        with np.load(f'models/{k}{arm}.npz',allow_pickle=False) as f:
            m.load_state_dict({s:torch.from_numpy(f[s]) for s in f.files})
    return m.eval()
@torch.inference_mode()
def states(h,k,m):
    o=[]
    for x in tokens(h,k).split(128):
        out=m(x,return_hooks=('resid_post_3',))
        o.append(torch.cat([out.hooks['resid_post_3'][:,-1],canonical(out.logits[:,-1],k)],1).double().numpy())
    d=np.vstack(o)
    return d[:,:128],d[:,128:]
def dataset(k,B=False):
    h=np.vstack([sample(4096,k+i,sigma(k),32) for i in (30000,40000)])
    if B:h=np.vstack((h,shift(h)))
    unique=lambda a:set(map(bytes,a))
    train=sample(131072,k+10000,sigma(k),33)
    assert not unique(train[:,:32])&unique(h)
    assert len(unique(h))==len(h)
    return h,filtering(h,sigma(k))
def tilt(b,tgt):
    # KKT tilt conditional on y. c(theta) on the 12 regular polygon vertices.
    normals=np.c_[np.cos(TH+np.pi/12),np.sin(TH+np.pi/12)]
    inside=(tgt@normals.T).max(1)<np.cos(np.pi/12)
    bb=b[inside].reshape(-1,12,12)
    my=bb.sum(1)
    def W(z,ii):
        w=(z@U.T)
        w=bb[ii]*np.exp(w-w.max(1,keepdims=True))[:,:,None]
        return w/w.sum(1,keepdims=True)
    def F(z,ii):
        w=W(z,ii).transpose(0,2,1)
        g=w@U
        gg=(w@(U[:,:,None]*U[:,None,:]).reshape(12,4)).reshape(-1,12,2,2)
        return (g*my[ii,:,None]).sum(1),((gg-g[:,:,:,None]*g[:,:,None,:])*my[ii,:,None,None]).sum(1)
    z,good,it=_damped_newton(F,tgt[inside],np.zeros((len(bb),2)),1e-10,200)
    valid=inside.copy()
    valid[inside]=good
    new=b.copy()
    new[valid]=(W(z[good],np.where(good)[0])*my[good,None,:]).reshape(-1,144)
    assert abs(mx(new[valid])@U-tgt[valid]).max()<1.0001e-10
    assert abs(new.reshape(-1,12,12).sum(1)-b.reshape(-1,12,12).sum(1)).max()<1e-12
    return new,valid,dict(outside=sum(~inside),solver=sum(~good))
def spin(t):
    c,s=np.cos(t),np.sin(t)
    return np.array([[c,s],[-s,c]])
def ridge(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float)
    mu=x[:4096].mean(0);sd=x[:4096].std(0)
    X=(x-mu)/np.where(sd>1e-12,sd,1.)
    ym=y[:4096].mean(0)
    Xc=X[:4096]
    W=np.linalg.solve(Xc.T@Xc+.001*len(Xc)*np.eye(Xc.shape[1]),Xc.T@(y[:4096]-ym))
    return ym+X[4096:]@W
def r2(y,yp):
    return 1-np.square(y-yp).sum()/np.square(y-y.mean(0)).sum()
def boot(x,k):
    # 2,000 independent paired resamples; rows = sufficient statistics for each ratio.
    rng=RNG(k)
    return np.vstack([np.stack([x[rng.integers(len(x),size=len(x))].sum(0) for _ in range(100)]) for _ in range(20)])
def regress(y,features,k,storage,tag):
    Y=y[4096:]
    stats=[np.ones(len(Y)),*Y.T,sq(Y)]
    stats_out={}
    for name,x in features.items():
        pred=ridge(x,y)
        storage[tag+'_'+name]=pred
        stats.append(sq(Y-pred))
        stats_out[name]=dict(R2=r2(Y,pred))
    S=boot(np.stack(stats,axis=1),k)
    j=1+Y.shape[1]
    ss=S[:,j]-sq(S[:,1:j])/S[:,0]
    z={name:1-S[:,j+1+i]/ss for i,name in enumerate(features)}
    for name in features:stats_out[name]['bounds']=ci(z[name])
    return stats_out,z
def triple(dp,dq):return np.c_[(dp*dq).sum(1),sq(dp),sq(dq)]
def acg(v):
    a,b,c=v.T
    return np.array([a/c,a/np.sqrt(b*c),np.sqrt(b/c)])
def report(dp,dq):
    terms=triple(dp,dq)
    x=acg(terms.sum(0))
    return dict(zip(('A','C','G'),x))
def plane_residual(dp,t):
    return dp-t*(dp*t).sum(1,keepdims=True)/np.maximum(sq(t)[:,None],1e-30)
def testA(k):
    h,b=dataset(k);m=fetch(k,'A')
    a,znet=states(h,k,m)
    T,E=sensor(sigma(k));O=T@E
    q=b@O
    mu=mx(b)@U
    theta=np.arctan2(mu[:,1],mu[:,0])
    ang=theta[:,None]*np.arange(1,4)
    X=np.c_[np.ones(len(a)),np.cos(ang),np.sin(ang)]
    fit=np.linalg.lstsq(X[:4096],a[:4096],rcond=None)[0]
    B=fit[[1,4]].T;ctr=fit[0]
    c=(a-ctr)@np.linalg.pinv(B).T
    r=norm(c)
    W=m.unembed.weight.detach().double().numpy()[perm(k)]
    gamma=m.ln_final.weight.detach().double().numpy()
    beta=m.ln_final.bias.detach().double().numpy()
    def center(v):return v-v.mean(1,keepdims=True)
    def scale(v):return (np.mean(center(v)**2,1,keepdims=True)+m.ln_final.eps)**.5
    def logits(v,fr=None):return (center(v)/(scale(v) if fr is None else fr)*gamma+beta)@W.T
    z=logits(a);p=softmax(z,axis=1)
    err=abs(znet-z).max()
    assert err<1e-4
    test=slice(4096,None)
    out=dict(key=k,sigma=sigma(k),cond=np.linalg.cond(B),KL=kl(q[test],p[test]).mean(),
             raw_KL=kl(q[test],p[test][:,perm(k).argsort()]).mean(),
             angle_cos=((mu[test]*c[test]).sum(1)/(r[test]*norm(mu[test]))).mean(),
             moment_R2=r2(mu[test],ridge(c,mu)),rho_r=cor(r[test],norm(mu[test])))
    base=np.c_[np.eye(36)[h[:,-1]],X[:,1:]]
    ctrl=np.c_[base,norm(a),norm(center(a))]
    feat=dict(base=base,norms=ctrl,radius=np.c_[ctrl,r],state=np.c_[ctrl,a],exact=q,model=p)
    storage=dict(test=h[test],M1=mu[test],uncertainty=ent(b[test]),plane=c[test],actnorm=norm(a[test]),LNscale=scale(a[test]).ravel())
    for j,(key,y) in enumerate([('certainty',norm(mu)),('entropy',ent(b))]):
        d,v=regress(y[:,None],feat,k+60000+j,storage,key)
        for w in ['radius','state']:
            d[w]['gain_bounds']=ci(v[w]-v['norms'])
            d[w]['passes']=d[w]['gain_bounds'][0]>.02
        out[key]=d
    ref={};excl={};keep=norm(mu[test])>0
    rad=.1;delta=2*np.arcsin(rad/2)
    edits={'angle':[spin(delta),spin(-delta)],'radius':[np.eye(2)*(1+rad),np.eye(2)*(1-rad)]}
    for w in edits:
        ref[w]=[]
        for i,H in enumerate(edits[w]):
            new,valid,e=tilt(b[test],mu[test]@H)
            excl[w+str(i)]=e
            ref[w].append(new@O)
            keep &= valid
    out['exclusions']=excl;out['n']=keep.sum()
    storage['keep']=keep
    centroids=np.stack([a[:4096][h[:4096,-1]==i].mean(0) for i in range(36)])
    threshold=np.percentile(norm(a[:4096]-centroids[h[:4096,-1]]),99)
    centroid=centroids[h[test][keep,-1]]
    tail=lambda u:np.mean(norm(u-centroid)>threshold)
    x=a[test][keep];coord=c[test][keep];L=z[test][keep]
    dpT=softmax(L*1.1,axis=1)-softmax(L*.9,axis=1)
    storage['temperature']=dpT
    out['tail_natural']=tail(x)
    rng=RNG(k+50000)
    planes=[np.linalg.qr(np.c_[B,rng.normal(size=(128,2))])[0][:,-2:] for i in range(32)]
    stats=[]
    for w,HH in edits.items():
        dq=(ref[w][0]-ref[w][1])[keep]
        patches=[(coord@H-coord)@B.T for H in HH]
        pos,neg=[x+v for v in patches]
        for u in [pos,neg]:
            with torch.inference_mode():
                patch_logits=canonical(m.unembed(m.ln_final(torch.tensor(u).float())).numpy(),k)
                err=max(err,abs(patch_logits-logits(u)).max())
        pp,pn=[softmax(logits(u),axis=1) for u in [pos,neg]]
        dp=pp-pn
        term=triple(dp,dq);a1,c1,g1=acg(term)
        stats.append(term)
        storage[w+'_dp']=dp;storage[w+'_dq']=dq
        storage[w+'_ACG_i']=np.column_stack((a1,c1,g1))
        d=out[w]=report(dp,dq)
        d.update(A_i=desc(a1),C_i=desc(c1),G_i=desc(g1),
                 calibrated=np.mean((c1>=.8)&(abs(g1-1)<=.25)),tail=(tail(pos)+tail(neg))/2,
                 entropy_corr=cor(ent(pp)-ent(pn),(ent(ref[w][0])-ent(ref[w][1]))[keep]))
        d['raw_order']=report(dp[:,perm(k).argsort()],dq)
        frozen=[softmax(logits(u,scale(x)),axis=1) for u in [pos,neg]]
        d['frozen_scale']=report(frozen[0]-frozen[1],dq)
        if w=='radius':
            d['entropy_order']=np.mean((ent(pp)<ent(p[test][keep]))&(ent(p[test][keep])<ent(pn)))
            d['temperature']=report(dpT,dq)
            d['radial_temperature_C']=report(dp,dpT)['C']
            dr,du=plane_residual(dp,dpT),plane_residual(dq,dpT)
            stats.append(triple(dr,du))
            d['residual']=report(dr,du)
            d['residual_C_i']=desc(acg(triple(dr,du))[1])
            d['energy']=sq(dr).sum()/sq(dp).sum()
            d['reference_energy']=sq(du).sum()/sq(dq).sum()
            norms=[softmax(logits(center(x)*(norm(center(u))/norm(center(x)))[:,None]),axis=1) for u in [pos,neg]]
            d['norm_gain']=np.sqrt(sq(norms[0]-norms[1]).sum()/sq(dq).sum())
        null=[]
        for P in planes:
            pc=(x-ctr)@P
            ys=[]
            for H,step in zip(HH,patches):
                v=(pc@H-pc)@P.T
                ys.append(softmax(logits(x+v*(norm(step)/norm(v))[:,None]),axis=1))
            null.append(report(ys[0]-ys[1],dq)['C'])
        d['control_C']=null;d['max_control']=max(null)
    assert err<1e-4
    out['logit_error']=err
    t=boot(np.column_stack(stats),k+70000)
    aa,rr,rt=[acg(s) for s in np.hsplit(t,3)]
    for w,s in [('angle',aa),('radius',rr),('residual',rt)]:
        out[w+'_bounds']={j:ci(rw) for j,rw in zip('ACG',s)}
    out['C_gap']=ci(aa[1]-rr[1]);out['G_gap']=ci(aa[2]-rr[2])
    out['valid']=out['KL']<.05 and out['cond']<=10 and out['n']>=1024
    out['angle_pass']=out['valid'] and out['angle']['C']>max(.5,out['angle']['max_control']) and out['C_gap'][0]>.05 and out['G_gap'][0]>.10
    out['beyond_temperature']=out['valid'] and out['residual_bounds']['C'][0]>.2 and out['radius']['energy']>.05
    return out,storage

def testB(k):
    h,b=dataset(k,True)
    diff=lambda a:.5*(a[:8192]-a[8192:])
    avg=lambda a:.5*(a[:8192]+a[8192:])
    _,v=np.indices((6,6)).reshape(2,-1)
    u=np.repeat(np.arange(6),6)
    decode=lambda q:q@(((-1.)**u)[:,None]*np.c_[np.cos(PHI[v]),np.sin(PHI[v])])/.24
    prod=continuation(b,False);joint=continuation(b,True)
    mu=mx(b)@U
    y=diff(mu)
    assert np.max(abs(diff(prod)))<5e-11
    assert np.max(abs(avg(mu)))<5e-11
    assert abs(decode(joint)-mu).max()<1e-10
    assert abs(joint.reshape(-1,6,6).sum(2)-prod.reshape(-1,6,6).sum(2)).max()<1e-10
    assert abs(joint.reshape(-1,6,6).sum(1)-1/6).max()<1e-10
    test=slice(4096,None)
    out=dict(seed=k,n=4096,prod_error=2*abs(diff(prod)).max(),pair_moment=desc(2*norm(y[test])),
             pair_TV=desc(abs(diff(b)[test]).sum(1)),joint_TV=desc(abs(diff(joint)[test]).sum(1)))
    storage=dict(test=h[:8192][test],M1=y[test],joint=diff(joint)[test],TV=abs(diff(b)[test]).sum(1))
    init,_=states(h,k,fetch(k,'init'))
    features=dict(init=diff(init),last=diff(np.eye(36)[h[:,-1]]),exactP=diff(prod),exactJ=diff(joint))
    for w,q in [('P',prod),('J',joint)]:
        a,z=states(h,k,fetch(k,w))
        p=softmax(z,axis=1)
        D=avg(kl(q,p))[test].mean()
        cap=avg(np.log(36)-ent(q))[test].mean()
        out[w]=dict(KL=D,available=cap,fraction=1-D/cap,
                    achieved=1-D/cap>.5,output_TV=desc(abs(diff(p)[test]).sum(1)),
                    direct_R2=r2(y[test],decode(diff(p))[test]),
                    direct_MAE=norm(y[test]-decode(diff(p))[test]).mean())
        features['state'+w]=diff(a);features['output'+w]=diff(p)
        storage['dp'+w]=diff(p)[test]
    d,z=regress(y,features,k+70000,storage,'M')
    for w in ('P','J'):
        for r in ('state','output'):
            key=r+w
            d[key]['informative']=d[key]['bounds'][0]>.25
        d['state'+w]['gain']=ci(z['state'+w]-z['init'])
        d['state'+w]['increment']=d['state'+w]['gain'][0]>.10
    out['probes']=d
    out['gap']=ci(z['stateJ']-z['stateP'])
    out['target_dependence']=out['gap'][0]>.10 and out['P']['achieved'] and out['J']['achieved']
    return out,storage
if __name__=='__main__':
    checklock()
    checklock('ANALYSIS.sha256')
    d=Path('results');d.mkdir(exist_ok=True)
    print(stamp(),'analysis lock',digest('ANALYSIS.sha256'),flush=True)
    for key in sys.argv[1:]:
        k=int(key);assert k in set(s for s,_ in PLAN)
        out=d/f'{k}.json'
        assert not out.exists()
        print(stamp(),'begin',k,flush=True)
        data,rows=(testA(k) if k<842000 else testB(k))
        np.savez_compressed(d/f'{k}.npz',**rows)
        out.write_text(json.dumps(clean(data),indent=2,allow_nan=False)+'\n')
        print(stamp(),'end',k,digest(out),flush=True)

