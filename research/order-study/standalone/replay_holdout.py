"""Post-run replay aid. Keep next to experiment.py.
Use Python 3.10+ and NumPy. No project checkout, torch or network needed.
"""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import experiment
import numpy as np
import oracle
from network import digest,read
from hashlib import sha256


def main():
    if not __debug__:
        raise RuntimeError('Run with Python assertions enabled.')
    dest=HERE/'records'
    assert digest(dest/'results.json')=='eeb063d7903175e68751bd48fe35c331e4cf7107bb6c0ac091f5ee324854b137'
    result=read(dest/'results.json')
    lock=experiment.check_lock(dest)
    assert lock=='adf5c917672e256197709096028b3fcba427c743d890656dce6a46618e794c1d'
    assert lock==read(dest/'draw.json')['freeze_sha256']
    assert digest(dest/'sample.npz')==read(dest/'draw.json')['sample_sha256']
    for file,checksum in result['evidence'].items():
        assert digest(dest/file)==checksum,file
    with np.load(dest/'sample.npz') as s:
        h=s['h']
    np.testing.assert_array_equal(h,oracle.draw(experiment.N,experiment.SEED))
    full=oracle.expand(h)
    digests=np.asarray([sha256(row.tobytes()).hexdigest() for row in full.reshape(-1,32)],
                       dtype='S64').reshape(-1,24)
    with np.load(dest/'digests.npz') as f:
        np.testing.assert_array_equal(f['sha256'],digests)
    keys=sorted(result['models'])
    outputs={}
    for k in keys:
        with np.load(dest/f'predictions_{k}.npz') as p:
            assert str(p['sample_sha'])==digest(dest/'sample.npz')
            outputs[k]=p['logits']
    out,raw=experiment.score(h,outputs)
    assert result['verdict']==out['verdict']
    assert out['n']==2048
    with np.load(dest/'per_group.npz') as orig:
        for key,metrics in raw.items():
            for field,vector in metrics.items():
                np.testing.assert_allclose(orig[key+'_'+field],vector,rtol=1e-7,atol=5e-12)
    def compare(actual,expected):
        if isinstance(actual,dict):
            for key,value in actual.items():
                compare(value,expected[key])
        elif isinstance(actual,str) or actual is None:
            assert actual==expected
        else:
            np.testing.assert_allclose(actual,expected,atol=5e-10,rtol=1e-6)
    compare(out,result)
    print('PASS: local commitment, file hashes, draw, order digests, recomputed scores and intervals')
    print('Decision:',out['verdict'])
    for k,r in out['models'].items():
        print(k,'S',round(r['S'],6),'primary lower d',r['lower_d'],'G',r['G'])


if __name__=='__main__':
    main()
