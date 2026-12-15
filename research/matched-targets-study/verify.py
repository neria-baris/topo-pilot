"""No-retraining verification of parameters, conditional profiles and JSON metrics."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

from run import (ARMS, Net, SEEDS, belief, calibrate, draw, dynamics, forecast, inference,
                 panel, target_kernel)
from summarize import load_rows


def assert_equal(a,b):
    if isinstance(a,dict):
        if a.keys()!=b.keys():
            raise ArithmeticError("schema changed")
        for k in a:
            assert_equal(a[k],b[k])
    elif isinstance(a,float):
        np.testing.assert_allclose(a,b,atol=2e-6,rtol=1e-6)
    elif a!=b:
        raise ArithmeticError("fields differ")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("fits",type=Path)
    f=p.parse_args().fits
    rows=load_rows(f)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    for key,mix,g,square in ARMS:
        T,E=dynamics(square)
        C=T@target_kernel(mix)
        a=calibrate(belief(T,E,draw(T,E,8192,990016))@C,g)
        for seed in SEEDS:
            tag=f"{seed}-{key}"
            torch.manual_seed(seed)
            init=Net()
            net=Net()
            with np.load(f/(tag+"-weights.npz"),allow_pickle=False) as z:
                net.load_state_dict({k:torch.from_numpy(z[k]) for k in z.files},strict=True)
            with np.load(f/(tag+".npz"),allow_pickle=False) as profiles:
                for j,rep in enumerate((200000,300000)):
                    h=draw(T,E,12*96,seed+rep,True)
                    q=forecast(belief(T,E,h)@C,a)
                    last_p=forecast((E.T/E.T.sum(1,keepdims=True))@C,a)
                    row,pr=panel(h,q,last_p[h[:,-1]],net,inference(init,h)[1],key,seed,j,a)
                    assert_equal(row,rows[seed,key,j])
                    for k,v in pr.items():
                        np.testing.assert_allclose(v,profiles[f"{j}_{k}"],atol=2e-6,rtol=1e-6)
            print("PASS replay",tag,flush=True)


if __name__=="__main__":
    main()

