import json
from pathlib import Path
from subprocess import check_output
import numpy as np
from agent import Agent


def world():
    rows = np.array(json.loads(check_output(['node', str(Path(__file__).with_name('arena.js'))])))
    table = np.zeros((16,16,4),int)
    x,y = rows[:,:2].T
    table[x,y] = rows[:,2:]
    assert np.all(table[x,y] == rows[:,2:]) and np.all(np.bincount(16*x+y)==16)
    return table


def split(rng):
    # Regular bipartite holdout independent of both agents' labels.
    return (rng.permutation(16)[:,None]+rng.permutation(16)[None,:])%16 < 4


def batch(table, mask, pair):
    x,y=np.where(mask)
    return pair[0].code[x], pair[1].code[y], table[x,y].T


def fit(table,mask,pair,silent=False):
    a,b=pair
    x,y,r=batch(table,mask,pair)
    trace=[]
    for _ in range(8):
        def trial_a(p):
            u=(p >> (1 + (0 if silent else b.send(y)))) & 1
            v=b.act(y,0 if silent else p&1)
            return r[2*u+v,np.arange(len(y))]
        a.improve(x,trial_a)
        def trial_b(p):
            u=a.act(x,0 if silent else p&1)
            v=(p >> (1 + (0 if silent else a.send(x)))) & 1
            return r[2*u+v,np.arange(len(x))]
        b.improve(y,trial_b)
        trace.append(score(table,mask,pair,'mute' if silent else 'live')[0])
    return trace


def score(table,mask,pair,mode):
    a,b=pair
    x,y,r=batch(table,mask,pair)
    sa,sb=a.send(x),b.send(y)
    if mode=='mute':
        sa=sb=0
    elif mode=='invert':
        sa,sb=1-sa,1-sb
    elif mode=='shuffle':
        # Exact expectation for independent marginal draws on both wires.
        result=np.zeros(2)
        for i in range(2):
            for j in range(2):
                result+=np.mean(sa==i)*np.mean(sb==j)*outcome(r,a.act(x,j),b.act(y,i))
        return result
    elif mode!='live':
        raise ValueError(mode)
    return outcome(r,a.act(x,sb),b.act(y,sa))


def outcome(r,u,v):
    payoff=r[2*u+v,np.arange(len(u))]
    return np.array([np.mean(payoff==2),payoff.mean()/2])


def decode(pair):
    results=[]
    for i,agent in enumerate(pair):
        z=np.arange(16)
        expected=(z&1)^(((z>>1)&1) & ((z>>(2+i))&1))
        sent=agent.send(agent.code)
        diff=expected^sent
        results.append(dict(polarity=int(diff[0]) if np.all(diff==diff[0]) else None,
                            sensitive=int(np.sum(agent.act(agent.code,0)!=agent.act(agent.code,1))),
                            code=agent.code.tolist(),plan=agent.plan.tolist()))
    return results


def create(seed):
    rng=np.random.default_rng(seed)
    held=split(rng)
    return held,(Agent(rng),Agent(rng))


def experiment(table):
    full=np.ones((16,16),bool)
    population=[]
    runs=[]
    for seed in range(128):
        held,pair=create(seed)
        _,silent=create(seed)
        trace=fit(table,~held,pair)
        fit(table,~held,silent,True)
        tests={mode:score(table,held,pair,mode).tolist()
               for mode in ('live','mute','invert','shuffle')}
        tests['silent']=score(table,held,silent,'mute').tolist()
        tests['silent_full']=score(table,full,silent,'mute').tolist()
        tests['full']=score(table,full,pair,'live').tolist()
        runs.append(dict(seed=seed,trace=trace,tests=tests,agents=decode(pair)))
        population.append(pair)
    for i,item in enumerate(runs):
        strangers=[score(table,full,(population[i][0],other[1]),'live')
                   for j,other in enumerate(population) if i!=j]
        item['stranger']=np.mean(strangers,axis=0).tolist()
    return runs


if __name__=='__main__':
    print(json.dumps(experiment(world()),separators=(',',':')))
