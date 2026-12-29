"""Cross-check cyclic pairs by starting with all graph paths, then forward replay."""
from pathlib import Path
import json
from cycles import E,candidates
def alternate_search(p):
    def follow(s,t,v):
        if t==p:
            # check fundamental period, then exact compatibility by repeating
            turns=[tuple(v[i:]+v[:i]) for i in range(0,p,2)]
            if len(set(turns))<p//2:return
            seen=set()
            while s not in seen:
                seen.add(s)
                for b in v:
                    s=E[s][b]
                    if s<0:return
            yield max(sum(b<<i for i,b in enumerate(w)) for w in turns)
        else:
            for b,d in enumerate(E[s]):
                if d>=0: yield from follow(d,t+1,v+[b])
    return set(follow(0,0,[]))
def f(a,b,c):return (30>>(4*a+2*b+c))&1

periods={}
for line in Path('periods.txt').read_text().splitlines():
    p,l,*fields=line.split()
    periods[int(p),int(l)]=fields
for p in range(2,53,2):
    assert set(candidates(p))==alternate_search(p)=={l for q,l in periods if q==p}
rings=[]
for (p,l),fields in periods.items():
    if fields==['timeout']:
        assert p>48
        continue
    pre,k,*weights=map(int,fields)
    assert len(weights)==p and min(weights)*7>=k
    if pre:continue
    a=[t%2 for t in range(p)]
    b=[l>>t&1 for t in range(p)]
    cols=[]
    for _ in range(k):
        cols.append(a)
        a,b=b,[a[t]|b[t] for t in range(p)] # apply XOR below using the shifted column
        b=[a[(t+1)%p]^b[t] for t in range(p)]
    assert a==cols[0] and b==cols[1]
    row=[c[0] for c in cols]
    for t in range(p):
        assert sum(row)==weights[t] and row==[c[t] for c in cols]
        row=[f(row[(j+1)%k],row[j],row[j-1]) for j in range(k)]
    assert row==[c[0] for c in cols]
    rings.append((p,k,min(weights)))
assert rings==[(4,7,1),(6,84,43),(10,155,68),(14,728,342)]
print('Cyclic candidates agree and rings replayed:',rings)
old=json.loads(Path('../inverse/results.json').read_text())
bounds=[list(map(int,l.split())) for l in Path('bounds.txt').read_text().splitlines()]
assert len(bounds)==511
for i,(n,lo,saving) in enumerate(bounds):
    assert n==i+1 and (n+6)//7-lo==saving and 0<=saving<=2
    if n<=240:assert lo==old[i]['minimum']
    if i:assert 0<=lo-bounds[i-1][1]<=1
print('Nonzero saving bounds beyond 240:',[n for n,l,s in bounds if n>240 and s])
