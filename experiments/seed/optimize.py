"""Branch on the right half only when interval simulation is inconclusive."""
from run import left_failure
import numpy as np
from pathlib import Path
import json

def solve(x,length):
    # Row has bits 0..63 fixed, highest of those is the center.
    n=length-1
    mask=(1<<(64+n))-1
    def branch(v,d):
        lo=v
        hi=v|(mask^((1<<(64+d))-1))
        uncertain=False
        for t in range(1,length):
            # Unknown bits independently range between lo and hi.
            a,b=lo<<1,hi<<1
            r,s=lo|(lo>>1),hi|(hi>>1)
            lo=((a&~s)|(r&~b))&mask
            hi=((b&~r)|(s&~a))&mask
            wanted=((x>>63)^t)&1
            if (lo>>63)&1>wanted or (hi>>63)&1<wanted: return None
            if ((lo^hi)>>63)&1:
                uncertain=True
                if wanted: lo|=1<<63
                else: hi&=~(1<<63)
        if not uncertain: return v>>64
        assert d<n
        res=branch(v,d+1)
        if res is not None: return res
        return branch(v|(1<<(64+d)),d+1)
    return branch(x,0)

def literal(x,r,n):
    row=[(x>>i)&1 for i in range(64-n,64)]+[(r>>i)&1 for i in range(n-1)]
    for t in range(n):
        if row[n-1-t]!=(((x>>63)^t)&1): return False
        row=[(30>>(4*a+2*b+c))&1 for a,b,c in zip(row,row[1:],row[2:])]
    return True

if __name__=='__main__':
    data=np.load('band.npy')
    fail=left_failure(data)
    assert min(fail)>0
    results=[]
    for n in range(int(max(fail)),0,-1):
        ids=np.where(fail>=n)[0]
        hits=[]
        for i in ids:
            x=int(data[i,0])
            r=solve(x,n)
            if r is not None:
                assert literal(x,r,n)
                hits.append(dict(start=int(i),right=r,left_center=x))
        results.append(dict(length=n,candidates=len(ids),solutions=hits))
        print(n,len(ids),len(hits),flush=True)
        if hits: break
    Path('optimum.json').write_text(json.dumps(results,indent=2)+'\n')
