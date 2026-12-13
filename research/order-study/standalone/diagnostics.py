"""Descriptive post-analysis only. No new draw, tuning, model call or retest.
Print the CSV shipped as diagnostics.csv. Run with Python and NumPy.
"""
from pathlib import Path
import csv
import sys
import json
import numpy as np
import oracle
from permutation_score import C, circular_residual

def main():
    folder=Path(__file__).resolve().parent/'records'
    results=json.loads((folder/'results.json').read_text())
    with np.load(folder/'sample.npz') as f:
        logq,_=oracle.evaluate(f['h'])
    t=circular_residual(logq)
    def energy(x):
        return np.mean(abs(x)**2)
    def order_energy(logits):
        z=((logits-logits.mean(2,keepdims=True))*C).mean(2)
        return energy(z-z.mean(1,keepdims=True))
    e=energy(t)
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(('fit','S','S_lo95','S_hi95','mean_d','decision_lower_d',
        'G_nats','I_nats','G_over_I','G_minus_removed','G_minus_removed_lo95','G_minus_removed_hi95',
        'direct_gain','direct_lo95','direct_hi95','oracle_fraction_order_energy','fit_fraction_order_energy',
        'relative_rms','cosine','best_global_multiplier','S_global_ceiling'))
    for key,m in results['models'].items():
        with np.load(folder/f'predictions_{key}.npz') as f:
            z=f['logits'].astype(float)
        r=circular_residual(z)
        rho=np.sqrt(energy(r)/e)
        cosine=np.vdot(r,t).real / (np.linalg.norm(r)*np.linalg.norm(t))
        a=cosine/rho
        np.testing.assert_allclose(1-energy(t-r)/e,m['S'],atol=2e-13)
        np.testing.assert_allclose(1-energy(t-a*r)/e,cosine**2,atol=2e-13)
        writer.writerow((key,m['S'],*m['S_ci95'],m['mean_d'],m['lower_d'],m['G'],m['I'],m['G']/m['I'],
            m['G_minus_G_removed'],*m['G_minus_G_removed_ci95'],m['direct_gain'],*m['direct_gain_ci95'],
            e/order_energy(logq),energy(r)/order_energy(z),rho,cosine,a,cosine**2))

if __name__=='__main__':
    main()
