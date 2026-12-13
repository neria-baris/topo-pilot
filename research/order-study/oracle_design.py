"""Finite witness for a proposed controlled experiment. No training or sampling.

Angles are integer indices mod 24. A hidden walk starts from a uniform prior.
A noisy cue i and reliability tags a,b give a first posterior. Observed moves
transport it around the ring, shifting its center to j. At the decision point
two successive symbols (U,Y) are emitted, then the environment resets.
"""
import json
import numpy as np

N=24
level=np.array([.08,.16,.22])
axis=np.arange(N)
angle=2*np.pi*axis/N
phase=np.exp(1j*angle)


def posterior(j,a,b):
    d=angle-2*np.pi*j/N
    return (1+2*a*np.cos(d)+2*b*np.cos(2*d))/N


def channel(k):
    # [hidden state, first symbol (+1,-1), second symbol]
    wave=.9*np.cos(angle[None,:]-k*angle[:,None])
    return np.stack((1+wave,1-wave),axis=1)/(2*N)


def tv(x,y):
    return .5*abs(x-y).sum()


def entropy(q):
    return float(-(q*np.log(q)).sum())


def check():
    table={}
    report={}
    for k in (1,2):
        T=channel(k)
        np.testing.assert_allclose(T.sum((1,2)),1)
        E=[]
        for a in level:
            for b in level:
                # Likelihood P(cue=i | X=x,a,b). With uniform X, the transpose
                # gives the posterior rows indexed by i; all cues are reachable.
                B=np.stack([posterior(i,a,b) for i in axis])
                assert B.min()>0
                np.testing.assert_allclose(B.sum(0),1)
                np.testing.assert_allclose(B.sum(1),1)
                for j,p in enumerate(B):
                    np.testing.assert_allclose(np.roll(B[0],j),p,atol=1e-15)
                    np.testing.assert_allclose(p@phase, a*phase[j],atol=1e-15)
                    np.testing.assert_allclose(p@(phase**2), b*phase[j]**2,atol=1e-15)
                    joint=(p@T.reshape(N,-1)).reshape(2,N)
                    np.testing.assert_allclose(joint.sum(1),.5)
                    np.testing.assert_allclose(joint.sum(0),1/N)
                    np.testing.assert_allclose((joint[0]-joint[1])@phase,
                            .45*(a if k==1 else b)*phase[j]**k,atol=1e-15)
                    table[k,j,a,b]=joint
                    E.append(entropy(joint))
        response=np.array([(table[k,j,.22,.22][0]-table[k,j,.22,.22][1])@phase for j in axis])
        degree=float(np.angle(np.roll(response,-1)/response).sum()/(2*np.pi))
        assert abs(degree-k)<1e-12
        report[str(k)]=dict(mean_conditional_entropy_nats=float(np.mean(E)),
                joint_classes=len({tuple(v.ravel().round(12)) for key,v in table.items() if key[0]==k}),
                degree=degree, information_nats=float(np.log(2*N)-np.mean(E)))
    assert report['1']['joint_classes']==72 and report['2']['joint_classes']==36
    np.testing.assert_allclose(report['1']['mean_conditional_entropy_nats'],
                               report['2']['mean_conditional_entropy_nats'],atol=1e-13,rtol=0)
    pairs={}
    for name,other,blind in [('antipode',(12,.22,.22),2),('vary_a',(0,.08,.22),2),
                             ('vary_b',(0,.22,.08),1)]:
        key=(0,.22,.22)
        p0,p1=posterior(*key),posterior(*other)
        d=[float(tv(table[(k,*key)],table[(k,*other)])) for k in [1,2]]
        assert d[blind-1]<1e-14 and d[2-blind]>.02
        pairs[name]=dict(belief_TV=float(tv(p0,p1)),entropy_change=entropy(p1)-entropy(p0),
                         joint_TV_k1=d[0],joint_TV_k2=d[1])
    # A connected double cover C48 and two disjoint C24s project to the
    # same base: hidden start uniform, all cue/emission laws factor through x.
    for shift in [-1,0,1]:
        for s in range(2*N):
            assert ((s+shift)%(2*N))%N == (s%N+shift)%N
    return dict(scope='proposed synthetic experiment, exact calculations only',
                n_states=N,posterior_cases=N*len(level)**2,arms=report,pairs=pairs)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    print(json.dumps(check(),indent=2,allow_nan=False))
