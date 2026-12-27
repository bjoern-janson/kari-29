"""Cross-check via explicit neighbor sets and inverse traversal of positive orbits."""
from pathlib import Path
from itertools import combinations
from functools import reduce
from operator import and_
from math import lcm
import json

root = Path(__file__).parent
edges = list(combinations(range(5), 2))
def bit(i,j):
    return 1 << edges.index(tuple(sorted((i,j))))

def counts(x):
    adj = [set() for _ in range(5)]
    for k,(i,j) in enumerate(edges):
        if x & 1<<k:
            adj[i].add(j)
            adj[j].add(i)
    return [len(adj[i]&adj[j]) for i,j in edges]

common = [counts(x) for x in range(1024)]
def shifts(law):
    pred = dict(odd=lambda x:x%2, one=lambda x:x==1, any=lambda x:x>0,
                even=lambda x:x%2==0, idle=lambda x:False)[law]
    return [sum(1<<i for i,c in enumerate(row) if pred(c)) for row in common]

def stream(a,b):
    # Iterate until a repeated state or a broken target projection.
    p,c = a,b
    seq = []
    while True:
        if c&19 != (a if len(seq)%2 else b)&19:
            return None
        seq.append(c>>9)
        p,c = c,p^F[c]
        if (p,c)==(a,b):
            if len(seq)%2 and a&19!=b&19:
                return None
            return seq

def at3(a,b):
    c = a^F[b]
    return (c^F[b^F[c]])>>9

def unequal(a,b):
    return any(a[i%len(a)]!=b[i%len(b)] for i in range(lcm(len(a),len(b))))

def twin(z):
    return (bool(z&4), bool(z&32),bool(z&128))==(bool(z&8),bool(z&64),bool(z&256))

renamings=[]
for i,j in edges:
    p=sorted(set(range(5))-{i,j})+[i,j]
    bits=[bit(p[a],p[b]) for a,b in edges]
    renamings.append([sum(k for h,k in enumerate(bits) if x & (1<<h)) for x in range(1024)])

def confirm(row,ctrl):
    wires=[x for x in range(1024) if x&19==0]
    masks={key:{} for key in ('tick3','by8','pulse','unbounded')}
    clean=asym=free=free_asym=0
    for p in wires:
        for q in wires:
            symmetric=twin(p) and twin(q)
            for k,others in [(1,(2,16)),(2,(1,16)),(16,(1,2))]:
                b=q|k
                states=[p|i for i in (k,*others)]
                u,v,w=[at3(s,b) for s in states]
                if u!=v==w:
                    free+=3
                    free_asym+=3*(not symmetric)
                if row['law']=='idle':
                    clean+=1
                    asym+=not symmetric
                    continue
                a,x,y=[stream(s,b) for s in states]
                if not (a and x and y):
                    continue
                clean+=1
                asym+=not symmetric
                ticks=[t for t in range(1,9) if a[t%len(a)]!=x[t%len(x)]==y[t%len(y)]]
                tests=[3 in ticks, bool(ticks), any(a)!=any(x)==any(y), unequal(a,x) and unequal(a,y)]
                for mark,accept in zip(masks.values(),tests):
                    if accept:
                        assert symmetric
                        for r,perm in enumerate(renamings):
                            for s in states:
                                key=perm[s],perm[b]
                                mark[key]=mark.get(key,0)|(1<<r)
    assert (clean,asym)==(row['cleanPerPair'],row['asymmetricCleanPerPair'])
    assert (free,free_asym)==(ctrl['passes'],ctrl['asymmetric'])
    for key,mark in masks.items():
        obs=row[key]
        assert obs['asymmetricAssignments']==0
        assert obs['passing']==len(mark)
        assert obs['assignments']==sum(x.bit_count() for x in mark.values())
        seen=set()
        cycles=always=fixed=entries=0
        wait=None
        for start in mark:
            if start in seen:continue
            cycles+=1
            s=start
            values=[]
            gap=0
            while True:
                assert s not in seen
                seen.add(s)
                values.append(mark.get(s,0))
                a,b=s
                s=b^F[a],a
                if s in mark:
                    entries+=int(gap>0)
                    wait=max(wait or 0,gap)
                    gap=0
                else:gap+=1
                if s==start:break
            always+=int(all(values))
            fixed+=int(bool(reduce(and_,values)))
        assert (len(seen),cycles,always,fixed,entries,entries,wait)==tuple(obs[k] for k in
            ('reachable','touchingCycles','alwaysCycles','fixedPairCycles','entries','exits','maxWait'))
        if wait is not None:
            w=obs['witness']
            s=tuple(w['start'])
            for _ in range(wait):
                assert s not in mark
                a,b=s
                s=b,a^F[b]
            assert list(s)==w['hit'] and mark[s] & (1<<w['pair'])
            a,b=s
            for t in range(1,w['period']+1):
                a,b=b,a^F[b]
                assert ((a,b)==s)==(t==w['period'])

rows=json.loads((root/'results.json').read_text())
controls=json.loads((root/'control.json').read_text())
baseline=json.loads((root.parent.parent/'results.json').read_text())
assert len(rows)==len(controls)==5
for row,ctrl in zip(rows,controls):
    law=row['law']
    assert law==ctrl['law']
    F=shifts(law)
    assert row['cycles']==sum(next(r['cycles'] for r in baseline['census'] if r['law']==law and r['n']==5).values())
    confirm(row,ctrl)
    print(law,'passed')
