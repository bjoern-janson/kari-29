import json
from game import *

def report(pressure):
    x=schedule(range(128))
    types=x[1]
    out={}
    base=None
    for name in ['A','B','C','D','E','F','D75','F75']:
        run=play(x,name[0],pressure,prior=.75 if name.endswith('75') else .25)
        words=run[0]
        if name=='C':
            base=words[:,:PRE]
        if base is not None:
            assert np.array_equal(base,words[:,:PRE])
        leader=stats(words[:,PRE-12:PRE],types[:,PRE-12:PRE])
        measures=summary(run,types,leader)
        if name=='C':
            out['weak']=int((measures['pre']<.1).sum())
        out[name]={k:v.tolist() for k,v in measures.items()}
        out[name]['leader']=leader.tolist()
        out[name]['trace']=np.stack([gap(words[:,t:t+4],types[:,t:t+4])[np.arange(len(types)),leader]
                                  for t in range(PRE,T,4)]).mean(1).tolist()
    return out

if __name__=='__main__':
    print(json.dumps({k:report(i) for i,k in enumerate(['cooperative','imitation'])},separators=(',',':')))
