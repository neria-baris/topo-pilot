"""History screening against the archived digest union and the three fits."""
import hashlib,zipfile
from pathlib import Path
import numpy as np
from network import digest, read, folder, artifacts, MODEL
from oracle import expand

REG='hwbm-store/registryF2/K-REG1'
SHA='78aaad8e06edc9ed7d487e7ae2afb3f1077bbb48eb01dcd4b054ed6944f398a2'


def scan(archive,needles):
    # Read digests only, in bounded memory. Do not inspect sealed results.
    meta=read(archive/(REG+'.json'))
    path=archive/(REG+'_digests.npz')
    assert meta['status']=='PASS' and not meta['known_gaps'] and not meta['problems']
    assert digest(path)==SHA==meta['digest_file_sha256']
    assert meta['predicates']==['sealed_d2a']
    wanted=np.array(sorted(needles),dtype='S64')
    hits=set()
    with zipfile.ZipFile(path) as store, store.open('digests.npy') as f:
        assert np.lib.format.read_magic(f)==(1,0)
        shape,fortran,dtype=np.lib.format.read_array_header_1_0(f)
        assert dtype==np.dtype('<U64') and not fortran and shape==(meta['n_digests'],)
        left=shape[0]
        while left:
            n=min(left,65536)
            chunk=f.read(n*256)
            assert len(chunk)==n*256
            raw=np.frombuffer(chunk,dtype=np.uint8).reshape(n,64,4)
            s=np.ascontiguousarray(raw[:,:,0]).view('S64').ravel()
            # ASCII hex as UTF32-LE. Compare as exact strings, using a sorted small set.
            idx=np.minimum(np.searchsorted(wanted,s),len(wanted)-1)
            found=s[s==wanted[idx]]
            hits.update(b.decode('ascii') for b in found)
            left-=n
        assert f.read(1)==b''
    return hits,meta['n_digests']


def orbit_rows(hist):
    h=np.array(hist,dtype=np.uint8,order='C',copy=True)
    assert h.ndim==2 and h.shape[1]==32 and h.max()<36
    h[:,24:28]=np.sort(h[:,24:28],axis=1)
    return set(h.view('V32').ravel().tolist())


def history_check(archive,h):
    ok=orbit_rows(h)
    assert len(ok)==len(h)
    assert not np.any(np.all(h<=4,axis=1))
    full=expand(h).reshape(-1,32)
    # Repeated symbols in an orbit are intended, duplicate base orbits are not.
    hashes=np.asarray([hashlib.sha256(row.tobytes()).hexdigest() for row in full],dtype='S64')
    needles=set(hashes.astype(str).tolist())
    checked={}
    for key in MODEL:
        _,perm,datasets,_=artifacts(archive,key)
        inv=np.argsort(perm)
        for split,path in datasets.items():
            with np.load(path) as d:
                tokens=d['tokens']
            for off in range(tokens.shape[1]-31):
                prior=inv[tokens[:,off:off+32]]
                assert ok.isdisjoint(orbit_rows(prior)),(key,split,off)
                checked[f'{key}/{split}/{off}']=len(prior)
    sources={}
    for f in sorted(folder(archive).glob('stages/S*/HIST_*.npz')):
        with np.load(f) as d:
            prior=d['canon32']
        assert ok.isdisjoint(orbit_rows(prior))
        sources[f.relative_to(folder(archive)).as_posix()]={'n':len(prior),'sha256':digest(f)}
    assert len(sources)>=4
    pos=set()
    from network import archived
    for row in archived(archive)[:16]:
        pos.add(hashlib.sha256(row.tobytes()).hexdigest())
    assert len(pos)==16 and pos.isdisjoint(needles)
    found,n=scan(archive,needles|pos)
    assert found==pos,(len(found & needles),len(found & pos))
    return hashes.reshape(-1,24),dict(base_orbits=len(ok),labeled_rows=len(full),
        unique_permuted_histories=len(needles),registry_sha256=SHA,
        registry_entries=n,registry_hits=0,registry_known_positives_found=len(pos),
        invalid_predicate_hits=0,local_orbit_hits=0,local_windows=checked,
        local_history_sources=sources,scope='Canonical SHA256 union K-REG1 F2 plus explicit slow-model train/dev windows and closed S3/S7 cohorts. No claim about unregistered external draws.')
