"""Verify inverse search against forward simulation and bound all lengths."""
from pathlib import Path
import json
from collections import Counter

windows=[set(),set()]
for line in Path('../seed/cones.txt').read_text().splitlines():
    p,s,f=map(int,line.split())
    windows[p].add(s)
prefixes=[[{s%2**n for s in w} for n in range(26)] for w in windows]
data={}
for line in Path('counts.txt').read_text().splitlines():
    p,m,*fields=map(int,line.split())
    data[p,m]=fields
assert len(data)==242

def passes(p,x):
    history=0
    for t in range(220):
        c=p^(t&1)
        history=(history>>1)|((x&1)<<24)
        if t<24:
            if history>>(24-t) not in prefixes[p][t+1]:return t
        elif history not in windows[c]:return t
        x=(x>>1)^(x|(x<<1)|c)
    raise AssertionError('cap reached')

def edge(t):
    x=1
    for _ in range(t):x=(x<<2)^((x<<1)|x)
    return (x>>t)&1,int(bin(x%(1<<t))[2:].zfill(t)[::-1],2) if t else 0

def stats(values,m):
    scores=[v for v in values if v>=m]
    best=max(scores,default=-1)
    return len(scores),best,scores.count(best)

for p in range(2):
    counts=Counter({x:1 for x in windows[p]})
    for n in range(121):
        d=data[p,n]
        if n>25:
            counts=Counter({s:sum(counts[((s<<1)&((1<<25)-1))|b] for b in (0,1))
                            for s in windows[p^((n-25)&1)]})
        assert d[0]==(sum(counts.values()) if n>=25 else len(prefixes[p][n]))
        phase,word=edge(n)
        shift=max(0,n-16)
        def aligned(x):return phase==p and (x>>shift)==(word>>shift)
        for offset in (1,6):
            count,best,ties,hi,lo=d[offset:offset+5]
            if count:
                example=hi<<64|lo
                assert example.bit_length()==n and passes(p,example)==best<220
                assert offset==1 or aligned(example)
                assert 1<=ties<=count
            else: assert best==-1 and ties==0
        if n<=17:
            scores={x:passes(p,x) for x in range((1<<n)//2,1<<n)}
            assert tuple(d[1:4])==stats(scores.values(),n)
            assert tuple(d[6:9])==stats([v for x,v in scores.items() if aligned(x)],n)

# Integer certificate for exponential growth using two-step transitions.
def advance(weights):
    return {(p,x):sum(weights.get((1-p,(x>>1)|(b<<24)),0) for b in (0,1))
            for p,x in weights}
weights={(p,x):1 for p in (0,1) for x in windows[p]}
for _ in range(120): weights=advance(weights)
two=advance(advance(weights))
assert min(weights.values())>0
assert all(1000*two[i]<=1261*weights[i] for i in weights)
print('Passed all counts by length, all stored examples, exhaustive left supports through 17 and integer bound.')
print('weight range',min(weights.values()),max(weights.values()))
from witness import replay
example=json.loads(Path('example.json').read_text())
assert int(example['left']).bit_length()<=120
assert replay(example['phase'],int(example['left']),int(example['right']),145)==example['updates']==130
assert max(max(m-1,data[p,m][2]) for p,m in data)==140
assert max(max(m-1,data[p,m][7]) for p,m in data)==125
print('Bounds checked, explicit 130-update example replayed.')
