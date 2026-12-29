"""Exploratory policy: start coverage immediately, allowing ambiguous supports."""
import json,subprocess
from statistics import median
import numpy as np
from learner import supports,learn

def policy(k):
    groups=supports(k)
    inputs=np.arange(1024)
    projected=np.array(groups)[:,None]&inputs
    missing=np.ones(projected.shape,dtype=bool)
    def choose(order,spaces):
        # A given mask has the same observed keys for every output.
        # Count each eligible mask once, even if several outputs retain it.
        left=set().union(*spaces)
        score=missing[[s in left for s in groups]].sum(axis=0)
        x=order[score[order].argmax()]
        missing[projected==projected[:,x,None]]=False
        return x
    return choose

if __name__=='__main__':
    truth=json.loads(subprocess.check_output(['node','../synthesis/oracle.js']))
    results={}
    for k in (6,7):
        rows=[]
        for seed in range(32):
            answer,seen,unique,masks=learn(truth.__getitem__,k,seed,False,policy(k))
            assert answer==truth
            rows.append(dict(seed=seed,queries=len(seen),unique=unique,
                             held_out=1024-len(seen),errors=0))
        q=[r['queries'] for r in rows]
        print(k,min(q),median(q),max(q),[sum(n<=b for n in q) for b in (128,256)],flush=True)
        results[str(k)+'-coverage']=rows
    with open('followup.json','w') as f: json.dump(results,f,indent=2);f.write('\n')
