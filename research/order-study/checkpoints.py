"""Recover all synthetic slow-walk predictions from portable float32 parameters.

Run without arguments to check the public artifact. --export-from requires the
historical local archive and is only for recreating the NPZ parameter exports.
"""
from pathlib import Path
from hashlib import sha256
import argparse
import json
import sys
import numpy as np
import torch
from torch.nn import functional as F

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'standalone'))
import oracle
from network import MODEL, artifacts, digest

DATA = ROOT / 'standalone' / 'records'


def evaluate(h, perm, d, return_residual=False):
    def layer(x, key, norm=False):
        a, b = d[key+'.weight'], d[key+'.bias']
        return F.layer_norm(x, (128,), a,b) if norm else F.linear(x,a,b)

    def batch(ids):
        x = d['tok_emb.weight'][ids] + d['pos_emb.weight']
        for index in range(4):
            k = f'blocks.{index}.'
            u = layer(x, k+'ln1', True)
            qkv = layer(u,k+'attn.qkv').chunk(3,dim=-1)
            q,key,v = [t.reshape(len(ids),33,4,32).transpose(1,2) for t in qkv]
            a = F.scaled_dot_product_attention(q,key,v,is_causal=True)
            x = x + layer(a.transpose(1,2).reshape(x.shape), k+'attn.proj')
            x = x + layer(F.gelu(layer(layer(x,k+'ln2',True), k+'fc_in')), k+'fc_out')
        if return_residual:
            return x[:,-1].contiguous().numpy()
        return F.linear(layer(x[:,-1],'ln_final',True),d['unembed.weight']).numpy()

    with torch.inference_mode():
        ids = torch.tensor(np.column_stack((np.full(len(h),36),perm[h])),dtype=torch.long)
        out = np.vstack([batch(b) for b in ids.split(128)])
        return out if return_residual else out[:,perm]


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export-from', type=Path)
    source = parser.parse_args().export_from
    torch.set_num_threads(2)
    info = json.loads((DATA/'identity.json').read_text())
    with np.load(DATA/'sample.npz',allow_pickle=False) as f:
        rows = oracle.expand(f['h']).reshape(-1,32)
    for key in MODEL:
        path = ROOT/'weights'/(key+'.npz')
        perm = np.array(info['checks'][key]['token_permutation'])
        if source:
            checkpoint, original_perm, _, _ = artifacts(source,key)
            assert digest(checkpoint)==info['files'][checkpoint.relative_to(source).as_posix()]
            np.testing.assert_array_equal(perm, original_perm)
            state = torch.load(checkpoint, weights_only=True, map_location='cpu')['model']
            arrays = {k:v.detach().cpu().numpy() for k,v in state.items()}
            assert all(k.endswith(('.bias','.weight')) and a.dtype==np.float32 for k,a in arrays.items())
            path.parent.mkdir(exist_ok=True)
            with path.open('xb') as f:
                np.savez_compressed(f, **arrays)
        with np.load(path,allow_pickle=False) as f:
            net = {k:torch.from_numpy(f[k]) for k in f.files}
        assert all(t.dtype==torch.float32 and torch.isfinite(t).all() for t in net.values())
        actual = evaluate(rows,perm,net)
        with np.load(DATA/f'predictions_{key}.npz') as f:
            expected = f['logits'].reshape(-1,36)
        np.testing.assert_allclose(actual,expected,atol=3e-5,rtol=1e-5)
        print(key,len(actual),'rows, max absolute difference',float(abs(actual-expected).max()),
              'parameter sha256',digest(path),flush=True)


if __name__ == '__main__':
    main()
