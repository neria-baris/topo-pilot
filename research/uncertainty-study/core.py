"""F1 frozen training and sensor. No other project data required."""
from pathlib import Path
import datetime, math, time, sys, hashlib, json, os
import numpy as np
import torch
from torch.nn import functional as F
from net import ModelConfig, TransformerLM

torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)
PLAN = [(841301,'A'),(841401,'A'),(842101,'P'),(842101,'J'),
        (841302,'A'),(841402,'A'),(842102,'P'),(842102,'J')]
RNG = np.random.default_rng
PHI = np.arange(6)*np.pi/3
TH = np.arange(12)*np.pi/6
U = np.c_[np.cos(TH),np.sin(TH)]
def cycle(a): return (a+6)%12-6
def sigma(k):return 2. if 841400<=k<841500 else 1.75
def perm(k): return RNG(k+5000).permutation(36)
def stamp(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def hasharr(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def checklock(file='LOCK.sha256'):
    for line in Path(file).read_text().splitlines():
        d,f=line.split()
        assert digest(f)==d,f
    assert __debug__
def sensor(sig):
    x,y=np.indices((12,12)).reshape(2,-1)
    a,b=np.indices((6,6)).reshape(2,-1)
    e=np.exp(-.5*(cycle(x[:,None]-2*a-.5)**2 + (y[:,None]-2*b-.5)**2)/sig**2)
    t=.2*(np.abs(cycle(x[:,None]-x))+np.abs(y[:,None]-y)==1)
    np.fill_diagonal(t,1-t.sum(1))
    return t,e/e.sum(1,keepdims=True)
def sample(n,r,sig,length):
    """Independent stationary starts. Blocked emission draws by CDF; rejected y walks stay."""
    t,e=sensor(sig)
    c=e.cumsum(1); c[:,-1]=1
    rng=RNG(r)
    out=np.empty((n,length),dtype=np.uint8)
    x,y=rng.integers(12,size=(2,n))
    for j in range(length):
        out[:,j]=(rng.random((n,1))>=c[x*12+y]).sum(1)
        d=rng.integers(5,size=n)
        x=(x+(d==1)-(d==2))%12
        y=(y+(d==3)-(d==4)).clip(0,11)
    return out
def filtering(h,sig):
    t,e=sensor(sig)
    def run(block):
        p=np.full((len(block),144),1/144)
        for w in block.T:
            p=(p@t)*e.T[w]
            p/=p.sum(1,keepdims=True)
        return p
    return np.vstack([run(h[i:i+2048]) for i in range(0,len(h),2048)])
def shift(h): return (h+18)%36
def mx(b):return b.reshape(-1,12,12).sum(2)
def continuation(b,joint):
    u,v=np.indices((6,6)).reshape(2,-1)
    a=.48*np.cos(PHI[u]-2*TH[:,None])
    c=.48*(-1.)**u*np.cos(PHI[v]-TH[:,None])
    return mx(b)@((1+a+(c if joint else 0))/36)
def model(k):
    torch.manual_seed(k)
    return TransformerLM(ModelConfig(37,36))
def tokens(h,k):
    return torch.tensor(np.c_[np.full(len(h),36),perm(k)[h]],dtype=torch.long)
def canonical(z,k):return z[...,perm(k)]
def training_data(k,arm):
    h=sample(131072,k+10000,sigma(k),33)
    x=tokens(h[:,:32],k)
    if arm=='A': y=torch.tensor(perm(k)[h],dtype=torch.long)
    else:
        y=torch.tensor(continuation(filtering(h[:,:32],sigma(k)),arm=='J'),dtype=torch.float32)
    return h,x,y
def precheck():
    # independent, deterministic asymmetric dummy and non-study histories only
    for k in sorted(set(k for k,_ in PLAN)):
        p=perm(k); inv=p.argsort()
        assert sorted(p)==list(range(36)) and (p!=inv).any()
        lab=np.arange(36); z=np.sin(lab*.7)+lab/19
        raw=np.empty_like(z); raw[p]=z
        assert np.array_equal(canonical(raw,k),z)
        assert not np.allclose(raw[inv],z)
        sp=lambda z:np.exp(z)/np.exp(z).sum()
        assert np.allclose(canonical(sp(raw),k),sp(z))
        assert np.array_equal(canonical(np.eye(36)[p],k),np.eye(36))
        h=((np.arange(5*32)*13+5)%36).reshape(5,32).astype(np.uint8)
        x=tokens(h,k)
        assert np.array_equal(x[:,1:].numpy(),p[h]) and (x[:,0]==36).all()
        with torch.no_grad():
            m=model(k).eval()
            o=m(x,return_hooks=('resid_post_3',))
            a=o.hooks['resid_post_3'][:,-1].double()
            L=m.ln_final
            u=(a-a.mean(1,True))/(a.var(1,correction=0,keepdim=True)+L.eps).sqrt()
            recon=(u*L.weight.double()+L.bias.double())@m.unembed.weight.double()[p].T
            c=canonical(o.logits[:,-1],k)
            assert torch.max(abs(c-recon))<1e-5
            lab=torch.arange(5)*3
            rr=F.cross_entropy(o.logits[:,-1],torch.tensor(p[lab.numpy()]))
            assert abs(F.cross_entropy(c,lab)-rr)<1e-5
            ce=F.cross_entropy(c,torch.as_tensor(continuation(filtering(h,sigma(k)),True)))
            ce_raw=F.cross_entropy(o.logits[:,-1],torch.as_tensor(continuation(filtering(h,sigma(k)),True)[:,inv]))
            assert abs(ce-ce_raw)<1e-5
        B=filtering(h,sigma(k));B2=filtering(shift(h),sigma(k))
        assert abs(continuation(B,False)-continuation(B2,False)).max()<1e-12
        assert abs(continuation(B,True)-continuation(B2,True)).max()>.001
        print(k,'asymmetric token, label, CE, readout and shift checks PASS',p.tolist(),flush=True)
def train(idx):
    checklock()
    k,arm=PLAN[idx]
    d=Path('models');d.mkdir(exist_ok=True)
    path=d/f'{k}{arm}.npz'
    assert not path.exists()
    N=1500 if arm=='A' else 1000
    start=time.monotonic()
    print(stamp(),'training',k,arm,'lock',digest('LOCK.sha256'),flush=True)
    h,x,y=training_data(k,arm)
    print('train',hasharr(h),'permutation',perm(k).tolist(),flush=True)
    model_k=model(k).train()
    decay,other=[],[]
    for name,v in model_k.named_parameters():
        (decay if v.ndim==2 and 'emb.' not in name else other).append(v)
    # unembed.weight is a linear matrix; token/position names contain emb., unembed does not
    opt=torch.optim.AdamW([dict(params=decay,weight_decay=.1),dict(params=other,weight_decay=0)],lr=.001)
    rng=RNG(k+20000)
    loss_trace=[]
    for s in range(N):
        ids=rng.integers(len(h),size=32)
        for g in opt.param_groups:
            g['lr']=.001*((s+1)/100 if s<100 else .5+.5*math.cos(math.pi*(s-100)/(N-100)))
        opt.zero_grad(set_to_none=True)
        raw=model_k(x[ids]).logits
        if arm=='A':loss=F.cross_entropy(raw.flatten(0,1),y[ids].flatten())
        else:loss=F.cross_entropy(canonical(raw[:,-1],k),y[ids])
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model_k.parameters(),1.,error_if_nonfinite=True)
        opt.step()
        loss_trace.append(float(loss.detach()))
        if s in (0,49) or (s+1)%250==0:print(stamp(),'update',s+1,'elapsed',round(time.monotonic()-start,1),flush=True)
    with path.open('xb') as f: np.savez_compressed(f,**{name:v.detach().cpu().numpy() for name,v in model_k.state_dict().items()})
    np.savetxt(d/f'{k}{arm}.loss',loss_trace)
    print(stamp(),'saved',digest(path),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='check':precheck()
    else:
        for i in sys.argv[1:]:train(int(i))

