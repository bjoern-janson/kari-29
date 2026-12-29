"""Independent forward simulator and prefix-code check of the optimum."""
from collections import Counter
import json
from pathlib import Path

report=json.loads(Path('results.json').read_text())
trials=json.loads(Path('trials.json').read_text())
tree=json.loads(Path('policy.json').read_text())
laws=range(256)
# Expanding light cone and independently updated infinite background.
def simulate(r):
    row=[1]
    bg=0
    history=[]
    for t in range(1,33):
        a=[bg,bg]+row+[bg,bg]
        row=[(r>>(4*u+2*v+w))&1 for u,v,w in zip(a,a[1:],a[2:])]
        bg=(r>>(7*bg))&1
        history.append(bytes([bg]*(33-t)+row+[bg]*(33-t)))
    return tuple(history)
states=[simulate(r) for r in laws]
groups=Counter(states)
assert len(groups)==report['full']['histories']
assert sum(v==1 for v in groups.values())==report['full']['singleton']
assert {str(k):v for k,v in Counter(groups.values()).items()}==report['full']['sizes']
assert all(a==b[::-1] for a,b in zip(states[30],states[86]))
assert len(set(s[:4] for s in states))==len(groups)
assert len(set(s[:3] for s in states))<len(groups)
for r in laws:
    policy=tree
    offset=start=0
    live=set(laws)
    for t in range(32):
        if not offset:
            if isinstance(policy,int):
                offset=policy
                start=t+1
            else:
                policy=policy[str(states[r][t][33])]
        goal=states[r][t]
        live={s for s in live if states[s][t][33]==goal[33] and
              states[s][t][33+offset]==goal[33+offset]}
        if len(live)==1:break
    assert trials[r]==[t+1 if len(live)==1 else 33,start,offset,len(live)]
    if r==30: assert start==5 and offset==3 and t==5
assert [r for r in laws if all(states[r][t][33]==states[30][t][33] for t in range(6))]==[30,86]
assert states[30][6][34]!=states[86][6][34]

# Encode each entire sensor transcript as an integer, earliest bit most
# significant. A prefix is unique when both its sorted neighbors diverge.
seq={x:[sum(row[33+x]<<(2*(31-t)) for t,row in enumerate(s)) for s in states]
     for x in range(-32,33)}
def costs(g,begin,x):
    mask=(1<<(2*(32-begin)))-1
    words=sorted((seq[0][r]<<1)|((seq[x][r]&mask) if x else 0) for r in g)
    ends=[33-((a^b).bit_length()+1)//2 for a,b in zip(words,words[1:])]
    return [max(i,j) for i,j in zip([0]+ends,ends+[0])]

# Non-singleton center-prefix groups, then bottom-up dynamic program.
levels=[]
for t in range(33):
    blocks={}
    for r in laws: blocks.setdefault(seq[0][r]>>(2*(32-t)),[]).append(r)
    levels.append(blocks)
prices=list(map(int,report['adaptive']))
dp={}
for t in range(32,-1,-1):
    for key,g in levels[t].items():
        if len(g)==1 or t==32:
            dp[key,t]=[(t if len(g)==1 else 33*len(g),0)]*len(prices)
            continue
        paid=min(sum(costs(g,t,x)) for x in seq if x)
        sub=[dp[k,t+1] for k in (key*4,key*4+1) if (k,t+1) in dp]
        dp[key,t]=[min((paid+p*len(g),len(g)),
                        (sum(v[i][0] for v in sub),sum(v[i][1] for v in sub)))
                   for i,p in enumerate(prices)]
for p,(cost,n) in zip(prices,dp[0,0]):
    row=report['adaptive'][str(p)]
    assert cost==row['score']*256 and n==row['purchases']
fixed={x:costs(laws,0,x) for x in seq}
for name,x in [('center',0),('right',1),('best_fixed',3),('random',None)]:
    delays=fixed[x] if x is not None else [v for k in seq if k for v in fixed[k]]
    row=report['summary'][name]
    assert sum(delays)==row['time']*len(delays) and delays.count(33)==len(delays)-row['identified']
assert min(sum(fixed[k]) for k in seq if k)==sum(fixed[3])
print('All 256 policy paths, full histories, fixed scores and six optimal costs passed.')

# Independent checks for both follow-ups, with explicit padded rows.
def step(rule,word):
    return ''.join(str(rule>>int(word[i:i+3],2)&1) for i in range(len(word)-2))
seed_results=json.loads(Path('seeds.json').read_text())
for row in seed_results:
    n=row['length']
    unique=[]
    for v in range(1<<(n-1),1<<n):
        if not v&1: continue
        p=f'{v:0{n}b}'
        if len({step(r,'000'+p+'00') for r in laws})==256: unique.append(p)
    assert unique==row['winners']
reset=json.loads(Path('reset.json').read_text())
assert len({''.join(step(r,p) for p in reset['patterns']) for r in laws})==256
print('Single-preparation and repeated-preparation designs passed.')
