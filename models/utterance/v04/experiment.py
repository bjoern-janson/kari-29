"""Replay v0.2 policies in the physical graph engine with anonymous contacts."""
from collections import Counter
import json
from pathlib import Path
import sys
import numpy as np
from learner import Listener

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'v02'))
from run import world


def load():
    rows=json.loads((root/'v02/runs.json').read_text())[64:]
    plans=np.array([[np.array(a['plan'])[a['code']] for a in row['agents']]
                    for row in rows])
    perfect=np.array([row['tests']['full'][0]==1 for row in rows])
    return plans,perfect


def payoffs(me,peer,role,table):
    x,y=np.indices((16,16))
    a,b=(me[x],peer[y]) if role==0 else (peer[x],me[y])
    result=[]
    for action in range(4):
        # Bit zero inverts the focal receive wire. Bit one inverts its send wire.
        to_a=(b&1)^((action>>role)&1)
        to_b=(a&1)^((action>>(1-role))&1)
        u=(a>>(1+to_a))&1
        v=(b>>(1+to_b))&1
        result.append(table[x,y,2*u+v].ravel())
    return np.array(result)


def play(model, grid, contexts):
    model.start()
    scores=[]
    actions=[]
    for context in contexts:
        a=model.choose()
        r=int(grid[a,context])
        model.observe(a,r)
        scores.append(r)
        actions.append(a)
    return scores,actions


def tour(plans,ids,table):
    logs={m:[[],[]] for m in ['memory','fresh','frozen']}
    sizes=[]
    for role in range(2):
        for i in ids:
            rng=np.random.default_rng(4000+100*role+int(i))
            grids={j:payoffs(plans[i,role],plans[j,1-role],role,table) for j in ids}
            agent=Listener()
            size=[]
            for t in range(2):
                for j in rng.permutation(ids):
                    ctx=rng.integers(256,size=6)
                    grid=grids[j]
                    for name,model in [('memory',agent),('fresh',Listener()),('frozen',None)]:
                        if model:
                            scores,actions=play(model,grid,ctx)
                            choice=model.best()
                            matches=model.matches()
                            recognized=(len(matches)==1 and
                                        np.all(grid==np.array(matches[0])[:,None]))
                        else:
                            scores=grid[0,ctx]
                            choice=0
                            recognized=False
                        logs[name][t].append([*(np.array(scores)==2),
                                              np.all(grid[choice]==2),recognized])
                size.append(len(agent.book))
            sizes.append(size)
    result={'meetings_per_tour':2*len(ids)**2,
            'profiles_after_each_tour':[dict(sorted(Counter(int(s[k]) for s in sizes).items()))
                                       for k in range(2)]}
    for name,batches in logs.items():
        result[name]=[]
        for batch in batches:
            totals=np.sum(batch,axis=0).tolist()
            result[name].append(dict(hits=totals[:6],perfect_grid=totals[6],
                                     unique_correct_profile=totals[7]))
    return result


def challenge(plans,ids,table):
    # For each focal observer find two distinct people with equivalent changed behavior.
    trials=0
    hits=np.zeros(6,int)
    examples=[]
    for role in range(2):
        for i in ids:
            rng=np.random.default_rng(41000+100*role+int(i))
            model=Listener()
            for j in rng.permutation(ids):
                g=payoffs(plans[i,role],plans[j,1-role],role,table)
                play(model,g,rng.integers(256,size=6))
            for j in ids:
                old=plans[j,1-role]
                k=next(k for k in ids if k!=j and np.array_equal(plans[k,1-role],old^1))
                changed=payoffs(plans[i,role],old^1,role,table)
                replacement=payoffs(plans[i,role],plans[k,1-role],role,table)
                assert np.array_equal(changed,replacement)
                before=payoffs(plans[i,role],old,role,table)
                scores,actions=play(model,before,rng.integers(256,size=6))
                for t,c in enumerate(rng.integers(256,size=6)):
                    a=model.choose()
                    r=int(changed[a,c])
                    model.observe(a,r)
                    hits[t]+=int(r==2)
                    scores.append(r)
                    actions.append(a)
                if not examples:
                    examples.append(dict(focal=int(i+64),role=role,old=int(j+64),
                                         replacement=int(k+64),scores=scores,actions=actions))
                trials+=1
    return dict(trials=trials,hits=hits.tolist(),example=examples[0])


def run():
    plans,ok=load()
    table=world()
    ids=np.where(ok)[0]
    return dict(classes=[sorted(Counter(map(tuple,plans[ids,i])).values()) for i in (0,1)],
                perfect=tour(plans,ids,table),all=tour(plans,np.arange(64),table),
                change=challenge(plans,ids,table))


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
