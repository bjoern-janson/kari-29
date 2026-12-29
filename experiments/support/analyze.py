import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
E=np.loadtxt('graph.txt',dtype='i')
N=len(E)
i,b=np.where(E>=0)
A=csr_matrix((np.ones(len(i),dtype='int64'),(i,E[i,b])),shape=(N,N))
_,groups=connected_components(A,connection='strong')
import json
from pathlib import Path
w=np.ones(N,dtype=np.int64)
lengths={}
for t in range(551):
    assert 0<w.min() and w.max()<2**61
    lengths[t]=list(map(int,w[:2]))
    if t<550:w=A@w
assert all(1000*int(a)<=1113*int(b) for a,b in zip(A@(A@w),w))
classes=[]
for z in np.argsort(np.bincount(groups))[::-1]:
    nodes=set(np.flatnonzero(groups==z))
    if len(nodes)==1:
        v=next(iter(nodes))
        assert v not in E[v]
        continue
    def advance(d,b):return {E[x,b] for x in d if E[x,b] in nodes}
    branches=sum(all(y in nodes for y in E[x]) for x in nodes)
    if not branches:continue
    def gaps(d):
        for j in range(1,len(nodes)+1):
            if not d:return
            y=advance(d,0)
            if y:yield j,y
            d=advance(d,1)
        assert not d
    assert advance(nodes,0)
    pairs=[(j,k) for j,d in gaps(advance(nodes,0)) for k,_ in gaps(d)]
    # An infinite string of ones would have periodic output.
    classes.append(dict(size=len(nodes),branches=branches,pairs=pairs))
assert len(classes)==2
report=dict(states=N,max_weight=int(w.max()),branching_components=classes,
            counts={t:lengths[t] for t in (25,120,136,180,207)})
print(report)
Path('summary.json').write_text(json.dumps(report,indent=2)+'\n')

def check(p,x):
    state=p
    for t in range(255):
        state=E[state,x&1]
        if state<0:return t
        x=(x>>1)^(x|(x<<1)|(p^(t&1)))
    raise AssertionError('cap hit')

records={}
for line in Path('counts.txt').read_text().splitlines():
    p,m,n,best,ties,word=line.split()
    p,m,n,best,ties=map(int,(p,m,n,best,ties))
    assert n==lengths[m][p]
    if ties:
        x=0 if word=='-' else int(word[::-1],2)
        assert m==x.bit_length() and check(p,x)==best
    records[p,m]=best
assert len(records)==362
for m in (120,180):
    best=max(max(j-1,v) for (p,j),v in records.items() if j<=m)
    print(m,best)
for n,p,total in (map(int,l.split()) for l in Path('direct.txt').read_text().splitlines()):
    assert total==lengths[n][p]
assert len(Path('direct.txt').read_text().splitlines())==4
import sys
sys.path.insert(0,str(Path('../edge').resolve()))
from witness import replay
case=json.loads(Path('../edge/example.json').read_text())
assert replay(case['phase'],int(case['left']),int(case['right']),145)==130
assert check(case['phase'],int(case['left']))>=130
print('All stored witnesses, direct counts and Experiment 24 control passed')
case=json.loads(Path('example.json').read_text())
assert int(case['left']).bit_length()<=180
assert replay(case['phase'],int(case['left']),int(case['right']),215)==192
assert check(case['phase'],int(case['left']))>=192
print('192-flip row passed')
