"""Independent numerical regressions for the two new mechanisms."""
from itertools import combinations
import unittest

import numpy as np
from scipy.spatial.distance import squareform,pdist
from scipy.special import softmax

from period import measure
from twist import parity_bound,tv
from fractions import Fraction as Q


class Extras(unittest.TestCase):
    def test_noiseless_torus_klein(self):
        for n in (3,4):
            self.assertEqual(tv(n,2,Q(0)),0)
            self.assertEqual(tv(n,1,Q(1,2)),Q(1,45) if n==3 else Q(1,80))
            self.assertLessEqual(tv(n,3,Q(1,2)),parity_bound(n,3,Q(1,2)))

    def test_uniform_bounds_with_inhomogeneous_samples(self):
        for seed in range(5):
            r=np.random.default_rng(seed)
            n=12+2*seed
            t=np.sort(r.uniform(0,2*np.pi,size=n)**1.01)
            x=np.column_stack((np.cos(t),np.sin(t)))
            # Append a monotone coordinate, globally scale by a fixed constant.
            u=np.column_stack((1.01*t,x))/8
            d=squareform(pdist(u))
            self.assertLessEqual(np.linalg.norm(u,axis=1).max(),1.)
            for i,j,k in combinations(range(n),3):
                self.assertGreater(d[i,k],max(d[i,j],d[j,k]))
            np.testing.assert_allclose(softmax(8*u[:,1:],axis=1),softmax(x,axis=1))
        base=np.exp(2j*np.pi*np.arange(12)/12)
        self.assertGreater(measure(np.c_[base.real,base.imag])["w1"],.5)

if __name__=="__main__":
    unittest.main()

