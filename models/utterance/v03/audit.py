"""Independent scalar replay. No engine table, planner or polarity labels needed."""
from pathlib import Path
import json
import numpy as np


def action(p,q,s,t,x,y):
    # Scalar joint policy and rewards from the two common-neighbor equations.
    def gate(program,memory,bit,shift):
        return (program//2**(shift+bit))%2 if memory else bit
    a,b=agents[x[0]][0][x[1]],agents[y[0]][1][y[1]]
    outa=gate(p,s,a%2,6)
    outb=gate(q,t,b%2,6)
    u=(a//2**(1+gate(p,s,outb,8)))%2
    v=(b//2**(1+gate(q,t,outa,8)))%2
    i,j=x[1],y[1]
    want_u=(j%2)^((i>>3)&(i>>2)&1)^((j>>1)&(j>>3)&1)
    want_v=(i%2)^((i>>1)&(i>>2)&1)^((j>>1)&(j>>2)&1)
    r=int(u==want_u)+int(v==want_v)
    return r,(p//2**(3*s+r))%2,(q//2**(3*t+r))%2


data=json.loads(Path('results.json').read_text())
raw=json.loads(Path('../v02/runs.json').read_text())
agents=[[[a['plan'][i] for i in a['code']] for a in row['agents']] for row in raw]
training=data['training']
p,q=training['programs']
rng=np.random.default_rng(303)
order=rng.permutation(64).tolist()
peers=dict(zip(order,order[-1:]+order[:-1]))
draws=rng.integers(16,size=(6,64,2)).tolist()
def fitness(a,b):
    total=0
    for i in range(64):
        s=t=0
        for turn in draws:
            x,y=turn[i]
            r,s,t=action(a,b,s,t,(i,x),(peers[i],y))
            total+=r
    return total

assert fitness(p,q)==training['points']
assert fitness(training['shared'],training['shared'])==training['shared_points']
print('Both selected training scores replayed.')
# Independently verify the 4,032 first meetings, all subsequent returns and
# the first-meeting frozen grid for the primary condition.
rng=np.random.default_rng(304)
mem={}
for cycle in range(2):
    for offset in range(64):
        if offset==0:
            hits=[0]*6
            grid=0
        contexts=rng.integers(16,size=(6,2,64)).tolist()
        for i in range(64):
            j=(i+offset)%64
            s,t=mem.get((i,j),(0,0))
            for z,(xs,ys) in enumerate(contexts):
                r,s,t=action(p,q,s,t,(64+i,xs[i]),(64+j,ys[i]))
                hits[z]+=r==2
            mem[i,j]=s,t
            grid+=all(action(p,q,s,t,(64+i,x),(64+j,y))[0]==2
                      for x in range(16) for y in range(16))
        if offset in (0,63):
            key=[['home','new'],['home_again','return']][cycle][int(offset!=0)]
            expected=data['results']['indexed'][key]['all']
            assert hits==expected['hits'] and grid==expected['grid']
            hits=[0]*6
            grid=0
print('Indexed first encounters, returns and all-context pass counts replayed.')
# Check all four compatibility classes under the learned gates.
for a in (0,1):
    for b in (0,1):
        s=t=0
        trail=[]
        for _ in range(6):
            r=int(a==s)+int(b==t)
            trail.append(r)
            s,t=(p>>(3*s+r))&1,(q>>(3*t+r))&1
        assert (s,t)==(a,b) and trail[2:]==[2]*4
        print('required input inversions',a,b,'team points',trail)
