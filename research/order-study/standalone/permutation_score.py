"""Score the proposed held-out experiment. This is not a project runner.

With no input, run mathematical controls. With a path to a trusted NPZ file,
read oracle_log_probs, model_logits of shape [n,24,36] and order_weights
of shape [n,24]. Rows must use canonical symbol names x*6+y, and permutations
in lexicographic order of source indices. Use one file per seed. All menus
must be fixed before scoring. No stored model outputs are included.
"""
from itertools import permutations
import sys
import numpy as np


ORDERS = np.array(list(permutations(range(4))))
D = (ORDERS[:,:,None] == np.arange(4)[None,None,:]).reshape(24,16).astype(float)
assert np.linalg.matrix_rank(D) == 10
R = np.eye(24) - D @ np.linalg.pinv(D)
C = np.exp(2j*np.pi*(.5+2*(np.arange(36)//6))/12)


def circular_residual(logits):
    z = ((logits-logits.mean(axis=2,keepdims=True))*C).mean(axis=2)
    return z @ R.T


def prob_x(logits):
    p = np.exp(logits-logits.max(2,keepdims=True))
    p = p/p.sum(2,keepdims=True)
    return p.reshape(len(p),24,6,6).sum(3)


def components(oracle_log_probs,model_logits,order_weights):
    qlog,plog,a = [np.asarray(x,dtype=float) for x in (oracle_log_probs,model_logits,order_weights)]
    assert qlog.shape == plog.shape == (len(qlog),24,36)
    assert a.shape == (len(qlog),24) and np.all(a>0)
    assert all(np.isfinite(x).all() for x in (a,plog,qlog))
    np.testing.assert_allclose(a.sum(1),1,atol=1e-10,rtol=0)
    rq,rp = circular_residual(qlog), circular_residual(plog)
    a = a[:,:,None]
    q,p = prob_x(qlog),prob_x(plog)
    assert np.all(q>0) and np.all(p>0)
    pb,qb = (a*p).sum(1,keepdims=True),(a*q).sum(1,keepdims=True)
    I = (a*q*np.log(q/qb)).sum((1,2))
    G = (a*q*np.log(p/pb)).sum((1,2))
    gap = (a*q*np.log((a*q/qb)/(a*p/pb))).sum((1,2))
    np.testing.assert_allclose(I-G,gap,atol=1e-12,rtol=0)
    assert np.min(gap)>-1e-12
    energy = (abs(rq)**2).mean(1)
    squared_error = (abs(rq-rp)**2).mean(1)
    return energy,energy-squared_error,I,G


def summary(data):
    energy,improvement,I,G = data
    assert len(I)>1 and energy.mean()>1e-15
    return {"orbits":len(I), "S":float(improvement.mean()/energy.mean()),
            "mean_improvement":float(improvement.mean()),
            "se_improvement":float(improvement.std(ddof=1)/np.sqrt(len(I))),
            "I_nats":float(I.mean()),"G_nats":float(G.mean()),
            "se_G":float(G.std(ddof=1)/np.sqrt(len(I)))}


def checks():
    np.testing.assert_allclose(R@D,0,atol=1e-12)
    np.testing.assert_allclose(R@R,R,atol=1e-12)
    rng = np.random.default_rng(122)
    a = rng.dirichlet(np.ones(24),size=11)
    add = D @ rng.normal(size=(11,16,36))
    q = add + rng.normal(size=add.shape)
    fixed = np.zeros_like(q)
    exact = summary(components(q,q,a))
    zero = summary(components(q,fixed,a))
    base = summary(components(q,add,a))
    assert abs(exact['S']-1)<1e-12 and abs(exact['I_nats']-exact['G_nats'])<1e-12
    assert abs(zero['S'])<1e-12 and abs(zero['G_nats'])<1e-12
    assert abs(base['S'])<1e-12
    scaled = summary(components(q,2*q,a))
    assert abs(scaled['S'])<1e-12
    shifted = q + rng.normal(size=(11,24,1))
    np.testing.assert_allclose(circular_residual(q),circular_residual(shifted),atol=1e-12)
    print('PASS: rank, projection, additive and invariant controls, exact score, scale and KL identity')


if __name__=='__main__':
    checks()
    if len(sys.argv)>1:
        with np.load(sys.argv[1],allow_pickle=False) as data:
            print(summary(components(data['oracle_log_probs'],data['model_logits'],data['order_weights'])))
