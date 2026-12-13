"""Run one planned local study. Use the bundled replay for independent analysis."""
import os,sys
from pathlib import Path
for name in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ[name]='2'
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import json,hashlib,time
from datetime import datetime,timezone
import numpy as np
import oracle,network,integrity,measure,inference
from prepare import test_suite,save
from network import digest,read

SEED_LABEL='topo-pilot|slow-order|holdout|2026-12-13|v1'
SEED=int.from_bytes(hashlib.sha256(SEED_LABEL.encode()).digest()[:16],'big')
N=2048


def now():
    return datetime.now(timezone.utc).isoformat()


def freeze(dest):
    assert __debug__ and not (dest/'sample.npz').exists()
    count=test_suite()
    assert read(dest/'precision.json')['projection']['target_n']==N
    lock=dict(frozen_utc=now(),purpose='Local prospective commitment, before test draw',
              seed_label=SEED_LABEL,n=N,tests=count,
              files={p.name:digest(p) for p in [HERE/'PLAN.md',*sorted(HERE.glob('*.py'))]},
              preparation={p:digest(dest/p) for p in ['identity.json','precision.json']})
    save(dest/'freeze.json',lock)
    print('Frozen',digest(dest/'freeze.json'),flush=True)


def check_lock(dest):
    assert __debug__
    lock=read(dest/'freeze.json')
    assert lock['n']==N and lock['seed_label']==SEED_LABEL
    for d,paths in [(HERE,lock['files']),(dest,lock['preparation'])]:
        for p,sha in paths.items():
            if digest(d/p)!=sha:
                raise RuntimeError('Frozen file mismatch: '+p)
    return digest(dest/'freeze.json')


def score(h,logits):
    assert h.shape==(N,32) and h.dtype==np.uint8 and set(logits)==set(network.MODEL)
    logq,a=oracle.evaluate(h)
    data,errors={},{}
    for key in network.MODEL:
        z=logits[key].astype(float)
        assert z.shape==(N,24,36) and np.isfinite(z).all()
        data[key],errors[key]=measure.assess(h,logq,a,z)
    controls=measure.controls(h,logq,a)
    out=inference.analyze(data)
    assert len(out['models'])==3 and out['n']==N
    out.update(controls=controls,independent_errors=errors,order_weight_min=float(a.min()))
    return out,data


def atomic_npz(path,**data):
    if path.exists():
        raise FileExistsError(path)
    tmp=path.with_suffix('.part')
    with tmp.open('wb') as f:
        np.savez_compressed(f,**data)
    tmp.replace(path)


def run(archive,dest):
    import torch,platform
    start=time.perf_counter()
    locked=check_lock(dest)
    identity=read(dest/'identity.json')
    assert (identity['python'],identity['numpy'],identity['torch'])==(platform.python_version(),np.__version__,str(torch.__version__))
    assert not (dest/'results.json').exists()
    for path,sha in identity['files'].items():
        assert digest(archive/path)==sha,path
    print(now(),'Lock verified',locked,flush=True)
    sample=dest/'sample.npz'
    if not sample.exists():
        h=oracle.draw(N,SEED)
        atomic_npz(sample,h=h)
        save(dest/'draw.json',dict(utc=now(),freeze_sha256=locked,sample_sha256=digest(sample)))
    else:
        prior=read(dest/'draw.json')
        assert prior['freeze_sha256']==locked and prior['sample_sha256']==digest(sample)
        with np.load(sample) as s:
            h=s['h']
    print(now(),'Screening prior histories',flush=True)
    hashes,check=integrity.history_check(archive,h)
    if not (dest/'history.json').exists():
        save(dest/'history.json',check)
        atomic_npz(dest/'digests.npz',sha256=hashes)
    else:
        assert read(dest/'history.json')==check
        np.testing.assert_array_equal(np.load(dest/'digests.npz')['sha256'],hashes)
    print(now(),'No overlaps found',check['unique_permuted_histories'],flush=True)
    w=oracle.expand(h).reshape(-1,32)
    outputs={}
    for key in network.MODEL:
        path=dest/f'predictions_{key}.npz'
        if not path.exists():
            print(now(),'Inference',key,len(w),'examples',flush=True)
            z,err=network.predict(archive,key,w)
            atomic_npz(path,logits=z.reshape(N,24,36).astype(np.float32),
                       attention_check=np.array(err),sample_sha=np.array(digest(sample)))
        with np.load(path) as record:
            assert str(record['sample_sha'])==digest(sample)
            outputs[key]=record['logits']
            assert float(record['attention_check'])<1e-4
    print(now(),'All fits complete. Scoring and resampling',flush=True)
    out,data=score(h,outputs)
    group_out={key+'_'+name:arr for key,v in data.items() for name,arr in v.items()}
    if not (dest/'per_group.npz').exists():
        atomic_npz(dest/'per_group.npz',**group_out)
    else:
        with np.load(dest/'per_group.npz') as stored:
            for key,row in group_out.items():
                np.testing.assert_array_equal(stored[key],row)
    wall=time.perf_counter()-start
    assert check_lock(dest)==locked
    out.update(finished_utc=now(),duration_s=wall,
               evidence={p.name:digest(p) for p in sorted(dest.iterdir()) if p.suffix in ('.npz','.json')})
    save(dest/'results.json',out)
    print(now(),'Finished',out['verdict'],digest(dest/'results.json'),flush=True)


if __name__=='__main__':
    mode,archive,out=sys.argv[1:]
    if mode=='freeze':
        freeze(Path(out))
    elif mode=='run':
        run(Path(archive),Path(out))
    else:
        raise ValueError('Use freeze or run.')
