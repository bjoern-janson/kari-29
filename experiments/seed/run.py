"""Measure necessary conditions on all candidate starts and invert traces."""
import json
from pathlib import Path
import numpy as np

def left_failure(band):
    # Bits 0..63 store positions -63..0. Keep center under external control.
    x=band[:,0].copy()
    fail=np.zeros(len(x),dtype=int)
    for t in range(63):
        c=x>>63
        l=(x>>62)&1
        fail[(fail==0)&(c==1)&(l==0)]=t+1
        x=(((x<<1)^(x|(x>>1)))&np.uint64((1<<63)-1))|((1-c)<<63)
    return fail

def trace_lengths(c):
    lengths=np.ones(len(c),dtype=int)
    for i in range(len(c)-2,-1,-1):
        if c[i]!=c[i+1]: lengths[i]+=lengths[i+1]
    return lengths

def stats(lengths):
    return dict(maximum=int(lengths.max()),starts=np.where(lengths==lengths.max())[0].tolist()[:10],
                histogram=np.bincount(lengths).tolist())

def loops(band):
    rows={}
    for k in (32,33):
        data=json.loads(Path(f'../horizon/loops{k}.json').read_text())
        for name in ('first','second'):
            path=data[name]
            series={}
            for width in [1,2,4,8,12,16,24,k]:
                mask=np.uint64((1<<width)-1)
                ok=np.arange(len(band))
                counts=[]
                for t,value in enumerate(path+[path[0]]):
                    ok=ok[ok+t<len(band)]
                    i=ok+t
                    ok=ok[((band[i,0]>>63)==(value&1))&((band[i,1]&mask)==(value>>1)&int(mask))]
                    if not len(ok): break
                    counts.append(len(ok))
                series[width]=counts
            rows[f'{k}-{name}']=series
    return rows

def inverse(c):
    # Given the center forcing, evolve only sites 1 and farther right.
    right=0; col=0; neighbor=0
    for t,b in enumerate(c):
        col|=int(b)<<t
        neighbor|=(right&1)<<t
        right=((right<<1)|int(b))^(right|(right>>1))
    # Each new column to the left is shorter by one valid tick.
    seed=0
    for d in range(len(c)):
        seed|=(col&1)<<d
        neighbor,col=col,(col>>1)^(col|neighbor)
    return seed

def replay(seed,n):
    x=seed
    seq=bytearray()
    for _ in range(n):
        seq.append((x>>_)&1)
        x=x^((x<<1)|(x<<2))
    return bytes(seq)

def edits(c,starts,n=4096):
    rows=[]
    for t in starts:
        target=c[:t]+bytes((c[t]^(j&1)) for j in range(n))
        seed=inverse(target)
        assert replay(seed,len(target))==target
        change=seed^1
        mismatch=next(i for i,(a,b) in enumerate(zip(c,target)) if a!=b)
        assert (change&-change).bit_length()-1==mismatch
        rows.append(dict(start=t,first_edit=mismatch,edits=change.bit_count(),last_edit=change.bit_length()-1))
    return rows

if __name__=='__main__':
    data=np.load('band.npy')
    c=(data[:,0]>>63).astype('u1').tobytes()
    fail=left_failure(data)
    print('unresolved',sum(fail==0),stats(fail))
    lengths=trace_lengths(c)
    print('observed',stats(lengths))
    assert np.all((fail==0)|(lengths<=fail))
    matches=loops(data)
    starts=sorted({0,1,2,10,100,1000,10000,int(lengths.argmax()),int(fail.argmax())})
    result=dict(times=len(c),actual=stats(lengths),left=stats(fail),loops=matches,edits=edits(c,starts))
    print(matches,result['edits'])
    Path('results.json').write_text(json.dumps(result,indent=2)+'\n')
