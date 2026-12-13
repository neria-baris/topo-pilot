"""Exploratory output-edit calibration. Run alongside replay_holdout.py.
Uses stored logits and the exact generator only. No training or new histories.
"""
import csv
import json
from pathlib import Path
import sys
import numpy as np
import oracle
from permutation_score import C, circular_residual, prob_x


def main():
    data = Path(__file__).resolve().parent / 'records'
    result = json.loads((data/'results.json').read_text(encoding='utf-8'))
    with np.load(data/'sample.npz') as f:
        logq, a = oracle.evaluate(f['h'])
    q = prob_x(logq)
    I = result['controls']['oracle']['I']
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['predictor','KL_to_edit','upper_bound','direct_score_change','correction','KL_to_edit_over_I','direct_over_I','G','G_over_I','risk_x','mixed_risk_x'])
    with np.load(data/'sample.npz') as f:
        recency=oracle.recency(f['h'])
    for key in ['oracle','recency', *result['models']]:
        if key == 'oracle':
            z = logq
        elif key == 'recency':
            z = recency
        else:
            with np.load(data/f'predictions_{key}.npz') as f:
                z = f['logits'].astype(np.float64)
        r = circular_residual(z)
        delta = 2*(r[:, :, None]*C.conj()).real
        dx = delta[:, :, ::6]
        p = prob_x(z)
        b = prob_x(z - delta)
        k = (p*np.log(p/b)).sum(2)
        correction = ((q-p)*dx).sum(2)
        direct = (q*np.log(p/b)).sum(2)
        bound = 2*abs(r)**2
        np.testing.assert_allclose(direct, k + correction, atol=5e-14, rtol=0)
        np.testing.assert_allclose(k, (p*dx).sum(2)+np.log((p*np.exp(-dx)).sum(2)), atol=5e-14, rtol=0)
        assert np.all(k >= -4e-15) and np.all(k <= bound+4e-15)
        def weighted(x):
            return (a*x).sum(1).mean()
        if key in result['models']:
            np.testing.assert_allclose(weighted(direct),result['models'][key]['direct_gain'],atol=1e-14,rtol=0)
        risk=weighted((q*np.log(q/p)).sum(2))
        mix=(a[:,:,None]*p).sum(1,keepdims=True)
        mixed=weighted((q*np.log(q/mix)).sum(2))
        G=mixed-risk
        ctrl=result['models'] if key in result['models'] else result['controls']
        np.testing.assert_allclose(G,ctrl[key]['G'],atol=1e-14,rtol=0)
        writer.writerow([key,*map(weighted,[k,bound,direct,correction]), weighted(k)/I, weighted(direct)/I,G,G/I,risk,mixed])


if __name__ == '__main__':
    main()
