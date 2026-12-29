"""Integer bounds on the spectral radius, followed by log2 for display."""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from pathlib import Path
import math,json,sys
D=10**9
def groups(k):
    arr=np.fromfile(f'{k}.graph',dtype='i')
    while len(arr):
        n=int(arr[0])
        yield arr[1:1+2*n].reshape(n,2)
        arr=arr[1+2*n:]
    assert not len(arr)

def bounds(a):
    if a.sum()==len(a.indptr)-1:return D,D
    v=np.ones(a.shape[0])
    for step in range(30000):
        w=a@v
        if step%100==99 and np.ptp(w/v)<1e-10:break
        v+=w
        v/=v.max()
    # positivity and no int64 overflow (each row has at most two edges)
    v=np.maximum(1,np.rint(v*10**16)).astype('int64')
    assert min(v)>0 and max(v)<=10**17
    ratios=[divmod(D*int(x),int(y)) for x,y in zip(a@v,v)]
    return min(d for d,r in ratios),max(d+int(r>0) for d,r in ratios)

def measure(gs):
    lo=hi=D; states=0; branches=0
    for g in gs:
        states+=len(g)
        assert np.all((g>=-1)&(g<len(g)))
        i,b=np.nonzero(g>=0)
        A=csr_matrix((np.ones(len(i),dtype='int64'),(i,g[i,b])),shape=(len(g),len(g)))
        _,labels=connected_components(A,connection='strong')
        for z in np.flatnonzero(np.bincount(labels)>1):
            ids=np.flatnonzero(labels==z)
            a=A[ids][:,ids]
            l,h=bounds(a)
            lo=max(lo,l); hi=max(hi,h)
            branches+=int(h>D)
        # singleton component with two self-loops
        if ((g==np.arange(len(g))[:,None]).all(axis=1)).any():lo=hi=2*D
    return dict(states=states,branching_components=branches,lower=lo,upper=hi,bits=round(math.log2((lo+hi)/(2*D)),8))

if __name__=='__main__':
    rows={}
    for k in range(1,int(sys.argv[1])+1):
        row=measure(groups(k));rows[k]=row
        print(k,row['bits'],row['upper']-row['lower'],row['states'],flush=True)
        Path('results.json').write_text(json.dumps(rows,indent=2)+'\n')
