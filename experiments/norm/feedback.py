"""Exploratory follow-up. Begin imitation only at the first bulletin."""
from game import *
import json

def compare():
    x=schedule(range(128))
    types=x[1]
    result={}
    for arm,mode in [('C','once'),('D','once'),('E','once'),('D','repeat'),
                     ('E','repeat'),('D','refresh'),('E','refresh'),('F','refresh'),('E','yoked')]:
        run=play(x,arm,1,mode=mode,switch=True,yoked=weights if mode=="yoked" else None)
        words=run[0]
        if arm=='C':
            base=words[:,:PRE]
            first=stats(base[:,-12:],types[:,PRE-12:PRE])
        assert np.array_equal(base,words[:,:PRE])
        metrics=summary(run,types,first)
        series=np.stack([gap(words[:,t-12:t],types[:,t-12:t]) for t in range(PRE,T+1,12)])
        if arm=='E' and mode=='refresh':
            weights=series[:-1].max(-1)
        leaders=series.argmax(-1)
        metrics['changes']=(leaders[1:]!=leaders[:-1]).sum(0)
        metrics['strength']=series[-1].max(-1)
        result[arm+'_'+mode]={k:v.tolist() for k,v in metrics.items()}
        result[arm+'_'+mode]['leaders']=leaders.T.tolist()
    return result

if __name__=='__main__':
    print(json.dumps(compare(),separators=(',',':')))
