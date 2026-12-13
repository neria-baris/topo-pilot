"""Read-only inference and calibration checks for the archived slow-walk fits."""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np
import oracle

WORLD = 'W12-q1-s1.25-p0.8333333333333334'
MODEL = {'620611':('0a9488b1dc729dda',.0039628243536565565),
         '620612':('61122f9aa8bb2f98',.004229250176153066),
         '620613':('3562b2f6e669b263',.004355705771051093)}


def digest(path):
    h=sha256()
    with open(path,'rb') as f:
        for part in iter(lambda:f.read(2**20),b''):
            h.update(part)
    return h.hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))


def folder(archive):
    return Path(archive)/'hwsg-store/worlds'/WORLD


def artifacts(archive,key):
    art=folder(archive)/'artifacts'
    name,_=MODEL[key]
    ck=art/'Checkpoint'/name
    extra=read(ck/'extra.json')
    assert extra['step']==5000 and extra['run_id']==f'hwsg-v1-{WORLD}-{key}'
    parents=read(ck/'meta.json')['parent_ids']
    assert extra['observation_id'] in parents
    T,E=oracle.process()
    files=[ck/'state.pt',ck/'meta.json',ck/'extra.json']
    pids=None
    datasets={}
    for f in parents:
        obs=art/'ObservationSet'/f
        m=read(obs/'meta.json')
        assert m['config']['replicate']==int(key) and m['config']['key']==WORLD
        if pids is not None:
            assert sorted(pids)==sorted(m['parent_ids'])
        pids=m['parent_ids']
        files.extend([obs/'meta.json',obs/'payload.npz'])
        datasets[m['config']['split']]=obs/'payload.npz'
    assert set(datasets)=={'dev','train'}
    assert datasets['train'].parent.name==extra['observation_id']
    em,=[art/'EmissionSpec'/fid for fid in pids if (art/'EmissionSpec'/fid).exists()]
    tr,=[art/'TransitionSpec'/fid for fid in pids if (art/'TransitionSpec'/fid).exists()]
    for path in [em,tr]:
        files.extend([path/'meta.json',path/'payload.npz'])
    with np.load(em/'payload.npz') as data:
        perm=data['symbol_perm'].astype(np.int64)
        np.testing.assert_array_equal(np.sort(perm),np.arange(36))
        np.testing.assert_allclose(data['E'][:,perm],E,atol=1e-13,rtol=0)
    with np.load(tr/'payload.npz') as data:
        np.testing.assert_allclose(data['T'],T,atol=1e-13,rtol=0)
    return ck/'state.pt',perm,datasets,files


def archived(archive):
    with np.load(folder(archive)/'stages/S7/HIST_test_b0.npz') as a:
        h=a['canon32']
        assert h.shape==(3072,32) and h.dtype==np.uint8
        assert all(sha256(row.tobytes()).hexdigest()==s for row,s in zip(h,a['digest']))
    return h


def predict(archive,key,h):
    """Reconstruct the four blocks without importing the project code."""
    import torch
    import torch.nn.functional as F
    torch.set_num_threads(2)
    path,perm,_,_=artifacts(archive,key)
    d=torch.load(path,map_location='cpu',weights_only=True)['model']
    assert all(v.dtype==torch.float32 and torch.isfinite(v).all() for v in d.values())
    def layer(x,k,norm=False):
        a,b=d[k+'.weight'],d[k+'.bias']
        return F.layer_norm(x,(128,),a,b) if norm else F.linear(x,a,b)
    def batch(ids,manual=False):
        x=d['tok_emb.weight'][ids]+d['pos_emb.weight']
        for i in range(4):
            k=f'blocks.{i}.'
            z=layer(x,k+'ln1',True)
            qkv=layer(z,k+'attn.qkv').chunk(3,dim=-1)
            q,keys,v=[t.reshape(len(ids),33,4,32).transpose(1,2) for t in qkv]
            if manual:
                mask=torch.ones(33,33,dtype=torch.bool).triu(1)
                att=((q@keys.transpose(-1,-2))/32**.5).masked_fill(mask,-torch.inf)
                a=att.softmax(dim=-1)@v
            else:
                a=F.scaled_dot_product_attention(q,keys,v,is_causal=True)
            x=x+layer(a.transpose(1,2).reshape(x.shape),k+'attn.proj')
            z=layer(x,k+'ln2',True)
            x=x+layer(F.gelu(layer(z,k+'fc_in')),k+'fc_out')
        z=layer(x[:,-1],'ln_final',True)
        return F.linear(z,d['unembed.weight']).numpy()
    assert h.ndim==2 and h.shape[1]==32 and np.min(h)>=0 and np.max(h)<36
    with torch.inference_mode():
        ids=torch.tensor(np.column_stack((np.full(len(h),36),perm[h])),dtype=torch.long)
        check=float(np.max(abs(batch(ids[:8])-batch(ids[:8],True))))
        assert check < 1e-4,check
        predicted=np.vstack([batch(b) for b in ids.split(128)]).astype(float)[:,perm]
        assert np.isfinite(predicted).all()
    return predicted,check


def identity(archive):
    import torch,platform
    h=archived(archive)
    T,E=oracle.process()
    b=np.full((len(h),144),1/144)
    for w in h.T:
        b=(b@T)*E.T[w]
        b/=b.sum(1,keepdims=True)
    q=b@T@E
    out={'files':{},'checks':{},'python':platform.python_version(),'numpy':np.__version__,'torch':str(torch.__version__)}
    for key,(_,target) in MODEL.items():
        _,perm,_,files=artifacts(archive,key)
        for f in files+[folder(archive)/'stages/S7/HIST_test_b0.npz']:
            out['files'][f.relative_to(archive).as_posix()]=digest(f)
        z,err=predict(archive,key,h)
        p=np.exp(z-z.max(1,keepdims=True))
        p/=p.sum(1,keepdims=True)
        loss=float((q*np.log(q/p)).sum()/len(q))
        assert abs(loss-target)<1e-7,(key,loss,target)
        out['checks'][key]=dict(regret=loss,target=target,attention_max_error=err,
                                token_permutation=perm.tolist())
    return out
