import json
from pathlib import Path
import numpy as np
from babel import step,search
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v02'))
from run import world

def population():
    rows=json.loads((Path(__file__).resolve().parents[1]/'v02/runs.json').read_text())
    plans=np.array([[np.array(a['plan'])[a['code']] for a in r['agents']] for r in rows])
    return plans,np.array([r['tests']['full'][0]==1 for r in rows])

def evaluate(plans,good,reward,programs,mode,order_seed=None):
    rng=np.random.default_rng(304)
    n=len(plans)
    ids=np.arange(n)
    order=ids if order_seed is None else np.random.default_rng(order_seed).permutation(n)
    memory=np.zeros((2,n,n),int)
    records={k:[] for k in ['home','new','home_again','return']}
    for visit in range(n*2):
        rot=visit%n
        js=order[(np.argsort(order)+rot)%n]
        key=('home' if rot==0 else 'new') if visit<n else ('home_again' if rot==0 else 'return')
        if mode=='fresh':
            memory.fill(0)
        ka,kb=(0,0) if mode=='global' else (js,ids)
        sa,sb=memory[0,ids,ka],memory[1,js,kb]
        scores=[]
        for x,y in rng.integers(16,size=(6,2,n)):
            r,sa,sb=step(*programs,plans[ids,0,x],plans[js,1,y],x,y,sa,sb,reward)
            scores.append(r)
        memory[0,ids,ka],memory[1,js,kb]=sa,sb
        x,y=np.indices((16,16))
        grid=step(*programs,plans[ids,0][:,x],plans[js,1][:,y],x,y,
                  sa[:,None,None],sb[:,None,None],reward)[0]
        records[key].append(np.column_stack((good & good[js],np.array(scores).T,
                                              (grid==2).all(axis=(1,2)))))
    out={}
    for key,parts in records.items():
        data=np.vstack(parts)
        out[key]={}
        for label,rows in [('all',data),('both_perfect',data[data[:,0]==1])]:
            out[key][label]=dict(n=len(rows),hits=(rows[:,1:7]==2).sum(0).tolist(),
                                grid=int(rows[:,-1].sum()))
    return out

def run():
    plans,good=population()
    reward=world()
    training=search(plans[:64],reward)
    results={}
    for mode in ('frozen','shared','global','fresh','indexed'):
        pair={'frozen':[0,0],'shared':[training['shared']]*2}.get(mode,training['programs'])
        results[mode]=evaluate(plans[64:],good[64:],reward,pair,mode)
    return dict(training=training,results=results)

if __name__=='__main__':
    print(json.dumps(run(),indent=2))
