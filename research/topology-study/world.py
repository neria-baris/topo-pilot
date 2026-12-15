"""Partial-observation lattice. Adapted from the preceding TOPO-PILOT scripts under LICENSE."""
import math, numpy as np, torch, hashlib, datetime, sys
from pathlib import Path
from net import TransformerLM, ModelConfig
import torch.nn.functional as F
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)
def check(file='LOCK.sha256'):
    assert __debug__
    for line in Path(file).read_text().splitlines():
        d,f=line.split()
        assert digest(f)==d,f
def digest(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def stamp(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def say(*a):print(stamp(),*a,flush=True)
def wrap(x):return (x+6)%12-6
def perm(seed):return np.random.default_rng(seed+5000).permutation(36)
def tokens(h,seed):return torch.tensor(np.c_[np.full(len(h),36),perm(seed)[h]],dtype=torch.long)
def model(seed):
    torch.manual_seed(seed); return TransformerLM(ModelConfig(37,36))
def settings(arm,seed):
    sig=1.25 if arm!='A' else 1.75 if seed<841400 else 2.
    x,y=np.indices((12,12)).reshape(2,-1)
    a,b=np.indices((6,6)).reshape(2,-1)
    e=np.exp(-.5*(wrap(x[:,None]-2*a-.5)**2 + (y[:,None]-2*b-.5)**2)/sig**2)
    e/=e.sum(1,keepdims=True)
    if arm=='F2':e=(e+np.roll(e,72,axis=0))/2
    dx=x[:,None]-x
    t=.2*(np.abs(dx if arm=='S1' else wrap(dx))+np.abs(y[:,None]-y)==1)
    np.fill_diagonal(t,1-t.sum(1))
    target=e if arm=='A' else (1+.8*np.cos(2*np.pi*(int(arm[-1])*x[:,None]/12-a/6)))/36
    assert np.allclose(t,t.T) and np.allclose(t.sum(0),1.) and np.allclose(target.sum(1),1)
    return t,e,t@target
def histories(arm,seed,n,r,held=False):
    """Reversible kernel, stationary time 31. Draw emissions backwards then reverse."""
    _,e,_=settings(arm,seed)
    rng=np.random.default_rng(r)
    c=e.cumsum(1);c[:,-1]=1
    x=np.repeat(np.arange(12),n//12) if held else rng.integers(12,size=n)
    y=rng.integers(12,size=n)
    out=np.empty((n,32),dtype=np.uint8)
    for j in range(31,-1,-1):
        out[:,j]=(rng.random((n,1))>=c[x*12+y]).sum(1)
        d=rng.integers(5,size=n)
        x=x+(d==1)-(d==2)
        x=x.clip(0,11) if arm=='S1' else x%12
        y=(y+(d==3)-(d==4)).clip(0,11)
    return out
def predict(arm,seed,h):
    t,e,tg=settings(arm,seed)
    def block(h):
        p=np.full((len(h),144),1/144)
        for w in h.T:
            p=(p@t)*e.T[w]
            p/=p.sum(1,keepdims=True)
        return p@tg
    return np.vstack([block(h[i:i+1024]) for i in range(0,len(h),1024)])
def preflight():
    check()
    for seed in (92701,92702,92703,841301,841302,841401,841402):
        p=perm(seed);assert np.any(p!=p.argsort()) and (np.eye(36)[p][:,p]==np.eye(36)).all()
        h=np.arange(32)[None,:]; assert (tokens(h,seed).numpy()[:,1:]==p[h]).all()
        u=np.sin(np.arange(36)*.17)
        assert np.allclose((u[p.argsort()])[p],u)
        z=torch.tensor(u);q=torch.tensor(np.arange(36)/630)
        assert abs(F.cross_entropy(z,q)-F.cross_entropy(z[p],q[p]))<1e-12
        say('permutation, CE OK',seed,p)
    for arm in ('C1','C2','S1','F2'):
        t,e,g=settings(arm,92701)
        assert np.allclose(e.sum(1),1)
        assert t[0,132]==(0. if arm=='S1' else .2)
        if arm=='F2': assert np.allclose(e,e[(np.arange(144)+72)%144])
        if arm=='C2': assert np.allclose(g,g[(np.arange(144)+72)%144])
        if arm=='C1': assert not np.allclose(g,g[(np.arange(144)+72)%144])
        say('sensor, target OK',arm)
def train(arm,seed):
    check();check('TRAIN.sha256')
    target=Path(f'models/{seed}{arm}.npz')
    assert not target.exists()
    say('start',seed,arm,digest('LOCK.sha256'))
    h=histories(arm,seed,32768,seed+10000)
    say('input',hashlib.sha256(h.tobytes()).hexdigest())
    x=tokens(h,seed);y=torch.tensor(predict(arm,seed,h),dtype=torch.float32)
    m=model(seed).train();decay,other=[],[]
    for name,v in m.named_parameters():
        (decay if v.ndim==2 and 'emb.' not in name else other).append(v)
    opt=torch.optim.AdamW([dict(params=decay,weight_decay=.1),dict(params=other,weight_decay=0)],lr=.001)
    rng=np.random.default_rng(seed+20000);trace=[];p=perm(seed)
    for i in range(800):
        ids=rng.integers(len(h),size=32)
        for g in opt.param_groups:
            g['lr']=.001*((i+1)/80 if i<80 else .5+.5*math.cos(math.pi*(i-80)/720))
        opt.zero_grad(set_to_none=True)
        z=m(x[ids]).logits[:,-1,p]
        loss=F.cross_entropy(z,y[ids])
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(),1.,error_if_nonfinite=True)
        opt.step();trace.append(float(loss.detach()))
        if (i+1)%200==0:say('step',i+1)
    with target.open('xb') as f:np.savez_compressed(f,**{name:v.detach().cpu().numpy() for name,v in m.state_dict().items()})
    np.savetxt(target.with_suffix('.loss'),trace)
    say('saved',seed,arm,digest(target))
if __name__=='__main__':
    if sys.argv[1]=='check':preflight()
    else:
        for seed in range(92701,92704):train(sys.argv[1],seed)
