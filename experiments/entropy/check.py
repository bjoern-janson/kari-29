"""Cross-check full-strip determinization, and independently replay graph construction."""
import sys,json
from pathlib import Path
import numpy as np
from measure import groups,measure
sys.path.insert(0,str(Path('../support').resolve()))
from build import build
from generate import lift

def reference(g):
    # Literal set construction without reducing vertices or hashing by hand.
    sets=[frozenset(range(len(g)))]
    ids={sets[0]:0}
    out=[]
    for s in sets:
        row=[]
        for bit in (0,1):
            t=frozenset(int(v) for i in s if g[i][0]==bit for v in g[i][1:])
            if not t: row.append(-1);continue
            if t not in ids:
                ids[t]=len(sets)
                sets.append(t)
            row.append(ids[t])
        out.append(row)
    return np.array(out)

def equivalent(a,b):
    # Equal enabled words from state zero.
    queue=[(0,0)]
    seen=set(queue)
    for i,j in queue:
        for x,y in zip(a[i],b[j]):
            assert (x<0)==(y<0)
            if x>=0 and (x,y) not in seen:
                queue.append((x,y));seen.add((x,y))

def direct(k,detail):
    x,adj,labels,size=detail
    for z,b in zip(np.flatnonzero(size>1),groups(k),strict=True):
        ids=np.flatnonzero(labels==z)
        a=adj[ids][:,ids]
        g=np.column_stack(((x[ids]&3)!=2,a.indices[a.indptr[:-1]],a.indices[a.indptr[1:]-1]))
        equivalent(reference(g),b)

if __name__=='__main__':
    rows=json.loads(Path('results.json').read_text())
    old=np.arange(2,dtype=np.int64)
    for k in range(1,len(rows)+1):
        r=rows[str(k)]
        assert 0<=r['upper']-r['lower']<=10
        if k>1: assert r['lower']<=rows[str(k-1)]['upper']
        if k<=12:
            old,_,detail=lift(old,k,True)
            direct(k,detail)
        if k<=10 or k==20:
            full=np.array(build(k)) if k<=10 else np.loadtxt('../support/graph.txt',dtype='i')
            # Full graph uses two starting states (the two phases).
            f=measure([full])
            assert max(f['lower'],r['lower'])<=min(f['upper'],r['upper'])
    print('Full language rates agree through 10 and at 20. Unreduced automata agree through 12.')
