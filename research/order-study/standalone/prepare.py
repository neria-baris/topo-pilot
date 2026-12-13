"""Prepare a local precision record using only prior rows, never fresh samples."""
import sys,os
from pathlib import Path
for name in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS']:
    os.environ[name]='2'
sys.path.insert(0,str(Path(__file__).resolve().parent))
import json
from datetime import datetime,timezone
import unittest
import numpy as np
import network, oracle, measure, inference


def save(path,obj):
    with path.open('x',encoding='utf-8') as f:
        json.dump(obj,f,indent=2,allow_nan=False,sort_keys=True)


def test_suite():
    suite=unittest.defaultTestLoader.discover(str(Path(__file__).resolve().parent))
    results=unittest.TextTestRunner(verbosity=1).run(suite)
    assert results.wasSuccessful() and results.testsRun>=18
    measure.checks()
    return results.testsRun


def run(archive,dest):
    assert __debug__
    dest.mkdir(exist_ok=True,parents=True)
    count=test_suite()
    identities=network.identity(archive)
    print('Model identity checks passed',flush=True)
    h=network.archived(archive)[:256]
    q,a=oracle.evaluate(h)
    w=oracle.expand(h).reshape(-1,32)
    data={}
    crosschecks={}
    for k in network.MODEL:
        logits,err=network.predict(archive,k,w)
        data[k],crosschecks[k]=measure.assess(h,q,a,logits.reshape(len(h),24,36))
        print('Pilot verification',k,err,flush=True)
    results=inference.pilot(data)
    save(dest/'identity.json',identities)
    save(dest/'precision.json',dict(utc=datetime.now(timezone.utc).isoformat(),tests=count,
         old_panel_first_rows=256,projection=results,agreement=crosschecks))
    print('Prospective precision',results,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
