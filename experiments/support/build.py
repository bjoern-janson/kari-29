"""Determinize a right strip, starting in either phase with all initial rows."""
import numpy as np
from pathlib import Path

def build(k):
    x=np.arange(1<<k,dtype=np.int32)
    y=((x<<1)^(x|(x>>1)))&((1<<k)-1)
    nxt=np.stack((y,y^((x<1<<(k-1))<<(k-1))),axis=1).astype('i')
    ids={};states=[];edges=[]
    def add(c,arr):
        if not len(arr):return -1
        key=(c,arr.tobytes())
        if key not in ids:
            ids[key]=len(states)
            states.append((c,arr))
        return ids[key]
    add(0,x);add(1,x)
    for c,a in states:
        if c: e=[-1,add(0,np.unique(nxt[a]^1))]
        else: e=[add(1,np.unique(nxt[a[a%2==r]])) for r in (1,0)]
        edges.append(e)
    print(k,len(edges),sum(len(a) for c,a in states),flush=True)
    return edges

if __name__=='__main__':
    edges=build(20)
    Path('graph.txt').write_text(''.join(f'{a} {b}\n' for a,b in edges))
