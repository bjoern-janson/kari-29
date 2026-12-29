"""Find attainable runs using a bounded sample of right neighborhoods."""
from pathlib import Path
import json

def replay(p,left,right,n):
    row=[(left>>j)&1 for j in reversed(range(n))]+[p]+[(right>>j)&1 for j in range(n)]
    for t in range(n+1):
        if row[n-t]!=(p^(t&1)):return t-1
        row=[(30>>(4*a+2*b+c))&1 for a,b,c in zip(row,row[1:],row[2:])]
    return n

def make(p,r):
    col=neighbor=0
    for t in range(180):
        b=p^(t&1)
        col|=b<<t
        neighbor|=(r&1)<<t
        r=((r<<1)|b)^(r|(r>>1))
    w=0
    for i in range(180):
        neighbor,col=col,(col>>1)^(col|neighbor)
        w|=(col&1)<<i
    return w

if __name__=='__main__':
    import random
    rng=random.Random(25)
    best=-1
    for i in range(30000):
        p=i%2
        r=rng.getrandbits(215)
        w=make(p,r)
        row=w<<216|p<<215|int(f'{r:0215b}'[::-1],2)
        for t in range(216):
            if (row>>(215+t))&1 != (p^(t&1)):break
            row=row^((row<<1)|(row<<2))
        if t-1>best:
            best=t-1
            result=dict(phase=p,left=str(w),right=str(r),updates=best)
    assert replay(result['phase'],int(result['left']),int(result['right']),215)==best
    print(result)
    Path('example.json').write_text(json.dumps(result,indent=2)+'\n')
